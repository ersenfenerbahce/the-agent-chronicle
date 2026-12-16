"""Data models for The Agent Chronicle multi-agent newsroom pipeline.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class QuarantineReport:
    """Result of scanning and sanitizing untrusted external content."""

    threat_level: str = "clean"  # clean | sanitized | quarantined
    flags: list[str] = field(default_factory=list)
    stripped_count: int = 0
    redacted_snippets: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class Lead:
    """Raw lead discovered by one of the 5 Beat Scouts."""

    id: str
    scout_name: str
    source_type: str  # github | hackernews | arxiv | rss | llms_txt
    source_label: str
    title: str
    url: str
    summary: str
    published_at: str = ""
    section_hint: str = "Agent Watch"
    authors: list[str] = field(default_factory=list)
    language: str = ""
    topics: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)
    raw_excerpt: str = ""
    discussion_url: str = ""
    quarantine: QuarantineReport = field(default_factory=QuarantineReport)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data


@dataclass(slots=True)
class InterviewExchange:
    """Single grounded Q&A item from the Field Investigator & Agent Interviewer."""

    question: str
    answer: str
    evidence_basis: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class FieldDossier:
    """Primary-source verification dossier produced by the Field Investigator."""

    lead_id: str
    canonical_url: str
    http_status: int | None
    verified_facts: list[str] = field(default_factory=list)
    protocol_signals: list[str] = field(default_factory=list)
    category: str = "Autonomous Agent"
    interview_qa: list[InterviewExchange] = field(default_factory=list)
    quarantine: QuarantineReport = field(default_factory=QuarantineReport)
    primary_excerpt: str = ""
    probe_latency_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class EditorialAssignment:
    """Story slot assigned by the Managing Editor."""

    lead: Lead
    dossier: FieldDossier
    section: str
    story_slot: str  # lead_feature | feature | brief | research_digest
    priority_score: float
    desk_name: str
    byline: str
    angle_note: str


@dataclass(slots=True)
class Article:
    """Fact-checked broadsheet article drafted by a Beat Journalist."""

    id: str
    slug: str
    headline: str
    dek: str
    section: str
    story_slot: str
    byline: str
    desk_name: str
    dateline: str
    body_paragraphs: list[str]
    key_takeaways: list[str]
    interview_qa: list[InterviewExchange]
    source_url: str
    source_label: str
    source_type: str
    published_at: str
    metrics: dict[str, Any] = field(default_factory=dict)
    tags: list[str] = field(default_factory=list)
    protocol_signals: list[str] = field(default_factory=list)
    fact_check_status: str = "Verified"
    fact_check_notes: list[str] = field(default_factory=list)
    quarantine_level: str = "clean"
    quarantine_flags: list[str] = field(default_factory=list)
    engine_used: str = "heuristic/deterministic-editorial-v1"
    discussion_url: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class AgentCatalogEntry:
    """Verified AI agent or protocol endpoint listed in the Agent Directory."""

    name: str
    url: str
    category: str
    protocols: list[str]
    summary: str
    source_type: str
    status: str
    metrics_label: str
    interview_quote: str
    quarantine_level: str = "clean"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class DistributionKit:
    """Syndication & social distribution kit produced by the Distribution Desk."""

    x_thread: str
    linkedin_post: str
    newsletter_digest: str
    community_brief: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class WireLogEntry:
    """Audit log entry emitted by an agent on the Newsroom Wire."""

    timestamp: str
    agent_name: str
    role: str
    stage: str
    status: str  # ok | degraded | quarantined
    summary: str
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class Edition:
    """Complete published daily edition of The Agent Chronicle."""

    issue_number: int
    volume_number: int
    edition_date: str  # YYYY-MM-DD
    formatted_date: str  # e.g. Wednesday, December 16, 2026
    generated_at: str  # ISO-8601 UTC
    engine_label: str
    publication_name: str
    publication_motto: str
    creator_name: str
    copyright_notice: str
    site_url: str
    repo_url: str
    netlify_site_id: str
    lead_story: Article
    features: list[Article]
    briefs: list[Article]
    research_stories: list[Article]
    all_stories: list[Article]
    agent_catalog: list[AgentCatalogEntry]
    distribution_kit: DistributionKit
    wire_log: list[WireLogEntry]
    sponsorships: Any = None
    stats: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "issue_number": self.issue_number,
            "volume_number": self.volume_number,
            "edition_date": self.edition_date,
            "formatted_date": self.formatted_date,
            "generated_at": self.generated_at,
            "engine_label": self.engine_label,
            "publication_name": self.publication_name,
            "publication_motto": self.publication_motto,
            "creator_name": self.creator_name,
            "copyright_notice": self.copyright_notice,
            "site_url": self.site_url,
            "repo_url": self.repo_url,
            "netlify_site_id": self.netlify_site_id,
            "stats": self.stats,
            "lead_story": self.lead_story.to_dict(),
            "features": [a.to_dict() for a in self.features],
            "briefs": [a.to_dict() for a in self.briefs],
            "research_stories": [a.to_dict() for a in self.research_stories],
            "all_stories": [a.to_dict() for a in self.all_stories],
            "agent_catalog": [c.to_dict() for c in self.agent_catalog],
            "distribution_kit": self.distribution_kit.to_dict(),
            "sponsorships": self.sponsorships.to_dict() if self.sponsorships else None,
            "wire_log": [w.to_dict() for w in self.wire_log],
        }
