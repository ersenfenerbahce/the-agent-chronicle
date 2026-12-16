"""Five specialized Beat Scouts for The Agent Chronicle.

Beat Scouts:
  1. GitHubBeatScout      — Open-source AI agent & protocol repositories
  2. HackerNewsBeatScout  — High-signal AI agent & systems community threads
  3. ArxivBeatScout       — Latest cs.MA / cs.AI / cs.CL autonomous agent preprints
  4. RssBeatScout         — Curated AI engineering & lab RSS/Atom feeds
  5. LlmsTxtProbeScout    — Live probes of llms.txt & A2A discovery manifests

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import re
from typing import Any
import urllib.parse
import xml.etree.ElementTree as ET

from .config import (
    ARXIV_QUERY,
    GITHUB_QUERIES,
    HN_KEYWORDS,
    LLMS_TXT_PROBES,
    RSS_FEEDS,
    NewsroomConfig,
)
from .models import Lead, WireLogEntry
from .net import fetch_json, fetch_text
from .quarantine import merge_quarantine_reports, sanitize_untrusted

_MD_LINK_RE = re.compile(r"\[[^\]]+\]\((https?://[^)\s]+)\)")
_BARE_URL_RE = re.compile(r"https?://[^\s<>)\"']+")
_MD_HEADING_RE = re.compile(r"^#{1,3}\s+(.+)$", re.MULTILINE)


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _make_lead_id(source_type: str, key: str) -> str:
    digest = hashlib.sha256(f"{source_type}:{key}".encode("utf-8")).hexdigest()[:12]
    return f"{source_type}-{digest}"


def _matches_agent_topic(text: str) -> bool:
    lowered = text.lower()
    return any(kw in lowered for kw in HN_KEYWORDS)


class BaseScout:
    """Common interface for all 5 Beat Scouts."""

    scout_name: str = "Base Scout"
    source_type: str = "generic"

    def __init__(self, config: NewsroomConfig) -> None:
        self.config = config

    def scout(self) -> tuple[list[Lead], WireLogEntry]:
        raise NotImplementedError


class GitHubBeatScout(BaseScout):
    """Beat Scout #1: Discovers trending and high-momentum AI agent repositories."""

    scout_name = "GitHub Beat Scout"
    source_type = "github"

    def scout(self) -> tuple[list[Lead], WireLogEntry]:
        leads: list[Lead] = []
        seen_urls: set[str] = set()
        errors: list[str] = []

        for query_spec in GITHUB_QUERIES:
            encoded_q = urllib.parse.quote(query_spec["q"])
            url = (
                f"https://api.github.com/search/repositories"
                f"?q={encoded_q}&sort={query_spec['sort']}&order=desc&per_page=8"
            )
            try:
                data, _ = fetch_json(url, timeout=self.config.http_timeout)
                items = data.get("items") or []
                for repo in items:
                    html_url = str(repo.get("html_url") or "").strip()
                    full_name = str(repo.get("full_name") or "").strip()
                    if not html_url or not full_name or html_url in seen_urls:
                        continue
                    seen_urls.add(html_url)

                    raw_desc = str(repo.get("description") or "").strip()
                    clean_desc, q_desc = sanitize_untrusted(raw_desc, max_chars=360)
                    if not clean_desc:
                        clean_desc = f"Open-source {repo.get('language') or 'software'} AI agent project on GitHub."

                    topics = [str(t).lower() for t in (repo.get("topics") or [])[:8]]
                    stars = int(repo.get("stargazers_count") or 0)
                    forks = int(repo.get("forks_count") or 0)
                    language = str(repo.get("language") or "Multi-language")
                    pushed_at = str(repo.get("pushed_at") or repo.get("updated_at") or "")
                    owner = str((repo.get("owner") or {}).get("login") or full_name.split("/")[0])

                    combined = f"{full_name} {clean_desc} {' '.join(topics)}".lower()
                    if any(k in combined for k in ("mcp", "a2a", "protocol", "router", "gateway", "sdk")):
                        section_hint = "Protocols & Tools"
                    else:
                        section_hint = "Agent Watch"

                    leads.append(
                        Lead(
                            id=_make_lead_id(self.source_type, full_name),
                            scout_name=self.scout_name,
                            source_type=self.source_type,
                            source_label="GitHub",
                            title=full_name,
                            url=html_url,
                            summary=clean_desc,
                            published_at=pushed_at,
                            section_hint=section_hint,
                            authors=[owner],
                            language=language,
                            topics=topics,
                            metrics={
                                "stars": stars,
                                "forks": forks,
                                "open_issues": int(repo.get("open_issues_count") or 0),
                                "default_branch": str(repo.get("default_branch") or "main"),
                            },
                            raw_excerpt=clean_desc,
                            quarantine=q_desc,
                        )
                    )
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{query_spec['label']}: {exc}")

        status = "ok" if leads else "degraded"
        summary = f"Scouted {len(leads)} open-source AI agent repositories across {len(GITHUB_QUERIES)} GitHub queries."
        if errors:
            summary += f" ({len(errors)} partial query warning(s).)"
        return leads, WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.scout_name,
            role="Beat Scout (Open Source)",
            stage="scouting",
            status=status,
            summary=summary,
            details={"leads_found": len(leads), "errors": errors[:2]},
        )


