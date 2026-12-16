"""Managing Editor Agent — deduplicates, scores, and assigns stories across beats.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any

from .config import NewsroomConfig
from .models import EditorialAssignment, FieldDossier, Lead, WireLogEntry

DESK_BYLINES: dict[str, tuple[str, str]] = {
    "Front Page": ("Lead Systems Desk", "Mira Vance · Chief Agent Correspondent"),
    "Protocols & Tools": ("Protocols & Standards Desk", "Devon Lin · Protocol Architecture Reporter"),
    "Agent Watch": ("Agent Watch Desk", "Nadia Okafor · Open-Source Agent Correspondent"),
    "Research Desk": ("Research Desk", "Dr. Aris Thorne · Preprint & Benchmarks Analyst"),
    "Industry & Policy": ("Industry & Policy Desk", "Soren Halvorsen · Ecosystem & Governance Reporter"),
}

_NORM_RE = re.compile(r"[^a-z0-9]+")


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _normalize_key(text: str) -> str:
    return _NORM_RE.sub(" ", text.lower()).strip()


class ManagingEditorAgent:
    """Balances source diversity, assigns story slots, and sets editorial angles."""

    agent_name = "Managing Editor"

    def __init__(self, config: NewsroomConfig) -> None:
        self.config = config

    def plan_edition(
        self, leads: list[Lead], dossiers: dict[str, FieldDossier]
    ) -> tuple[list[EditorialAssignment], WireLogEntry]:
        deduped = self._deduplicate(leads)
        scored: list[tuple[float, Lead, FieldDossier]] = []
        for lead in deduped:
            dossier = dossiers.get(lead.id)
            if not dossier:
                continue
            score = self._score_lead(lead, dossier)
            scored.append((score, lead, dossier))

        scored.sort(key=lambda item: item[0], reverse=True)

        # Build a diverse edition across all 5 beats up to config.max_stories
        selected: list[tuple[float, Lead, FieldDossier]] = []
        used_ids: set[str] = set()

        def pick_matching(predicate: Any, limit: int) -> None:
            count = 0
            for entry in scored:
                _, lead, _ = entry
                if lead.id in used_ids:
                    continue
                if predicate(lead):
                    selected.append(entry)
                    used_ids.add(lead.id)
                    count += 1
                    if count >= limit or len(selected) >= self.config.max_stories:
                        return

        # Ensure representation across every beat
        pick_matching(lambda l: l.source_type == "github", 4)
        pick_matching(lambda l: l.source_type == "llms_txt", 3)
        pick_matching(lambda l: l.source_type == "arxiv", 4)
        pick_matching(lambda l: l.source_type == "hackernews", 3)
        pick_matching(lambda l: l.source_type == "rss", 3)

        # Fill any remaining capacity with highest-scoring unselected leads
        for entry in scored:
            if len(selected) >= self.config.max_stories:
                break
            if entry[1].id not in used_ids:
                selected.append(entry)
                used_ids.add(entry[1].id)

        # Sort selected items so the highest-impact non-arXiv story leads the front page
        selected.sort(
            key=lambda e: (
                1 if e[1].source_type == "arxiv" else 0,
                -e[0],
            )
        )

        assignments: list[EditorialAssignment] = []
        non_research_rank = 0
        for score, lead, dossier in selected:
            if lead.source_type == "arxiv":
                section = "Research Desk"
                slot = "research_digest"
                angle = "Summarize core methodology, authors, and practical multi-agent engineering implications."
            else:
                if non_research_rank == 0:
                    section = "Front Page"
                    slot = "lead_feature"
                    angle = "Anchor today's broadsheet front page with primary telemetry, protocol analysis, and interview quotes."
                elif non_research_rank <= 3:
                    section = lead.section_hint if lead.section_hint != "Front Page" else "Agent Watch"
                    slot = "feature"
                    angle = "Deliver a full-column feature grounded in verified dossier evidence and ecosystem context."
                else:
                    section = lead.section_hint if lead.section_hint != "Front Page" else "Industry & Policy"
                    slot = "brief"
                    angle = "Write a tight, scannable daily wire brief focusing on verified facts and protocol relevance."
                non_research_rank += 1

            desk_name, byline = DESK_BYLINES.get(section, DESK_BYLINES["Agent Watch"])
            assignments.append(
                EditorialAssignment(
                    lead=lead,
                    dossier=dossier,
                    section=section,
                    story_slot=slot,
                    priority_score=round(score, 2),
                    desk_name=desk_name,
                    byline=byline,
                    angle_note=angle,
                )
            )

        # Ensure Front Page lead comes first, followed by features, briefs, research
        slot_order = {"lead_feature": 0, "feature": 1, "brief": 2, "research_digest": 3}
        assignments.sort(key=lambda a: (slot_order.get(a.story_slot, 9), -a.priority_score))

        section_counts: dict[str, int] = {}
        for item in assignments:
            section_counts[item.section] = section_counts.get(item.section, 0) + 1

        log = WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.agent_name,
            role="Editorial Direction & Lineup",
            stage="editing",
            status="ok",
            summary=(
                f"Deduplicated {len(leads)} raw leads to {len(deduped)} unique candidates and "
                f"assigned {len(assignments)} stories across {len(section_counts)} broadsheet sections."
            ),
            details={
                "raw_leads": len(leads),
                "unique_leads": len(deduped),
                "assigned_stories": len(assignments),
                "sections": section_counts,
            },
        )
        return assignments, log

    @staticmethod
    def _deduplicate(leads: list[Lead]) -> list[Lead]:
        seen_urls: set[str] = set()
        seen_titles: set[str] = set()
        unique: list[Lead] = []
        for lead in leads:
            norm_url = lead.url.rstrip("/").lower()
            norm_title = _normalize_key(lead.title)[:70]
            if norm_url in seen_urls or (norm_title and norm_title in seen_titles):
                continue
            seen_urls.add(norm_url)
            if norm_title:
                seen_titles.add(norm_title)
            unique.append(lead)
        return unique

    @staticmethod
    def _score_lead(lead: Lead, dossier: FieldDossier) -> float:
        score = 40.0
        if lead.source_type == "github":
            stars = int(lead.metrics.get("stars") or 0)
            score += min(45.0, (stars ** 0.35) * 1.4)
        elif lead.source_type == "llms_txt":
            links = int(lead.metrics.get("links_count") or 0)
            score += 24.0 + min(22.0, (links ** 0.4) * 1.4)
        elif lead.source_type == "hackernews":
            pts = int(lead.metrics.get("points") or 0)
            cmts = int(lead.metrics.get("comments") or 0)
            score += min(38.0, (pts ** 0.45) * 1.6 + (cmts ** 0.35))
        elif lead.source_type == "arxiv":
            score += 26.0 + min(10.0, len(lead.authors) * 1.2)
        elif lead.source_type == "rss":
            score += 28.0

        # Boost protocol-rich and agent-interoperability leads
        protocol_bonus = sum(
            4.0 for p in dossier.protocol_signals if p in {"MCP", "A2A", "llms.txt", "Multi-Agent Orchestration"}
        )
        score += min(16.0, protocol_bonus)

        if dossier.quarantine.threat_level == "quarantined":
            score -= 6.0  # Keep reportable if legitimate, but do not let adversarial copy boost rank
        return score
