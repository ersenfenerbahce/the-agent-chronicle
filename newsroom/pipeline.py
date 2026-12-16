"""End-to-end Multi-Agent Newsroom Pipeline Orchestrator.

Coordinates all agents in sequence:
  1. 5 Beat Scouts (GitHub, Hacker News, arXiv, RSS, Live llms.txt Probes)
  2. Field Investigator & Agent Interviewer + Prompt-Injection Quarantine Guard
  3. Managing Editor
  4. Beat Journalists Desk (Pluggable Free LLM / Zero-Key Deterministic Fallback)
  5. Zero-Hallucination Fact-Checker
  6. Distribution Desk
  7. Broadsheet HTML + RSS + llms.txt + A2A /.well-known/agent.json Publisher

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from . import compute_issue_number, compute_volume_number
from .config import NewsroomConfig
from .distribution import DistributionDeskAgent
from .editor import ManagingEditorAgent
from .fact_checker import FactCheckerAgent
from .investigator import FieldInvestigatorAgent
from .journalists import BeatJournalistsDesk
from .llm import EditorialLLMClient
from .models import Edition, WireLogEntry
from .publisher import BroadsheetPublisherAgent
from .scouts import run_all_scouts
from .sponsors import load_sponsorships


def format_edition_date(config: NewsroomConfig) -> str:
    """Format date as 'Wednesday, December 16, 2026' without platform-specific %-d issues."""
    d = config.edition_date
    return f"{d.strftime('%A')}, {d.strftime('%B')} {d.day}, {d.year}"


def run_newsroom_pipeline(config: NewsroomConfig) -> tuple[Edition, list[Path]]:
    """Execute the full autonomous multi-agent newspaper pipeline and publish output."""
    issue_number = compute_issue_number(config.edition_date)
    volume_number = compute_volume_number(issue_number)
    formatted_date = format_edition_date(config)
    wire_log: list[WireLogEntry] = []

    # Stage 1: 5 Beat Scouts (parallel)
    leads, scout_logs = run_all_scouts(config)
    wire_log.extend(scout_logs)
    leads_by_id = {lead.id: lead for lead in leads}

    # Stage 2: Field Investigator & Agent Interviewer with Prompt-Injection Quarantine
    investigator = FieldInvestigatorAgent(config)
    dossiers, agent_catalog, inv_logs = investigator.investigate_batch(leads)
    wire_log.extend(inv_logs)

    # Stage 3: Managing Editor
    editor = ManagingEditorAgent(config)
    assignments, editor_log = editor.plan_edition(leads, dossiers)
    wire_log.append(editor_log)

    # Stage 4: Beat Journalists (pluggable free LLM or zero-key deterministic fallback)
    llm_client = EditorialLLMClient(config.llm_provider)
    journalists = BeatJournalistsDesk(config, llm_client)
    drafted_articles, journalist_log = journalists.draft_articles(assignments)
    wire_log.append(journalist_log)

    # Stage 5: Zero-Hallucination Fact-Checker
    fact_checker = FactCheckerAgent()
    verified_articles, fc_log = fact_checker.verify_edition(drafted_articles, leads_by_id, dossiers)
    wire_log.append(fc_log)

    # Partition stories by editorial slot
    lead_story = verified_articles[0]
    features = [a for a in verified_articles[1:] if a.story_slot == "feature"]
    briefs = [a for a in verified_articles[1:] if a.story_slot == "brief"]
    research_stories = [a for a in verified_articles[1:] if a.story_slot == "research_digest"]

    # Ensure sections always look balanced even in minimal/offline runs
    if not features:
        features = verified_articles[1:4]
    if not briefs:
        briefs = verified_articles[1:5]

    # Stage 6: Distribution Desk
    distribution = DistributionDeskAgent(config)
    dist_kit, dist_log = distribution.prepare_kit(
        issue_number=issue_number,
        formatted_date=formatted_date,
        articles=verified_articles,
        catalog=agent_catalog,
    )
    wire_log.append(dist_log)

    # Stage 6b: Direct Broadsheet Sponsorships & Classifieds (strict editorial firewall)
    sponsorships, sponsor_log = load_sponsorships(config.sponsors_file, config.edition_date)
    wire_log.append(sponsor_log)

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    quarantined_total = sum(1 for d in dossiers.values() if d.quarantine.threat_level == "quarantined")
    verified_total = sum(1 for a in verified_articles if a.fact_check_status == "Verified")

    edition = Edition(
        issue_number=issue_number,
        volume_number=volume_number,
        edition_date=config.edition_date.isoformat(),
        formatted_date=formatted_date,
        generated_at=generated_at,
        engine_label=llm_client.active_engine_label,
        publication_name=config.publication_name,
        publication_motto=config.publication_motto,
        creator_name=config.creator_name,
        copyright_notice=config.copyright_notice,
        site_url=config.site_url,
        repo_url=config.repo_url,
        netlify_site_id=config.netlify_site_id,
        lead_story=lead_story,
        features=features,
        briefs=briefs,
        research_stories=research_stories,
        all_stories=verified_articles,
        agent_catalog=agent_catalog,
        distribution_kit=dist_kit,
        sponsorships=sponsorships,
        wire_log=wire_log,
        stats={
            "leads_scouted": len(leads),
            "stories_published": len(verified_articles),
            "stories_verified": verified_total,
            "agents_cataloged": len(agent_catalog),
            "quarantined_payloads": quarantined_total,
            "active_sponsors": sponsorships.active_count,
            "agents_in_pipeline": len(wire_log) + 1,
        },
    )

    # Stage 7: Broadsheet + RSS + llms.txt + A2A /.well-known/agent.json Publisher
    publisher = BroadsheetPublisherAgent(config)
    # Include publisher log inside published edition so the Newsroom Wire shows all agents
    prelim_pub_log = WireLogEntry(
        timestamp=generated_at,
        agent_name=publisher.agent_name,
        role="Broadsheet HTML, RSS, llms.txt & A2A Publisher",
        stage="publishing",
        status="ok",
        summary=(
            f"Assembling Broadsheet HTML, RSS 2.0, llms.txt, A2A /.well-known/agent.json, "
            f"and edition.json for Issue #{issue_number} ({edition.edition_date})."
        ),
        details={"output_dir": str(config.output_dir), "issue_number": issue_number},
    )
    edition.wire_log.append(prelim_pub_log)
    written_files, final_pub_log = publisher.publish(edition)
    edition.wire_log[-1] = final_pub_log

    return edition, written_files