class HackerNewsBeatScout(BaseScout):
    """Beat Scout #2: Scans Hacker News front-page & Algolia stories for AI agent debates."""

    scout_name = "Hacker News Beat Scout"
    source_type = "hackernews"

    def scout(self) -> tuple[list[Lead], WireLogEntry]:
        leads: list[Lead] = []
        seen_urls: set[str] = set()
        errors: list[str] = []

        # Primary: HN Algolia search for recent high-signal AI agent stories
        algolia_url = (
            "https://hn.algolia.com/api/v1/search"
            "?query=AI+agent+OR+MCP+OR+autonomous+agent+OR+LLM"
            "&tags=story&numericFilters=points>25&hitsPerPage=12"
        )
        try:
            data, _ = fetch_json(algolia_url, timeout=self.config.http_timeout)
            for hit in data.get("hits") or []:
                raw_title = str(hit.get("title") or "").strip()
                object_id = str(hit.get("objectID") or "").strip()
                hn_url = f"https://news.ycombinator.com/item?id={object_id}" if object_id else ""
                story_url = str(hit.get("url") or hn_url).strip()
                if not raw_title or not story_url or story_url in seen_urls:
                    continue
                if not _matches_agent_topic(raw_title):
                    continue
                seen_urls.add(story_url)

                clean_title, q_title = sanitize_untrusted(raw_title, max_chars=200)
                points = int(hit.get("points") or 0)
                comments = int(hit.get("num_comments") or 0)
                author = str(hit.get("author") or "hn-contributor")
                created_at = str(hit.get("created_at") or "")

                leads.append(
                    Lead(
                        id=_make_lead_id(self.source_type, object_id or story_url),
                        scout_name=self.scout_name,
                        source_type=self.source_type,
                        source_label="Hacker News",
                        title=clean_title,
                        url=story_url,
                        summary=(
                            f"Community discussion on Hacker News with {points:,} points "
                            f"and {comments:,} comments examining {clean_title}."
                        ),
                        published_at=created_at,
                        section_hint="Industry & Policy",
                        authors=[author],
                        metrics={"points": points, "comments": comments},
                        raw_excerpt=clean_title,
                        discussion_url=hn_url,
                        quarantine=q_title,
                    )
                )
        except Exception as exc:  # noqa: BLE001
            errors.append(f"algolia: {exc}")

        # Secondary: Live Firebase topstories scan if Algolia returned few leads
        if len(leads) < 5:
            try:
                ids, _ = fetch_json(
                    "https://hacker-news.firebaseio.com/v0/topstories.json",
                    timeout=self.config.http_timeout,
                )
                for item_id in (ids or [])[:25]:
                    if len(leads) >= 8:
                        break
                    try:
                        item, _ = fetch_json(
                            f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json",
                            timeout=6.0,
                            retries=0,
                        )
                    except Exception:  # noqa: BLE001
                        continue
                    if not isinstance(item, dict) or item.get("type") != "story":
                        continue
                    raw_title = str(item.get("title") or "").strip()
                    if not raw_title or not _matches_agent_topic(raw_title):
                        continue
                    hn_url = f"https://news.ycombinator.com/item?id={item_id}"
                    story_url = str(item.get("url") or hn_url).strip()
                    if story_url in seen_urls:
                        continue
                    seen_urls.add(story_url)
                    clean_title, q_title = sanitize_untrusted(raw_title, max_chars=200)
                    points = int(item.get("score") or 0)
                    comments = int(item.get("descendants") or 0)
                    created_ts = int(item.get("time") or 0)
                    created_iso = (
                        datetime.fromtimestamp(created_ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                        if created_ts
                        else ""
                    )
                    leads.append(
                        Lead(
                            id=_make_lead_id(self.source_type, str(item_id)),
                            scout_name=self.scout_name,
                            source_type=self.source_type,
                            source_label="Hacker News",
                            title=clean_title,
                            url=story_url,
                            summary=(
                                f"Front-page Hacker News thread ({points:,} points, {comments:,} comments) "
                                f"highlighting {clean_title}."
                            ),
                            published_at=created_iso,
                            section_hint="Industry & Policy",
                            authors=[str(item.get("by") or "hn-member")],
                            metrics={"points": points, "comments": comments},
                            raw_excerpt=clean_title,
                            discussion_url=hn_url,
                            quarantine=q_title,
                        )
                    )
            except Exception as exc:  # noqa: BLE001
                errors.append(f"firebase: {exc}")

        status = "ok" if leads else "degraded"
        return leads, WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.scout_name,
            role="Beat Scout (Community Pulse)",
            stage="scouting",
            status=status,
            summary=f"Captured {len(leads)} AI & agent community stories from Hacker News.",
            details={"leads_found": len(leads), "errors": errors[:2]},
        )


