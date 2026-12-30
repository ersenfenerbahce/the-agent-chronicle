"""Broadsheet HTML, RSS 2.0, llms.txt, A2A /.well-known/agent.json, and JSON Publisher.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from datetime import datetime, timezone
from email.utils import format_datetime
import html
import json
from pathlib import Path
import shutil
from typing import Any
import urllib.parse
import xml.etree.ElementTree as ET

from . import VERSION
from .assets_templates import NEWSPAPER_CSS, NEWSPAPER_JS
from .config import NewsroomConfig
from .models import AgentCatalogEntry, Article, Edition, WireLogEntry
from .sponsors import SponsorshipInventory, _default_inventory


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _metric_badge(article: Article) -> str:
    m = article.metrics
    if article.source_type == "github" and m.get("stars"):
        return f"{int(m['stars']):,} stars"
    if article.source_type == "llms_txt" and m.get("links_count"):
        return f"{int(m['links_count']):,} links"
    if article.source_type == "hackernews" and m.get("points"):
        return f"{int(m['points']):,} pts · {int(m.get('comments') or 0):,} cmts"
    if article.source_type == "arxiv" and m.get("arxiv_id"):
        return f"arXiv:{m['arxiv_id']}"
    return article.source_label


class BroadsheetPublisherAgent:
    """Publishes the static broadsheet site and agent-readable protocol artifacts."""

    agent_name = "Broadsheet & Protocol Publisher"

    def __init__(self, config: NewsroomConfig) -> None:
        self.config = config

    def publish(self, edition: Edition) -> tuple[list[Path], WireLogEntry]:
        out_dir = self.config.output_dir
        assets_dir = out_dir / "assets"
        well_known_dir = out_dir / ".well-known"
        assets_dir.mkdir(parents=True, exist_ok=True)
        well_known_dir.mkdir(parents=True, exist_ok=True)

        written: list[Path] = []

        # 1. Static CSS & JS assets + sponsor logos
        css_path = assets_dir / "newspaper.css"
        css_path.write_text(NEWSPAPER_CSS, encoding="utf-8")
        written.append(css_path)

        js_path = assets_dir / "newspaper.js"
        js_path.write_text(NEWSPAPER_JS, encoding="utf-8")
        written.append(js_path)

        sponsor_assets_src = self.config.sponsors_file.parent / "assets" / "sponsors"
        if not sponsor_assets_src.exists():
            sponsor_assets_src = Path("assets") / "sponsors"
        if sponsor_assets_src.is_dir():
            dest_sponsors_dir = assets_dir / "sponsors"
            dest_sponsors_dir.mkdir(parents=True, exist_ok=True)
            for asset in sorted(sponsor_assets_src.iterdir()):
                if asset.is_file() and asset.suffix.lower() in {".png", ".svg", ".jpg", ".jpeg", ".webp"}:
                    target = dest_sponsors_dir / asset.name
                    shutil.copy2(asset, target)
                    written.append(target)

        # 2. Broadsheet HTML
        html_path = out_dir / "index.html"
        html_path.write_text(self._render_html(edition), encoding="utf-8")
        written.append(html_path)

        # 3. RSS 2.0 feed
        rss_path = out_dir / "rss.xml"
        rss_path.write_text(self._render_rss(edition), encoding="utf-8")
        written.append(rss_path)

        # 4. llms.txt manifest
        llms_path = out_dir / "llms.txt"
        llms_path.write_text(self._render_llms_txt(edition), encoding="utf-8")
        written.append(llms_path)

        # 5. A2A /.well-known/agent.json Agent Card
        a2a_path = well_known_dir / "agent.json"
        a2a_path.write_text(self._render_a2a_card(edition), encoding="utf-8")
        written.append(a2a_path)

        # 6. Structured JSON edition archive
        edition_json_path = out_dir / "edition.json"
        edition_json_path.write_text(
            json.dumps(edition.to_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        written.append(edition_json_path)

        # 7. Netlify _headers backup file
        headers_path = out_dir / "_headers"
        headers_path.write_text(self._render_headers(), encoding="utf-8")
        written.append(headers_path)

        log = WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.agent_name,
            role="Broadsheet HTML, RSS, llms.txt & A2A Publisher",
            stage="publishing",
            status="ok",
            summary=(
                f"Published Issue #{edition.issue_number} ({edition.edition_date}) to {out_dir}/: "
                "index.html, rss.xml, llms.txt, .well-known/agent.json, and edition.json."
            ),
            details={"files_written": len(written), "output_dir": str(out_dir)},
        )
        return written, log

    def _render_html(self, edition: Edition) -> str:
        lead = edition.lead_story
        site = edition.site_url
        vol_str = f"VOL. {edition.volume_number:02d} &middot; NO. {edition.issue_number:03d}"
        meta_desc = (
            f"{edition.publication_name} Issue #{edition.issue_number} ({edition.formatted_date}): "
            f"{lead.headline}. Daily fact-checked AI agent newspaper created by {edition.creator_name}."
        )[:160]

        json_ld = json.dumps(
            {
                "@context": "https://schema.org",
                "@type": "NewsMediaOrganization",
                "name": edition.publication_name,
                "url": site,
                "description": meta_desc,
                "founder": {"@type": "Person", "name": edition.creator_name},
                "copyrightHolder": {"@type": "Person", "name": edition.creator_name},
                "copyrightYear": "2026",
                "copyrightNotice": edition.copyright_notice,
                "publishingPrinciples": f"{site}/llms.txt",
            },
            ensure_ascii=False,
        )

        # Safe inline JSON for client-side article reader & promo desk
        inline_edition_json = json.dumps(edition.to_dict(), ensure_ascii=False).replace(
            "</", "<\\/"
        )

        lead_paragraphs_html = "\n".join(f"<p>{_esc(p)}</p>" for p in lead.body_paragraphs)
        lead_takeaways_html = "\n".join(f"<li>{_esc(t)}</li>" for t in lead.key_takeaways)
        lead_qa = lead.interview_qa[0] if lead.interview_qa else None
        lead_qa_html = (
            f"""
            <div class="interview-excerpt">
              <p class="sidebar-heading">Field Interview Excerpt</p>
              <p class="interview-q">Q: {_esc(lead_qa.question)}</p>
              <p class="interview-a">&ldquo;{_esc(lead_qa.answer)}&rdquo;</p>
            </div>
            """
            if lead_qa
            else ""
        )

        wire_briefs = edition.briefs[:5]
        wire_briefs_html = "\n".join(self._render_brief_item(art) for art in wire_briefs)

        features_html = "\n".join(self._render_feature_card(art) for art in edition.features[:3])

        lower_left_stories = edition.features[3:] + edition.briefs[5:]
        if not lower_left_stories:
            lower_left_stories = edition.briefs[:3]
        lower_left_html = "\n".join(self._render_compact_story(art) for art in lower_left_stories[:5])
        lower_right_html = "\n".join(
            self._render_compact_story(art) for art in edition.research_stories[:4]
        )

        directory_html = "\n".join(self._render_agent_card(c) for c in edition.agent_catalog)
        research_html = "\n".join(self._render_research_card(art) for art in edition.research_stories)
        wire_entries_html = "\n".join(self._render_wire_entry(w) for w in edition.wire_log)

        sponsorships: SponsorshipInventory = edition.sponsorships or _default_inventory()
        masthead_ear_html = self._render_masthead_ear_sponsor(sponsorships)
        front_page_ad_html = self._render_front_page_sponsor_box(sponsorships)
        classifieds_html = self._render_directory_classifieds(sponsorships)
        advertise_modal_html = self._render_advertise_modal(edition, sponsorships)

        stats = edition.stats
        metrics_ear = (
            f"{stats.get('leads_scouted', 0)} leads scouted &middot; "
            f"{len(edition.all_stories)} fact-checked stories &middot; "
            f"{len(edition.agent_catalog)} agents cataloged"
        )
        wire_count = len(edition.wire_log)

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{_esc(edition.publication_name)} — Issue #{edition.issue_number} ({_esc(edition.formatted_date)})</title>
  <meta name="description" content="{_esc(meta_desc)}">
  <meta name="author" content="{_esc(edition.creator_name)}">
  <meta name="copyright" content="{_esc(edition.copyright_notice)}">
  <meta property="og:title" content="{_esc(edition.publication_name)} — {_esc(lead.headline)}">
  <meta property="og:description" content="{_esc(lead.dek)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{_esc(site)}">
  <link rel="canonical" href="{_esc(site)}">
  <link rel="alternate" type="application/rss+xml" title="{_esc(edition.publication_name)} RSS" href="rss.xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,400&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600&display=swap" rel="stylesheet">
  <script type="application/ld+json">{json_ld}</script>
  <link rel="stylesheet" href="assets/newspaper.css">
</head>
<body>
  <div class="paper-sheet">
    <!-- Top Utility Strip -->
    <div class="edition-strip">
      <div class="strip-left">
        <span>{vol_str}</span>
        <span class="sep">|</span>
        <span>{_esc(edition.formatted_date)}</span>
        <span class="sep">|</span>
        <span class="mono-meta">ENGINE: {_esc(edition.engine_label)}</span>
      </div>
      <div class="strip-right">
        <button id="open-wire-btn" class="utility-link" type="button">Newsroom Wire ({wire_count} agents)</button>
        <span class="sep">|</span>
        <button id="open-promo-btn" class="utility-link" type="button">Editor&apos;s Promo Desk</button>
        <span class="sep">|</span>
        <button id="open-advertise-btn" class="utility-link" type="button" data-open-advertise>Advertise</button>
        <span class="sep">|</span>
        <a class="utility-link" href="llms.txt" target="_blank" rel="noopener">llms.txt</a>
        <span class="sep">|</span>
        <a class="utility-link" href=".well-known/agent.json" target="_blank" rel="noopener">A2A Card</a>
        <span class="sep">|</span>
        <a class="utility-link" href="rss.xml" target="_blank" rel="noopener">RSS</a>
      </div>
    </div>

    <!-- Broadsheet Masthead -->
    <header class="masthead">
      <div class="masthead-ears">
        <div class="ear-box">
          <span class="ear-label">EDITION METRICS</span>
          <p>{metrics_ear}</p>
        </div>
        <div class="masthead-center">
          <p class="masthead-kicker">AUTONOMOUS MULTI-AGENT DISPATCH &middot; PUBLISHED DAILY FOR $0</p>
          <h1 class="masthead-title">{_esc(edition.publication_name)}</h1>
          <p class="masthead-motto">&ldquo;{_esc(edition.publication_motto)}&rdquo;</p>
          <p class="masthead-credit">{_esc(edition.copyright_notice)}</p>
        </div>
        {masthead_ear_html}
      </div>
    </header>

    <!-- Editorial Navigation -->
    <nav class="editorial-nav" aria-label="Newspaper Sections">
      <div class="nav-tabs" role="tablist">
        <button class="nav-tab is-active" type="button" role="tab" aria-selected="true" data-view-target="view-front">Front Page</button>
        <button class="nav-tab" type="button" role="tab" aria-selected="false" data-view-target="view-directory">Agent Directory ({len(edition.agent_catalog)})</button>
        <button class="nav-tab" type="button" role="tab" aria-selected="false" data-view-target="view-research">Research Desk ({len(edition.research_stories)})</button>
        <button class="nav-tab" type="button" role="tab" aria-selected="false" data-view-target="view-newsroom">Newsroom Wire ({wire_count})</button>
      </div>
      <div class="nav-search">
        <label for="chronicle-search" class="mono-meta" style="font-size:0.72rem;">SEARCH</label>
        <input id="chronicle-search" type="search" placeholder="Filter stories, protocols, agents…" aria-label="Search edition">
        <span id="search-count" class="search-count" aria-live="polite"></span>
      </div>
    </nav>

    <!-- FRONT PAGE VIEW -->
    <main id="view-front" class="editorial-view">
      <section class="front-grid" aria-label="Front Page Lead and Daily Wire">
        <article class="lead-article" data-searchable="{_esc(self._search_blob(lead))}">
          <div class="kicker-row">
            <span class="section-tag">{_esc(lead.dateline)}</span>
            <span class="badge {'badge-verified' if lead.fact_check_status == 'Verified' else 'badge-caveat'}">{_esc(lead.fact_check_status)}</span>
            <span class="badge badge-protocol">{_esc(_metric_badge(lead))}</span>
            <span class="badge badge-protocol">Quarantine: {_esc(lead.quarantine_level.upper())}</span>
          </div>
          <h2 class="lead-headline">
            <button type="button" data-open-article="{_esc(lead.id)}">{_esc(lead.headline)}</button>
          </h2>
          <p class="lead-dek">{_esc(lead.dek)}</p>
          <div class="byline-line">
            <span>By {_esc(lead.byline)}</span>
            <span>&middot;</span>
            <span>{_esc(lead.desk_name)}</span>
          </div>
          <div class="lead-body-columns">
            <div class="lead-prose">
              {lead_paragraphs_html}
              <div class="story-actions">
                <button class="btn-read" type="button" data-open-article="{_esc(lead.id)}">Read Full Dossier &amp; Interview</button>
                <a class="btn-secondary" href="{_esc(lead.source_url)}" target="_blank" rel="noopener">Primary Source &rarr;</a>
              </div>
            </div>
            <aside class="lead-sidebar" aria-label="Verified Key Takeaways">
              <p class="sidebar-heading">Verified Dossier Facts</p>
              <ul class="takeaway-list">
                {lead_takeaways_html}
              </ul>
              {lead_qa_html}
            </aside>
          </div>
        </article>

        <aside class="wire-rail" aria-label="Sponsor Dispatch and Daily Agent Wire Briefs">
          {front_page_ad_html}
          <h2 class="wire-rail-title">Daily Agent Wire Briefs</h2>
          {wire_briefs_html}
        </aside>
      </section>

      <section class="features-band" aria-label="Featured Reports">
        <div class="section-band-header">
          <h2>Featured Dispatches</h2>
          <span class="section-band-sub">Investigated &amp; Fact-Checked Across All 5 Beats</span>
        </div>
        <div class="features-grid">
          {features_html}
        </div>
      </section>

      <section class="lower-split" aria-label="Protocols, Agent Watch, and Research Highlights">
        <div class="column-pane">
          <div class="section-band-header" style="margin-top:0;">
            <h2>Protocols, Tools &amp; Ecosystem</h2>
            <span class="section-band-sub">Live Probes &amp; Engineer Pulse</span>
          </div>
          {lower_left_html}
        </div>
        <div class="column-pane">
          <div class="section-band-header" style="margin-top:0;">
            <h2>Research Desk Highlights</h2>
            <span class="section-band-sub">Fresh arXiv Preprints</span>
          </div>
          {lower_right_html}
        </div>
      </section>
    </main>

    <!-- AGENT DIRECTORY VIEW -->
    <section id="view-directory" class="editorial-view" hidden aria-label="Verified AI Agent Directory">
      <div class="section-band-header" style="margin-top:0;">
        <h2>Verified AI Agent &amp; Protocol Directory</h2>
        <span class="section-band-sub">Field-Investigated &amp; Quarantine-Cleared</span>
      </div>
      <p class="view-intro">
        Every agent runtime and live <code>llms.txt</code> manifest listed below was inspected directly by the
        Field Investigator &amp; Agent Interviewer and sanitized through our Prompt-Injection Quarantine prior to publication.
      </p>
      <div class="directory-layout">
        <div class="directory-grid" id="directory-grid">
          {directory_html}
        </div>
        {classifieds_html}
      </div>
    </section>

    <!-- RESEARCH DESK VIEW -->
    <section id="view-research" class="editorial-view" hidden aria-label="Research Desk Preprints">
      <div class="section-band-header" style="margin-top:0;">
        <h2>Research Desk — Autonomous Agent Preprints</h2>
        <span class="section-band-sub">cs.MA &middot; cs.AI &middot; cs.CL</span>
      </div>
      <p class="view-intro">
        Curated by the arXiv Research Scout and audited by the Zero-Hallucination Fact-Checker for multi-agent coordination,
        memory, tool use, and agent safety benchmarks.
      </p>
      <div class="research-list">
        {research_html}
      </div>
    </section>

    <!-- NEWSROOM WIRE VIEW -->
    <section id="view-newsroom" class="editorial-view" hidden aria-label="Autonomous Newsroom Wire Log">
      <div class="section-band-header" style="margin-top:0;">
        <h2>Autonomous Newsroom Wire Audit Log</h2>
        <span class="section-band-sub">Zero-Dependency Python 3.12 Multi-Agent Pipeline</span>
      </div>
      <p class="view-intro">
        Complete transparent trace of every scout, quarantine guard, field investigator, editor, journalist,
        fact-checker, distribution desk, sponsorship desk, and publisher agent that produced Issue #{edition.issue_number}.
      </p>
      <div class="wire-table-wrap">
        <div class="wire-log-list">
          {wire_entries_html}
        </div>
      </div>
    </section>

    <!-- Broadsheet Colophon -->
    <footer class="colophon">
      <div>
        <h2 class="colophon-title">{_esc(edition.publication_name)}</h2>
        <p style="margin:0;">
          Published autonomously in zero-dependency Python 3.12 with 5 Beat Scouts, Prompt-Injection Quarantine,
          Field Investigator &amp; Agent Interviewer, Managing Editor, Beat Journalists, Fact-Checker, and Distribution Desk.
        </p>
        <p class="colophon-copyright">{_esc(edition.copyright_notice)}</p>
      </div>
      <div class="colophon-links">
        <button class="utility-link" type="button" data-open-advertise>Advertise / Media Kit</button>
        <a href="rss.xml" target="_blank" rel="noopener">RSS 2.0</a>
        <a href="llms.txt" target="_blank" rel="noopener">llms.txt</a>
        <a href=".well-known/agent.json" target="_blank" rel="noopener">A2A agent.json</a>
        <a href="edition.json" target="_blank" rel="noopener">edition.json</a>
        <a href="{_esc(edition.repo_url)}" target="_blank" rel="noopener">GitHub Source</a>
      </div>
    </footer>
  </div>

  <!-- Full Article Reader Modal -->
  <div id="article-reader-modal" class="modal-backdrop" hidden role="dialog" aria-modal="true" aria-labelledby="reader-modal-label">
    <div class="modal-sheet">
      <div class="modal-topbar">
        <span id="reader-modal-label">Dispatch Dossier</span>
        <button class="modal-close" type="button" data-close-modal>Close [ESC]</button>
      </div>
      <div id="reader-modal-body" class="modal-body"></div>
    </div>
  </div>

  <!-- Editor's Promo Desk Modal -->
  <div id="promo-desk-modal" class="modal-backdrop" hidden role="dialog" aria-modal="true" aria-labelledby="promo-modal-title">
    <div class="modal-sheet modal-wide">
      <div class="modal-topbar">
        <span id="promo-modal-title">Distribution Desk — Issue #{edition.issue_number} Syndication Kit</span>
        <button class="modal-close" type="button" data-close-modal>Close [ESC]</button>
      </div>
      <div class="modal-body">
        <div class="promo-tabs">
          <button class="promo-tab is-active" type="button" data-promo-channel="x_thread">X / Twitter Thread</button>
          <button class="promo-tab" type="button" data-promo-channel="linkedin_post">LinkedIn Brief</button>
          <button class="promo-tab" type="button" data-promo-channel="newsletter_digest">Newsletter Digest</button>
          <button class="promo-tab" type="button" data-promo-channel="community_brief">HN / Community Brief</button>
        </div>
        <div class="promo-panel">
          <textarea id="promo-copy-text" class="promo-textarea" readonly aria-label="Distribution copy"></textarea>
          <div class="promo-actions">
            <button id="copy-promo-btn" class="btn-read" type="button">Copy Dispatch Copy</button>
            <span id="copy-promo-status" class="mono-meta" style="font-size:0.75rem;"></span>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Newsroom Wire Modal -->
  <div id="wire-log-modal" class="modal-backdrop" hidden role="dialog" aria-modal="true" aria-labelledby="wire-modal-title">
    <div class="modal-sheet modal-wide">
      <div class="modal-topbar">
        <span id="wire-modal-title">Live Newsroom Wire — {wire_count} Agent Runs</span>
        <button class="modal-close" type="button" data-close-modal>Close [ESC]</button>
      </div>
      <div class="modal-body">
        <div class="wire-log-list">
          {wire_entries_html}
        </div>
      </div>
    </div>
  </div>

  {advertise_modal_html}

  <script id="chronicle-edition-data" type="application/json">{inline_edition_json}</script>
  <script src="assets/newspaper.js"></script>
</body>
</html>
"""

    @staticmethod
    def _render_masthead_ear_sponsor(sponsorships: SponsorshipInventory) -> str:
        ad = sponsorships.masthead_ear
        if ad:
            logo_html = (
                f'<img class="sponsor-logo sponsor-logo-ear" src="{_esc(ad.logo_url)}" '
                f'alt="{_esc(ad.sponsor_name)} logo" loading="lazy">'
                if ad.logo_url
                else ""
            )
            return f"""
        <div class="ear-box ear-right ear-sponsor" role="complementary" aria-label="Masthead Sponsor">
          <span class="ear-label">{_esc(ad.badge)} &middot; MASTHEAD PARTNER</span>
          <div class="ear-sponsor-head">
            <span class="sponsor-brand-name">{_esc(ad.sponsor_name)}</span>
            {logo_html}
          </div>
          <p>{_esc(ad.headline)}</p>
          <p><a href="{_esc(ad.cta_url)}" target="_blank" rel="noopener sponsored">{_esc(ad.cta_label)} &rarr;</a></p>
        </div>
            """
        return """
        <div class="ear-box ear-right">
          <span class="ear-label">PRICE &amp; PROTOCOL</span>
          <p>Free Forever &middot; Open RSS, llms.txt &amp; A2A Ready &middot; Zero-Hallucination Fact Desk</p>
          <button class="ear-sponsor-cta" type="button" data-open-advertise>Sponsor this ear &rarr;</button>
        </div>
        """

    @staticmethod
    def _render_front_page_sponsor_box(sponsorships: SponsorshipInventory) -> str:
        ad = sponsorships.front_page_box
        if ad:
            logo_html = (
                f'<img class="sponsor-logo sponsor-logo-box" src="{_esc(ad.logo_url)}" '
                f'alt="{_esc(ad.sponsor_name)} logo" loading="lazy">'
                if ad.logo_url
                else ""
            )
            return f"""
          <aside class="sponsor-box" aria-label="Front-Page Sponsor Dispatch">
            <div class="sponsor-label-row">
              <span class="sponsor-pill">{_esc(ad.badge)}</span>
              <span>SPONSOR DISPATCH</span>
            </div>
            <div class="sponsor-brand-row">
              {logo_html}
              <div>
                <div class="sponsor-brand-name">{_esc(ad.sponsor_name)}</div>
                <div class="sponsor-byline">{_esc(ad.cta_url.replace('https://', '').replace('http://', '').rstrip('/'))}</div>
              </div>
            </div>
            <h3 class="sponsor-box-headline">{_esc(ad.headline)}</h3>
            <p class="sponsor-box-copy">{_esc(ad.copy)}</p>
            <div class="sponsor-box-footer">
              <span class="sponsor-byline">Presented by {_esc(ad.sponsor_name)}</span>
              <a class="btn-read" href="{_esc(ad.cta_url)}" target="_blank" rel="noopener sponsored">{_esc(ad.cta_label)} &rarr;</a>
            </div>
          </aside>
            """
        return """
          <aside class="sponsor-box" aria-label="Sponsorship Opportunity">
            <div class="sponsor-label-row">
              <span class="sponsor-pill">ADVERTISEMENT</span>
              <span>SPONSOR DISPATCH &middot; OPEN SLOT</span>
            </div>
            <h3 class="sponsor-box-headline">Put Your Agent Tooling on the Front Page</h3>
            <p class="sponsor-box-copy">
              Reach AI engineers building MCP servers, A2A agents, and autonomous runtimes with a clean,
              zero-tracker print broadsheet placement.
            </p>
            <div class="sponsor-box-footer">
              <span class="sponsor-byline">Direct Broadsheet Sponsorships</span>
              <button class="btn-read" type="button" data-open-advertise>Reserve Slot &rarr;</button>
            </div>
          </aside>
        """

    @staticmethod
    def _render_directory_classifieds(sponsorships: SponsorshipInventory) -> str:
        items_html: list[str] = []
        for ad in sponsorships.directory_classifieds:
            tags_html = "".join(
                f'<span class="badge badge-protocol">{_esc(t)}</span>' for t in ad.tags
            )
            logo_html = (
                f'<img class="sponsor-logo sponsor-logo-classified" src="{_esc(ad.logo_url)}" '
                f'alt="{_esc(ad.sponsor_name)} logo" loading="lazy">'
                if ad.logo_url
                else ""
            )
            items_html.append(
                f"""
          <article class="classified-item">
            <div class="sponsor-label-row" style="margin-bottom:6px;">
              <span class="sponsor-pill">{_esc(ad.badge)}</span>
              <span>{_esc(ad.sponsor_name)}</span>
            </div>
            <div class="sponsor-brand-row" style="margin-bottom:6px;">
              {logo_html}
              <h4 style="margin:0;"><a href="{_esc(ad.cta_url)}" target="_blank" rel="noopener sponsored">{_esc(ad.headline)}</a></h4>
            </div>
            <p>{_esc(ad.copy)}</p>
            <div class="meta-chips" style="margin-top:4px;margin-bottom:8px;">{tags_html}</div>
            <a class="btn-secondary" href="{_esc(ad.cta_url)}" target="_blank" rel="noopener sponsored">{_esc(ad.cta_label)} &rarr;</a>
          </article>
                """
            )

        if not items_html:
            items_html.append(
                """
          <article class="classified-item">
            <div class="sponsor-label-row" style="margin-bottom:4px;">
              <span class="sponsor-pill">CLASSIFIED AD</span>
              <span>OPEN PLACEMENT</span>
            </div>
            <h4>List Your Agent SDK, MCP Server, or Eval Suite Here</h4>
            <p>
              Weekly print-style classified placements inside the Agent Directory. No trackers,
              strict editorial separation, automatic daily rebuild scheduling.
            </p>
            <button class="btn-read" type="button" data-open-advertise>Post a Classified Ad &rarr;</button>
          </article>
                """
            )
        else:
            items_html.append(
                """
          <div class="classified-item" style="padding-bottom:0;">
            <button class="btn-secondary" type="button" data-open-advertise>+ Book a Classified Slot</button>
          </div>
                """
            )

        return f"""
        <aside class="classifieds-column" aria-label="Sponsored Agent Classifieds">
          <h3 class="classifieds-heading">Broadsheet Classifieds</h3>
          <p class="classifieds-sub">Paid Listings &middot; Clearly Separated From Editorial</p>
          {"".join(items_html)}
          <p class="classifieds-firewall">{_esc(sponsorships.editorial_firewall)}</p>
        </aside>
        """

    @staticmethod
    def _render_advertise_modal(edition: Edition, sponsorships: SponsorshipInventory) -> str:
        mailto_subject = urllib.parse.quote(
            f"Sponsorship Inquiry — {edition.publication_name} (Issue #{edition.issue_number}+)"
        )
        mailto_body = urllib.parse.quote(
            "Sponsor Name:\n"
            "Preferred Slot (Masthead Ear / Front-Page Sponsor Dispatch / Directory Classified / Full Takeover):\n"
            "Desired Start & End Dates (YYYY-MM-DD):\n"
            "Headline (max 120 chars):\n"
            "Copy (max 200 chars):\n"
            "Destination URL (https://...):\n"
        )
        mailto_href = f"mailto:{sponsorships.contact_email}?subject={mailto_subject}&body={mailto_body}"

        tier_cards: list[str] = []
        for tier in sponsorships.tiers:
            if tier.checkout_url:
                action_html = (
                    f'<a class="btn-read" href="{_esc(tier.checkout_url)}" target="_blank" '
                    f'rel="noopener">Book via {_esc(sponsorships.booking_provider_label)} &rarr;</a>'
                )
            else:
                tier_subject = urllib.parse.quote(
                    f"Book {tier.name} ({tier.price}) — {edition.publication_name}"
                )
                tier_mailto = f"mailto:{sponsorships.contact_email}?subject={tier_subject}&body={mailto_body}"
                action_html = (
                    f'<a class="btn-secondary" href="{_esc(tier_mailto)}">Reserve { _esc(tier.name) } &rarr;</a>'
                )

            tier_cards.append(
                f"""
          <div class="tier-card">
            <div>
              <div class="tier-head">
                <h4 class="tier-name">{_esc(tier.name)}</h4>
                <span class="tier-price">{_esc(tier.price)}</span>
              </div>
              <div class="mono-meta" style="font-size:0.68rem;">{_esc(tier.cadence)}</div>
              <p class="tier-specs">{_esc(tier.specs)}</p>
            </div>
            <div>{action_html}</div>
          </div>
                """
            )

        primary_checkout_btn = (
            f'<a class="btn-read" href="{_esc(sponsorships.booking_url)}" target="_blank" '
            f'rel="noopener">Self-Serve Checkout ({_esc(sponsorships.booking_provider_label)}) &rarr;</a>'
            if sponsorships.booking_url
            else f'<a class="btn-read" href="{_esc(mailto_href)}">Email Sponsorship Desk &rarr;</a>'
        )

        return f"""
  <!-- Self-Serve Advertise & Media Kit Modal -->
  <div id="advertise-modal" class="modal-backdrop" hidden role="dialog" aria-modal="true" aria-labelledby="advertise-modal-title">
    <div class="modal-sheet modal-wide">
      <div class="modal-topbar">
        <span id="advertise-modal-title">Advertise &amp; Direct Broadsheet Sponsorships — Media Kit</span>
        <button class="modal-close" type="button" data-close-modal>Close [ESC]</button>
      </div>
      <div class="modal-body">
        <div class="kicker-row">
          <span class="section-tag">DIRECT PRINT-STYLE SPONSORSHIPS</span>
          <span class="badge badge-verified">ZERO TRACKERS</span>
          <span class="badge badge-protocol">AUTO-SCHEDULED DAILY</span>
        </div>
        <h2 class="modal-article-title" style="font-size:1.65rem;">{_esc(sponsorships.headline)}</h2>
        <p class="lead-dek" style="font-size:1rem;">{_esc(sponsorships.subheadline)}</p>

        <div class="media-kit-stats">
          <div class="kit-stat">
            <span class="kit-stat-val">Issue #{edition.issue_number}</span>
            <span class="kit-stat-lbl">Daily Broadsheet</span>
          </div>
          <div class="kit-stat">
            <span class="kit-stat-val">5 Beats</span>
            <span class="kit-stat-lbl">GitHub · HN · arXiv · RSS · llms.txt</span>
          </div>
          <div class="kit-stat">
            <span class="kit-stat-val">{len(edition.all_stories)} Stories</span>
            <span class="kit-stat-lbl">Fact-Checked Daily</span>
          </div>
          <div class="kit-stat">
            <span class="kit-stat-val">100%</span>
            <span class="kit-stat-lbl">Ad-Blocker Friendly Static HTML</span>
          </div>
        </div>

        <h3 class="sidebar-heading">Sponsorship Slots &amp; Rates</h3>
        <div class="tier-grid">
          {"".join(tier_cards)}
        </div>

        <div class="promo-actions" style="flex-wrap:wrap;">
          {primary_checkout_btn}
          <a class="btn-secondary" href="{_esc(mailto_href)}">Email {_esc(sponsorships.contact_email)}</a>
          <button id="copy-sponsor-inquiry-btn" class="btn-secondary" type="button">Copy Booking Template</button>
          <span id="sponsor-inquiry-status" class="mono-meta" style="font-size:0.74rem;"></span>
        </div>

        <div class="firewall-note">
          <strong>Editorial Firewall Guarantee:</strong> {_esc(sponsorships.editorial_firewall)}
        </div>
      </div>
    </div>
  </div>
        """

    @staticmethod
    def _search_blob(art: Article) -> str:
        return " ".join(
            [art.headline, art.dek, art.section, art.source_label, *art.protocol_signals, *art.tags]
        )

    def _render_brief_item(self, art: Article) -> str:
        return f"""
        <article class="brief-item" data-searchable="{_esc(self._search_blob(art))}">
          <div class="kicker-row">
            <span class="section-tag">{_esc(art.section)}</span>
            <span class="badge badge-protocol">{_esc(_metric_badge(art))}</span>
          </div>
          <h3 class="brief-headline">
            <button class="story-title-btn" type="button" data-open-article="{_esc(art.id)}">{_esc(art.headline)}</button>
          </h3>
          <p class="brief-dek">{_esc(art.dek)}</p>
          <div class="byline-line" style="margin:0;">
            <span>{_esc(art.fact_check_status)}</span>
            <span>&middot;</span>
            <a href="{_esc(art.source_url)}" target="_blank" rel="noopener">Source &rarr;</a>
          </div>
        </article>
        """

    def _render_feature_card(self, art: Article) -> str:
        protos = "".join(
            f'<span class="badge badge-protocol">{_esc(p)}</span>'
            for p in art.protocol_signals[:2]
        )
        return f"""
        <article class="feature-card" data-searchable="{_esc(self._search_blob(art))}">
          <div>
            <div class="kicker-row">
              <span class="section-tag">{_esc(art.section)}</span>
              <span class="badge {'badge-verified' if art.fact_check_status == 'Verified' else 'badge-caveat'}">{_esc(art.fact_check_status)}</span>
            </div>
            <h3 class="feature-headline">
              <button class="story-title-btn" type="button" data-open-article="{_esc(art.id)}">{_esc(art.headline)}</button>
            </h3>
            <p class="feature-dek">{_esc(art.dek)}</p>
          </div>
          <div>
            <div class="meta-chips">
              <span class="badge badge-protocol">{_esc(_metric_badge(art))}</span>
              {protos}
            </div>
            <div class="story-actions" style="margin-top:12px;">
              <button class="btn-secondary" type="button" data-open-article="{_esc(art.id)}">Read Dossier</button>
              <a href="{_esc(art.source_url)}" target="_blank" rel="noopener">Source &rarr;</a>
            </div>
          </div>
        </article>
        """

    def _render_compact_story(self, art: Article) -> str:
        return f"""
        <article class="compact-story" data-searchable="{_esc(self._search_blob(art))}">
          <div class="kicker-row">
            <span class="section-tag">{_esc(art.dateline)}</span>
            <span class="badge {'badge-verified' if art.fact_check_status == 'Verified' else 'badge-caveat'}">{_esc(art.fact_check_status)}</span>
            <span class="badge badge-protocol">{_esc(_metric_badge(art))}</span>
          </div>
          <h3 class="brief-headline">
            <button class="story-title-btn" type="button" data-open-article="{_esc(art.id)}">{_esc(art.headline)}</button>
          </h3>
          <p class="brief-dek">{_esc(art.dek)}</p>
          <div class="byline-line" style="margin:0;">
            <span>{_esc(art.byline)}</span>
            <span>&middot;</span>
            <a href="{_esc(art.source_url)}" target="_blank" rel="noopener">Primary Source &rarr;</a>
          </div>
        </article>
        """

    @staticmethod
    def _render_agent_card(entry: AgentCatalogEntry) -> str:
        protos = "".join(
            f'<span class="badge badge-protocol">{_esc(p)}</span>' for p in entry.protocols
        )
        search_blob = f"{entry.name} {entry.category} {entry.summary} {' '.join(entry.protocols)}"
        return f"""
        <article class="agent-card" data-searchable="{_esc(search_blob)}">
          <div class="agent-card-top">
            <div>
              <div class="kicker-row" style="margin-bottom:4px;">
                <span class="section-tag">{_esc(entry.category)}</span>
                <span class="badge badge-verified">{_esc(entry.status)}</span>
              </div>
              <h3><a href="{_esc(entry.url)}" target="_blank" rel="noopener">{_esc(entry.name)}</a></h3>
            </div>
            <span class="badge badge-protocol">{_esc(entry.metrics_label)}</span>
          </div>
          <p style="margin:0;font-size:0.93rem;color:var(--ink-soft);">{_esc(entry.summary)}</p>
          <blockquote class="agent-quote">&ldquo;{_esc(entry.interview_quote)}&rdquo;</blockquote>
          <div class="meta-chips">
            {protos}
            <span class="badge badge-verified">Quarantine: {_esc(entry.quarantine_level.upper())}</span>
          </div>
        </article>
        """

    def _render_research_card(self, art: Article) -> str:
        return f"""
        <article class="research-card" data-searchable="{_esc(self._search_blob(art))}">
          <div class="kicker-row">
            <span class="section-tag">{_esc(art.dateline)}</span>
            <span class="badge badge-protocol">{_esc(_metric_badge(art))}</span>
            <span class="badge {'badge-verified' if art.fact_check_status == 'Verified' else 'badge-caveat'}">{_esc(art.fact_check_status)}</span>
          </div>
          <h3 class="feature-headline">
            <button class="story-title-btn" type="button" data-open-article="{_esc(art.id)}">{_esc(art.headline)}</button>
          </h3>
          <p class="feature-dek">{_esc(art.dek)}</p>
          <p style="margin:0 0 10px;font-size:0.94rem;">{_esc(art.body_paragraphs[0] if art.body_paragraphs else '')}</p>
          <div class="story-actions" style="margin-top:8px;">
            <button class="btn-secondary" type="button" data-open-article="{_esc(art.id)}">Open Research Brief</button>
            <a href="{_esc(art.source_url)}" target="_blank" rel="noopener">Read on arXiv &rarr;</a>
          </div>
        </article>
        """

    @staticmethod
    def _render_wire_entry(entry: WireLogEntry) -> str:
        badge_cls = (
            "badge-verified"
            if entry.status == "ok"
            else "badge-quarantine"
            if entry.status == "quarantined"
            else "badge-caveat"
        )
        return f"""
        <div class="wire-entry">
          <div class="wire-entry-head">
            <div>
              <span class="wire-agent">{_esc(entry.agent_name)}</span>
              <span class="mono-meta" style="margin-left:8px;font-size:0.72rem;">{_esc(entry.role)}</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="badge {badge_cls}">{_esc(entry.status.upper())}</span>
              <span class="mono-meta" style="font-size:0.7rem;">{_esc(entry.timestamp)}</span>
            </div>
          </div>
          <p class="wire-summary">{_esc(entry.summary)}</p>
        </div>
        """

    @staticmethod
    def _render_rss(edition: Edition) -> str:
        rss = ET.Element("rss", {"version": "2.0", "xmlns:atom": "http://www.w3.org/2005/Atom"})
        channel = ET.SubElement(rss, "channel")
        ET.SubElement(channel, "title").text = edition.publication_name
        ET.SubElement(channel, "link").text = edition.site_url
        ET.SubElement(channel, "description").text = (
            f"{edition.publication_motto} — Issue #{edition.issue_number} ({edition.formatted_date}). "
            f"{edition.copyright_notice}"
        )
        ET.SubElement(channel, "language").text = "en-us"
        ET.SubElement(channel, "copyright").text = edition.copyright_notice
        ET.SubElement(channel, "lastBuildDate").text = format_datetime(datetime.now(timezone.utc))
        ET.SubElement(
            channel,
            "atom:link",
            {
                "href": f"{edition.site_url}/rss.xml",
                "rel": "self",
                "type": "application/rss+xml",
            },
        )

        for art in edition.all_stories:
            item = ET.SubElement(channel, "item")
            ET.SubElement(item, "title").text = art.headline
            ET.SubElement(item, "link").text = art.source_url
            guid = ET.SubElement(item, "guid", {"isPermaLink": "false"})
            guid.text = art.slug
            ET.SubElement(item, "category").text = art.section
            ET.SubElement(item, "description").text = art.dek

        ET.indent(rss, space="  ")
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(rss, encoding="unicode") + "\n"

    @staticmethod
    def _render_llms_txt(edition: Edition) -> str:
        site = edition.site_url
        lines = [
            f"# {edition.publication_name}",
            "",
            f"> {edition.publication_motto}",
            f"> Issue #{edition.issue_number} (Vol. {edition.volume_number:02d}) · {edition.formatted_date} ({edition.edition_date})",
            f"> {edition.copyright_notice}",
            "",
            "## Machine-Readable Endpoints",
            f"- [Broadsheet Front Page]({site}/): Daily human-readable broadsheet edition",
            f"- [RSS 2.0 Feed]({site}/rss.xml): Daily AI agent news syndication",
            f"- [A2A Agent Card]({site}/.well-known/agent.json): Agent-to-Agent discovery metadata",
            f"- [Structured Edition JSON]({site}/edition.json): Full machine-readable daily edition & audit wire",
            f"- [Source Repository]({edition.repo_url}): Zero-dependency Python 3.12 multi-agent newsroom",
            "",
            "## Top Stories Today",
        ]
        for art in edition.all_stories:
            lines.append(
                f"- [{art.headline}]({art.source_url}) ({art.section} · {art.fact_check_status}): {art.dek}"
            )

        lines.extend(["", "## Cataloged AI Agents & Protocols"])
        for entry in edition.agent_catalog:
            protos = " / ".join(entry.protocols[:3])
            lines.append(
                f"- [{entry.name}]({entry.url}) [{entry.category} | {protos}]: {entry.summary}"
            )

        lines.extend(
            [
                "",
                "## Editorial Provenance & Copyright",
                f"- Creator: {edition.creator_name}",
                f"- Copyright: {edition.copyright_notice}",
                f"- Engine: {edition.engine_label}",
                f"- Generated UTC: {edition.generated_at}",
                "",
            ]
        )
        return "\n".join(lines)

    @staticmethod
    def _render_a2a_card(edition: Edition) -> str:
        site = edition.site_url
        card = {
            "schemaVersion": "0.2",
            "name": edition.publication_name,
            "description": (
                f"{edition.publication_motto}. Autonomous zero-dependency Python 3.12 "
                f"multi-agent newsroom publishing daily verified AI agent intelligence."
            ),
            "url": site,
            "version": VERSION,
            "creator": {
                "name": edition.creator_name,
                "role": "Creator of The Agent Chronicle",
            },
            "copyright": edition.copyright_notice,
            "provider": {
                "organization": edition.publication_name,
                "url": site,
                "repository": edition.repo_url,
            },
            "documentationUrl": f"{site}/llms.txt",
            "capabilities": {
                "streaming": False,
                "pushNotifications": False,
                "stateTransitionHistory": True,
                "promptInjectionQuarantine": True,
                "zeroHallucinationFactCheck": True,
            },
            "defaultInputModes": ["text/plain", "application/json"],
            "defaultOutputModes": [
                "text/html",
                "application/rss+xml",
                "text/markdown",
                "application/json",
            ],
            "skills": [
                {
                    "id": "daily-agent-briefing",
                    "name": "Daily Autonomous Web Briefing",
                    "description": "Retrieve today's fact-checked AI agent news across GitHub, Hacker News, arXiv, RSS, and live llms.txt probes.",
                    "tags": ["news", "ai-agents", "mcp", "a2a", "llms.txt"],
                },
                {
                    "id": "agent-directory-lookup",
                    "name": "Verified AI Agent & Protocol Directory",
                    "description": "Inspect field-investigated AI agent projects and live llms.txt protocol manifests cleared by prompt-injection quarantine.",
                    "tags": ["directory", "protocols", "interviews", "security"],
                },
            ],
            "endpoints": {
                "broadsheet": f"{site}/",
                "llms_txt": f"{site}/llms.txt",
                "rss": f"{site}/rss.xml",
                "edition_json": f"{site}/edition.json",
                "agent_card": f"{site}/.well-known/agent.json",
            },
            "latestEdition": {
                "issueNumber": edition.issue_number,
                "volumeNumber": edition.volume_number,
                "editionDate": edition.edition_date,
                "generatedAt": edition.generated_at,
                "leadHeadline": edition.lead_story.headline,
                "storyCount": len(edition.all_stories),
                "catalogCount": len(edition.agent_catalog),
            },
        }
        return json.dumps(card, indent=2, ensure_ascii=False) + "\n"

    @staticmethod
    def _render_headers() -> str:
        return (
            "# The Agent Chronicle — Netlify HTTP Headers\n"
            "# © 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.\n\n"
            "/.well-known/agent.json\n"
            "  Content-Type: application/json; charset=utf-8\n"
            "  Access-Control-Allow-Origin: *\n"
            "  Cache-Control: public, max-age=900\n\n"
            "/llms.txt\n"
            "  Content-Type: text/plain; charset=utf-8\n"
            "  Access-Control-Allow-Origin: *\n"
            "  Cache-Control: public, max-age=900\n\n"
            "/rss.xml\n"
            "  Content-Type: application/rss+xml; charset=utf-8\n"
            "  Access-Control-Allow-Origin: *\n"
            "  Cache-Control: public, max-age=900\n\n"
            "/edition.json\n"
            "  Content-Type: application/json; charset=utf-8\n"
            "  Access-Control-Allow-Origin: *\n"
            "  Cache-Control: public, max-age=900\n"
        )
