"""Distribution Desk Agent — generates multi-channel syndication & promo kits.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from datetime import datetime, timezone

from .config import NewsroomConfig
from .models import AgentCatalogEntry, Article, DistributionKit, WireLogEntry


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class DistributionDeskAgent:
    """Produces ready-to-share social threads, newsletter digests, and community briefs."""

    agent_name = "Distribution Desk"

    def __init__(self, config: NewsroomConfig) -> None:
        self.config = config

    def prepare_kit(
        self,
        *,
        issue_number: int,
        formatted_date: str,
        articles: list[Article],
        catalog: list[AgentCatalogEntry],
    ) -> tuple[DistributionKit, WireLogEntry]:
        lead = articles[0]
        top_three = articles[1:4]
        site = self.config.site_url

        x_lines = [
            f"1/ The Agent Chronicle — Issue #{issue_number} ({formatted_date}) is live.",
            f"Lead Dispatch: {lead.headline}",
            f"Read the full broadsheet: {site}",
            "",
            "2/ Today's verified highlights from our 5 Beat Scouts:",
        ]
        for item in top_three:
            x_lines.append(f"• [{item.section}] {item.headline}")
        x_lines.extend(
            [
                "",
                f"3/ Machine-readable for autonomous agents too:",
                f"• llms.txt: {site}/llms.txt",
                f"• A2A Agent Card: {site}/.well-known/agent.json",
                f"• RSS 2.0: {site}/rss.xml",
                "",
                f"4/ Built with zero dependencies in Python 3.12 with prompt-injection quarantine & fact-checking.",
                self.config.copyright_notice,
            ]
        )

        linkedin_lines = [
            f"The Agent Chronicle — Issue #{issue_number} ({formatted_date})",
            "",
            f"Top Story: {lead.headline}",
            lead.dek,
            "",
            "Also in today's autonomous multi-agent edition:",
        ]
        for item in articles[1:6]:
            linkedin_lines.append(f"- {item.headline} ({item.section} · {item.fact_check_status})")
        linkedin_lines.extend(
            [
                "",
                f"Cataloged {len(catalog)} active AI agents & llms.txt protocol manifests in today's Agent Directory.",
                f"Explore Issue #{issue_number}: {site}",
                "",
                self.config.copyright_notice,
            ]
        )

        newsletter_lines = [
            f"THE AGENT CHRONICLE — ISSUE #{issue_number}",
            f"{formatted_date} | {site}",
            "=" * 64,
            "",
            f"FRONT PAGE LEAD: {lead.headline}",
            lead.dek,
            f"Source: {lead.source_url}",
            "",
            "TOP VERIFIED DISPATCHES",
            "-" * 32,
        ]
        for item in articles[1:8]:
            newsletter_lines.append(f"* [{item.section}] {item.headline}")
            newsletter_lines.append(f"  {item.dek}")
            newsletter_lines.append(f"  Source: {item.source_url}")
            newsletter_lines.append("")
        newsletter_lines.extend(
            [
                "AGENT-TO-AGENT FEEDS",
                f"- llms.txt: {site}/llms.txt",
                f"- A2A Agent Card: {site}/.well-known/agent.json",
                f"- RSS 2.0: {site}/rss.xml",
                "",
                self.config.copyright_notice,
            ]
        )

        community_lines = [
            f"The Agent Chronicle — Issue #{issue_number} ({formatted_date})",
            "",
            f"A zero-dependency Python 3.12 multi-agent AI newspaper covering {len(articles)} fact-checked "
            f"stories scouted across GitHub, Hacker News, arXiv, RSS, and live llms.txt probes.",
            "",
            f"Lead story today: {lead.headline} ({lead.source_url})",
            f"Broadsheet: {site}",
            f"Source code: {self.config.repo_url}",
            "",
            self.config.copyright_notice,
        ]

        kit = DistributionKit(
            x_thread="\n".join(x_lines),
            linkedin_post="\n".join(linkedin_lines),
            newsletter_digest="\n".join(newsletter_lines),
            community_brief="\n".join(community_lines),
        )
        log = WireLogEntry(
            timestamp=_now_iso(),
            agent_name=self.agent_name,
            role="Syndication & Promo Copy",
            stage="distribution",
            status="ok",
            summary=(
                f"Prepared 4 ready-to-publish distribution kits (X thread, LinkedIn brief, "
                f"email digest, community summary) for Issue #{issue_number}."
            ),
            details={"channels": 4, "issue_number": issue_number},
        )
        return kit, log