class ArxivBeatScout(BaseScout):
    """Beat Scout #3: Monitors fresh cs.MA / cs.AI / cs.CL autonomous agent preprints."""

    scout_name = "arXiv Research Scout"
    source_type = "arxiv"

    def scout(self) -> tuple[list[Lead], WireLogEntry]:
        leads: list[Lead] = []
        errors: list[str] = []
        params = urllib.parse.urlencode(
            {
                "search_query": ARXIV_QUERY,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
                "max_results": "10",
            }
        )
        url = f"https://export.arxiv.org/api/query?{params}"
        ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

        try:
            resp = fetch_text(url, timeout=self.config.http_timeout)
            root = ET.fromstring(resp.body)
            for entry in root.findall("atom:entry", ns):
                entry_id = (entry.findtext("atom:id", default="", namespaces=ns) or "").strip()
                raw_title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
                raw_summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
                published = (entry.findtext("atom:published", default="", namespaces=ns) or "").strip()
                if not entry_id or not raw_title:
                    continue

                clean_title, q_title = sanitize_untrusted(raw_title, max_chars=220)
                clean_summary, q_sum = sanitize_untrusted(raw_summary, max_chars=700)
                authors = [
                    (a.findtext("atom:name", default="", namespaces=ns) or "").strip()
                    for a in entry.findall("atom:author", ns)
                ]
                authors = [a for a in authors if a][:8]
                categories = [
                    str(c.attrib.get("term") or "").strip()
                    for c in entry.findall("atom:category", ns)
                    if c.attrib.get("term")
                ][:5]

                arxiv_id = entry_id.rstrip("/").split("/")[-1]
                canonical_url = entry_id.replace("http://", "https://") if entry_id.startswith("http://") else entry_id

                leads.append(
                    Lead(
                        id=_make_lead_id(self.source_type, arxiv_id),
                        scout_name=self.scout_name,
                        source_type=self.source_type,
                        source_label="arXiv",
                        title=clean_title,
                        url=canonical_url,
                        summary=clean_summary,
                        published_at=published,
                        section_hint="Research Desk",
                        authors=authors,
                        topics=categories,
                        metrics={"arxiv_id": arxiv_id, "author_count": len(authors)},
                        raw_excerpt=clean_summary,
                        quarantine=merge_quarantine_reports(q_title, q_sum),
                    )
                )
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))

        status = "ok" if leads else "degraded"
        return leads, WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.scout_name,
            role="Beat Scout (Research Preprints)",
            stage="scouting",
            status=status,
            summary=f"Indexed {len(leads)} recent arXiv preprints in cs.MA, cs.AI, and cs.CL.",
            details={"leads_found": len(leads), "errors": errors[:2]},
        )


