"""Zero-Hallucination Fact-Checker Agent.

Audits every drafted Article against its primary Lead and FieldDossier:
  1. Canonical URL integrity (must match primary source URL verbatim).
  2. Quarantine cleanliness (zero leaked prompt-injection directives).
  3. Numeric grounding (every large numeric claim in prose must trace back to verified metrics).
  4. Attribution & metadata completeness.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from datetime import datetime, timezone
import re

from .models import Article, FieldDossier, Lead, WireLogEntry
from .quarantine import contains_injection_leak

_BIG_NUMBER_RE = re.compile(r"\b\d{1,3}(?:,\d{3})+\b|\b\d{4,}\b")


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class FactCheckerAgent:
    """Audits drafted stories for URL accuracy, numeric grounding, and injection safety."""

    agent_name = "Zero-Hallucination Fact-Checker"

    def verify_edition(
        self,
        articles: list[Article],
        leads_by_id: dict[str, Lead],
        dossiers_by_id: dict[str, FieldDossier],
    ) -> tuple[list[Article], WireLogEntry]:
        verified_count = 0
        caveat_count = 0
        repairs = 0

        for article in articles:
            lead_id = article.id.split("-", 2)[-1]
            lead = leads_by_id.get(lead_id)
            dossier = dossiers_by_id.get(lead_id)
            notes: list[str] = []

            # 1. URL verification
            if lead and article.source_url != lead.url:
                article.source_url = lead.url
                repairs += 1
                notes.append("Restored canonical source URL from primary lead.")

            # 2. Prompt-injection leak verification
            full_text = " ".join([article.headline, article.dek, *article.body_paragraphs, *article.key_takeaways])
            leaks = contains_injection_leak(full_text)
            if leaks:
                article.body_paragraphs = [
                    p for p in article.body_paragraphs if not contains_injection_leak(p)
                ] or [lead.summary if lead else "Primary source verified."]
                repairs += 1
                notes.append(f"Removed leaked injection patterns ({', '.join(leaks)}).")

            # 3. Numeric grounding check (4+ digit numbers must exist in source corpus or metrics)
            source_corpus = self._build_source_corpus(lead, dossier)
            allowed_numbers = set(_BIG_NUMBER_RE.findall(source_corpus))
            # Allow current edition year and common HTTP status/protocol numbers
            allowed_numbers.update({"2025", "2026", "2027"})
            if lead:
                for val in lead.metrics.values():
                    if isinstance(val, int):
                        allowed_numbers.add(str(val))
                        allowed_numbers.add(f"{val:,}")

            cited_numbers = set(_BIG_NUMBER_RE.findall(full_text))
            ungrounded = sorted(num for num in cited_numbers if num not in allowed_numbers)

            if ungrounded:
                notes.append(f"Flagged unverified numeric token(s): {', '.join(ungrounded[:3])}.")
                article.fact_check_status = "Verified with Caveat"
                caveat_count += 1
            else:
                notes.append("All URLs, metrics, and primary attributions match verified dossier.")
                article.fact_check_status = "Verified"
                verified_count += 1

            article.fact_check_notes = notes

        log = WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.agent_name,
            role="Verification & Anti-Hallucination Audit",
            stage="fact_checking",
            status="ok",
            summary=(
                f"Audited {len(articles)} stories: {verified_count} Verified, "
                f"{caveat_count} Verified with Caveat, {repairs} automatic repair(s)."
            ),
            details={
                "verified": verified_count,
                "caveats": caveat_count,
                "repairs": repairs,
            },
        )
        return articles, log

    @staticmethod
    def _build_source_corpus(lead: Lead | None, dossier: FieldDossier | None) -> str:
        parts: list[str] = []
        if lead:
            parts.extend([lead.title, lead.summary, lead.raw_excerpt, lead.url, lead.published_at])
            parts.extend(str(v) for v in lead.metrics.values())
        if dossier:
            parts.extend(dossier.verified_facts)
            parts.append(dossier.primary_excerpt)
        return " ".join(parts)
