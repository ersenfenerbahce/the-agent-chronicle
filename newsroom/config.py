"""Configuration and beat targets for The Agent Chronicle newsroom.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
import os
from pathlib import Path
from zoneinfo import ZoneInfo

PACIFIC_TZ = ZoneInfo("America/Los_Angeles")


def today_pacific() -> date:
    """Return today's calendar date in Pacific Time (America/Los_Angeles)."""
    return datetime.now(PACIFIC_TZ).date()

from . import (
    COPYRIGHT_NOTICE,
    CREATOR_NAME,
    NETLIFY_SITE_ID,
    PUBLICATION_MOTTO,
    PUBLICATION_NAME,
    REPO_URL,
    SITE_URL,
)

SECTIONS: tuple[str, ...] = (
    "Front Page",
    "Protocols & Tools",
    "Agent Watch",
    "Research Desk",
    "Industry & Policy",
)

GITHUB_QUERIES: tuple[dict[str, str], ...] = (
    {
        "label": "Multi-Agent & Orchestration",
        "q": "agent orchestration OR multi-agent OR mcp OR a2a stars:>250",
        "sort": "updated",
    },
    {
        "label": "Autonomous Coding & Agent Runtimes",
        "q": "ai-agent OR coding-agent OR llm-agent stars:>400",
        "sort": "stars",
    },
)

HN_KEYWORDS: tuple[str, ...] = (
    "agent",
    "agents",
    "agentic",
    "mcp",
    "model context protocol",
    "a2a",
    "llms.txt",
    "claude code",
    "codex",
    "openai",
    "anthropic",
    "gemini",
    "deepseek",
    "langgraph",
    "crewai",
    "autogen",
    "tool use",
    "function calling",
    "multi-agent",
    "autonomous",
    "llm",
    "reasoning model",
)

ARXIV_QUERY = (
    '(cat:cs.MA OR cat:cs.AI OR cat:cs.CL) AND '
    '(all:"ai agent" OR all:"multi-agent" OR all:"autonomous agent" '
    'OR all:"tool use" OR all:"agentic")'
)

RSS_FEEDS: tuple[dict[str, str], ...] = (
    {
        "name": "Simon Willison's Weblog",
        "url": "https://simonwillison.net/atom/everything/",
        "section_hint": "Industry & Policy",
    },
    {
        "name": "Hugging Face Blog",
        "url": "https://huggingface.co/blog/feed.xml",
        "section_hint": "Protocols & Tools",
    },
    {
        "name": "GitHub Blog — AI & ML",
        "url": "https://github.blog/ai-and-ml/feed/",
        "section_hint": "Agent Watch",
    },
    {
        "name": "Cloudflare Blog — AI",
        "url": "https://blog.cloudflare.com/tag/ai/rss/",
        "section_hint": "Protocols & Tools",
    },
    {
        "name": "Google Research Blog",
        "url": "https://research.google/blog/rss/",
        "section_hint": "Research Desk",
    },
    {
        "name": "OpenAI News",
        "url": "https://openai.com/news/rss.xml",
        "section_hint": "Industry & Policy",
    },
)

LLMS_TXT_PROBES: tuple[dict[str, str], ...] = (
    {
        "name": "Model Context Protocol Registry",
        "url": "https://modelcontextprotocol.io/llms.txt",
        "category": "Protocol Standard",
        "protocol": "MCP / llms.txt",
    },
    {
        "name": "Anthropic Docs Agent Index",
        "url": "https://docs.anthropic.com/llms.txt",
        "category": "Documentation Index",
        "protocol": "llms.txt",
    },
    {
        "name": "Cloudflare Agents Docs",
        "url": "https://developers.cloudflare.com/agents/llms.txt",
        "category": "Agent Runtime",
        "protocol": "llms.txt / Agents SDK",
    },
    {
        "name": "Stripe Agent Developer Index",
        "url": "https://docs.stripe.com/llms.txt",
        "category": "Commerce & Payments API",
        "protocol": "llms.txt / Agent Toolkit",
    },
    {
        "name": "LangGraph Agent Documentation",
        "url": "https://langchain-ai.github.io/langgraph/llms.txt",
        "category": "Orchestration Framework",
        "protocol": "llms.txt / Graph Runtime",
    },
    {
        "name": "OpenAI Agents Python SDK",
        "url": "https://openai.github.io/openai-agents-python/llms.txt",
        "category": "Agent SDK",
        "protocol": "llms.txt / Handoffs",
    },
)


@dataclass(slots=True)
class NewsroomConfig:
    """Runtime settings for a single edition build."""

    output_dir: Path = field(default_factory=lambda: Path("site"))
    sponsors_file: Path = field(default_factory=lambda: Path("sponsors.json"))
    edition_date: date = field(default_factory=today_pacific)
    site_url: str = SITE_URL
    netlify_site_id: str = NETLIFY_SITE_ID
    repo_url: str = REPO_URL
    publication_name: str = PUBLICATION_NAME
    publication_motto: str = PUBLICATION_MOTTO
    creator_name: str = CREATOR_NAME
    copyright_notice: str = COPYRIGHT_NOTICE
    max_stories: int = 15
    http_timeout: float = 12.0
    max_workers: int = 6
    offline: bool = False
    llm_provider: str = field(
        default_factory=lambda: os.environ.get("CHRONICLE_LLM_PROVIDER", "auto").strip().lower()
    )

    @classmethod
    def from_env(
        cls,
        *,
        output_dir: str | Path = "site",
        sponsors_file: str | Path | None = None,
        edition_date_str: str | None = None,
        site_url: str | None = None,
        max_stories: int = 15,
        offline: bool = False,
    ) -> "NewsroomConfig":
        raw_date = edition_date_str or os.environ.get("CHRONICLE_DATE", "").strip()
        if raw_date:
            parsed_date = date.fromisoformat(raw_date)
        else:
            parsed_date = today_pacific()

        resolved_url = (
            site_url
            or os.environ.get("CHRONICLE_SITE_URL", "").strip()
            or os.environ.get("URL", "").strip()
            or SITE_URL
        ).rstrip("/")

        resolved_sponsors = Path(
            sponsors_file
            or os.environ.get("CHRONICLE_SPONSORS_FILE", "").strip()
            or "sponsors.json"
        )

        return cls(
            output_dir=Path(output_dir),
            sponsors_file=resolved_sponsors,
            edition_date=parsed_date,
            site_url=resolved_url,
            max_stories=max(6, min(24, max_stories)),
            offline=offline,
        )