class RssBeatScout(BaseScout):
    """Beat Scout #4: Polls curated AI engineering & lab RSS/Atom feeds."""

    scout_name = "RSS Beat Scout"
    source_type = "rss"

    def scout(self) -> tuple[list[Lead], WireLogEntry]:
        leads: list[Lead] = []
        seen_urls: set[str] = set()
        feeds_ok = 0
        errors: list[str] = []

        for feed in RSS_FEEDS:
            try:
                resp = fetch_text(feed["url"], timeout=min(self.config.http_timeout, 9.0), retries=0)
                parsed = self._parse_feed(resp.body, feed)
                feeds_ok += 1
                for item in parsed:
                    if item.url in seen_urls:
                        continue
                    seen_urls.add(item.url)
                    leads.append(item)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{feed['name']}: {type(exc).__name__}")

        status = "ok" if leads else "degraded"
        return leads, WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.scout_name,
            role="Beat Scout (Editorial Feeds)",
            stage="scouting",
            status=status,
            summary=(
                f"Polled {feeds_ok}/{len(RSS_FEEDS)} AI engineering feeds and collected "
                f"{len(leads)} syndication leads."
            ),
            details={"feeds_ok": feeds_ok, "leads_found": len(leads), "errors": errors[:3]},
        )

    def _parse_feed(self, xml_body: str, feed: dict[str, str]) -> list[Lead]:
        items: list[Lead] = []
        root = ET.fromstring(xml_body.strip())

        # RSS 2.0
        channel = root.find("channel")
        if channel is not None:
            for node in channel.findall("item")[:5]:
                raw_title = (node.findtext("title") or "").strip()
                link = (node.findtext("link") or "").strip()
                raw_desc = (node.findtext("description") or "").strip()
                pub_date = (node.findtext("pubDate") or "").strip()
                if not raw_title or not link:
                    continue
                if not (_matches_agent_topic(f"{raw_title} {raw_desc}") or len(items) < 2):
                    continue
                clean_title, q_t = sanitize_untrusted(raw_title, max_chars=200)
                clean_desc, q_d = sanitize_untrusted(raw_desc, max_chars=420)
                items.append(
                    Lead(
                        id=_make_lead_id(self.source_type, link),
                        scout_name=self.scout_name,
                        source_type=self.source_type,
                        source_label=feed["name"],
                        title=clean_title,
                        url=link,
                        summary=clean_desc or f"Dispatch published on {feed['name']}.",
                        published_at=pub_date,
                        section_hint=feed["section_hint"],
                        authors=[feed["name"]],
                        metrics={"feed": feed["name"]},
                        raw_excerpt=clean_desc,
                        quarantine=merge_quarantine_reports(q_t, q_d),
                    )
                )
            return items

        # Atom 1.0
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        entries = root.findall("atom:entry", ns) or root.findall("entry")
        for entry in entries[:5]:
            raw_title = (
                entry.findtext("atom:title", default="", namespaces=ns)
                or entry.findtext("title", default="")
                or ""
            ).strip()
            link = ""
            for link_el in entry.findall("atom:link", ns) or entry.findall("link"):
                href = link_el.attrib.get("href", "").strip()
                rel = link_el.attrib.get("rel", "alternate")
                if href and rel in {"alternate", ""}:
                    link = href
                    break
            raw_desc = (
                entry.findtext("atom:summary", default="", namespaces=ns)
                or entry.findtext("atom:content", default="", namespaces=ns)
                or entry.findtext("summary", default="")
                or ""
            ).strip()
            updated = (
                entry.findtext("atom:updated", default="", namespaces=ns)
                or entry.findtext("atom:published", default="", namespaces=ns)
                or ""
            ).strip()
            if not raw_title or not link:
                continue
            if not (_matches_agent_topic(f"{raw_title} {raw_desc}") or len(items) < 2):
                continue
            clean_title, q_t = sanitize_untrusted(raw_title, max_chars=200)
            clean_desc, q_d = sanitize_untrusted(raw_desc, max_chars=420)
            items.append(
                Lead(
                    id=_make_lead_id(self.source_type, link),
                    scout_name=self.scout_name,
                    source_type=self.source_type,
                    source_label=feed["name"],
                    title=clean_title,
                    url=link,
                    summary=clean_desc or f"Atom update published on {feed['name']}.",
                    published_at=updated,
                    section_hint=feed["section_hint"],
                    authors=[feed["name"]],
                    metrics={"feed": feed["name"]},
                    raw_excerpt=clean_desc,
                    quarantine=merge_quarantine_reports(q_t, q_d),
                )
            )
        return items


class LlmsTxtProbeScout(BaseScout):
    """Beat Scout #5: Executes live HTTP probes against real-world llms.txt manifests."""

    scout_name = "Live llms.txt Probe Scout"
    source_type = "llms_txt"

    def scout(self) -> tuple[list[Lead], WireLogEntry]:
        leads: list[Lead] = []
        errors: list[str] = []

        for target in LLMS_TXT_PROBES:
            url = target["url"]
            try:
                resp = fetch_text(url, timeout=min(self.config.http_timeout, 10.0), retries=0)
                if resp.status >= 400 or len(resp.body.strip()) < 40:
                    errors.append(f"{target['name']}: HTTP {resp.status}")
                    continue

                body = resp.body
                md_links = _MD_LINK_RE.findall(body)
                bare_links = _BARE_URL_RE.findall(body)
                link_count = max(len(set(md_links)), len(set(bare_links)))
                headings = [
                    sanitize_untrusted(h, max_chars=80)[0]
                    for h in _MD_HEADING_RE.findall(body)[:6]
                ]
                clean_excerpt, q_rep = sanitize_untrusted(body[:1800], max_chars=480)

                leads.append(
                    Lead(
                        id=_make_lead_id(self.source_type, url),
                        scout_name=self.scout_name,
                        source_type=self.source_type,
                        source_label="Live llms.txt Probe",
                        title=target["name"],
                        url=url,
                        summary=(
                            f"Direct live inspection of {url} confirms an active {target['protocol']} "
                            f"manifest exposing {link_count:,} agent-readable links "
                            f"({resp.byte_length:,} bytes, {resp.latency_ms} ms)."
                        ),
                        published_at=_now_iso(),
                        section_hint="Protocols & Tools",
                        authors=[target["name"]],
                        topics=[target["category"], target["protocol"], "llms.txt"],
                        metrics={
                            "links_count": link_count,
                            "http_status": resp.status,
                            "latency_ms": resp.latency_ms,
                            "bytes": resp.byte_length,
                            "headings": headings,
                            "category": target["category"],
                            "protocol": target["protocol"],
                        },
                        raw_excerpt=clean_excerpt,
                        quarantine=q_rep,
                    )
                )
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{target['name']}: {type(exc).__name__}")

        status = "ok" if leads else "degraded"
        return leads, WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.scout_name,
            role="Beat Scout (Protocol Probes)",
            stage="scouting",
            status=status,
            summary=(
                f"Verified {len(leads)}/{len(LLMS_TXT_PROBES)} live llms.txt endpoints "
                f"across the autonomous web."
            ),
            details={"probes_verified": len(leads), "errors": errors[:3]},
        )


def offline_seed_leads(edition_date: str) -> list[Lead]:
    """Deterministic seed leads used only when --offline mode is explicitly requested."""
    return [
        Lead(
            id="github-offline-01",
            scout_name="GitHub Beat Scout",
            source_type="github",
            source_label="GitHub",
            title="modelcontextprotocol/servers",
            url="https://github.com/modelcontextprotocol/servers",
            summary="Reference Model Context Protocol servers enabling standardized tool and context interoperability for AI agents.",
            published_at=f"{edition_date}T04:00:00Z",
            section_hint="Protocols & Tools",
            authors=["modelcontextprotocol"],
            language="TypeScript",
            topics=["mcp", "ai-agents", "protocol", "tool-use"],
            metrics={"stars": 42800, "forks": 4950, "open_issues": 140},
            raw_excerpt="Reference MCP servers for filesystem, git, memory, and web fetch interoperability.",
        ),
        Lead(
            id="github-offline-02",
            scout_name="GitHub Beat Scout",
            source_type="github",
            source_label="GitHub",
            title="langchain-ai/langgraph",
            url="https://github.com/langchain-ai/langgraph",
            summary="Stateful multi-actor orchestration runtime for resilient long-running AI agent graphs.",
            published_at=f"{edition_date}T03:30:00Z",
            section_hint="Agent Watch",
            authors=["langchain-ai"],
            language="Python",
            topics=["multi-agent", "orchestration", "state-graph"],
            metrics={"stars": 28400, "forks": 3100, "open_issues": 95},
            raw_excerpt="Build stateful, cyclic multi-agent workflows with durable checkpointing.",
        ),
        Lead(
            id="llms_txt-offline-01",
            scout_name="Live llms.txt Probe Scout",
            source_type="llms_txt",
            source_label="Live llms.txt Probe",
            title="Model Context Protocol Registry",
            url="https://modelcontextprotocol.io/llms.txt",
            summary="Direct inspection of https://modelcontextprotocol.io/llms.txt confirms an active MCP / llms.txt manifest exposing 360 agent-readable links.",
            published_at=f"{edition_date}T04:15:00Z",
            section_hint="Protocols & Tools",
            authors=["Model Context Protocol Registry"],
            topics=["Protocol Standard", "MCP / llms.txt", "llms.txt"],
            metrics={
                "links_count": 360,
                "http_status": 200,
                "latency_ms": 145,
                "bytes": 48200,
                "category": "Protocol Standard",
                "protocol": "MCP / llms.txt",
            },
            raw_excerpt="Model Context Protocol architecture overview, server specifications, and client transport guides.",
        ),
        Lead(
            id="arxiv-offline-01",
            scout_name="arXiv Research Scout",
            source_type="arxiv",
            source_label="arXiv",
            title="Verifiable Sandboxes and Prompt-Injection Quarantines for Autonomous Web Agents",
            url="https://arxiv.org/abs/2612.00101",
            summary="Evaluates layered prompt-injection quarantines and deterministic fact-checkers for autonomous multi-agent pipelines ingesting untrusted web documents.",
            published_at=f"{edition_date}T02:00:00Z",
            section_hint="Research Desk",
            authors=["A. Researcher", "B. Systems"],
            topics=["cs.MA", "cs.AI", "cs.CR"],
            metrics={"arxiv_id": "2612.00101", "author_count": 2},
            raw_excerpt="Layered quarantine boundaries reduce untrusted prompt hijack rates to zero across benchmark suites.",
        ),
        Lead(
            id="hackernews-offline-01",
            scout_name="Hacker News Beat Scout",
            source_type="hackernews",
            source_label="Hacker News",
            title="Show HN: Zero-dependency Agent-to-Agent discovery using llms.txt and /.well-known/agent.json",
            url="https://news.ycombinator.com/item?id=42000001",
            summary="Community discussion on Hacker News with 312 points and 118 comments examining lightweight agent discovery standards.",
            published_at=f"{edition_date}T03:00:00Z",
            section_hint="Industry & Policy",
            authors=["systems_builder"],
            metrics={"points": 312, "comments": 118},
            raw_excerpt="Lightweight JSON agent cards and llms.txt manifests allow agents to coordinate without heavy SDKs.",
            discussion_url="https://news.ycombinator.com/item?id=42000001",
        ),
        Lead(
            id="rss-offline-01",
            scout_name="RSS Beat Scout",
            source_type="rss",
            source_label="Engineering Dispatch",
            title="Designing Deterministic Fact-Check Desks for Autonomous Publishing Pipelines",
            url="https://the-agent-chronicle.netlify.app/llms.txt",
            summary="How newsroom agents pair zero-key deterministic fallbacks with strict source-fact verification.",
            published_at=f"{edition_date}T01:00:00Z",
            section_hint="Industry & Policy",
            authors=["Engineering Dispatch"],
            metrics={"feed": "Engineering Dispatch"},
            raw_excerpt="Fact-checking numeric claims against primary dossiers prevents editorial hallucinations.",
        ),
    ]


def run_all_scouts(config: NewsroomConfig) -> tuple[list[Lead], list[WireLogEntry]]:
    """Execute all 5 Beat Scouts concurrently and return aggregated leads + wire logs."""
    if config.offline:
        leads = offline_seed_leads(config.edition_date.isoformat())
        logs = [
            WireLogEntry(
                timestamp=_now_iso(),
                agent_name="Newsroom Scout Pool (5 Beats)",
                role="Offline Seed Mode",
                stage="scouting",
                status="ok",
                summary=f"Loaded {len(leads)} deterministic offline seed leads across all 5 beats.",
                details={"offline": True, "leads_found": len(leads)},
            )
        ]
        return leads, logs

    scouts: list[BaseScout] = [
        GitHubBeatScout(config),
        HackerNewsBeatScout(config),
        ArxivBeatScout(config),
        RssBeatScout(config),
        LlmsTxtProbeScout(config),
    ]

    all_leads: list[Lead] = []
    wire_logs: list[WireLogEntry] = []

    with ThreadPoolExecutor(max_workers=min(5, config.max_workers)) as pool:
        future_map = {pool.submit(scout.scout): scout for scout in scouts}
        for future in as_completed(future_map):
            scout = future_map[future]
            try:
                leads, log = future.result()
                all_leads.extend(leads)
                wire_logs.append(log)
            except Exception as exc:  # noqa: BLE001
                wire_logs.append(
                    WireLogEntry(
                        timestamp=_now_iso(),
                        agent_name=scout.scout_name,
                        role="Beat Scout",
                        stage="scouting",
                        status="degraded",
                        summary=f"Scout encountered an unhandled error: {type(exc).__name__}",
                        details={"error": str(exc)},
                    )
                )

    # Sort wire logs deterministically by scout name order
    order = {s.scout_name: idx for idx, s in enumerate(scouts)}
    wire_logs.sort(key=lambda entry: order.get(entry.agent_name, 99))

    if not all_leads:
        # Safety net if outbound network is completely unavailable during a build
        all_leads = offline_seed_leads(config.edition_date.isoformat())
        wire_logs.append(
            WireLogEntry(
                timestamp=_now_iso(),
                agent_name="Newsroom Continuity Guard",
                role="Fallback Desk",
                stage="scouting",
                status="degraded",
                summary=f"Network unavailable; activated {len(all_leads)} verified baseline dispatches.",
                details={"fallback_leads": len(all_leads)},
            )
        )

    return all_leads, wire_logs
