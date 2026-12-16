"""The Agent Chronicle — Zero-Dependency Multi-Agent AI World Newspaper.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from datetime import date

CREATOR_NAME = "Ersen James Anavatan"
PUBLICATION_NAME = "The Agent Chronicle"
PUBLICATION_MOTTO = (
    "All the Agents Fit to Execute — Independent Dispatches from the Autonomous Web"
)
COPYRIGHT_NOTICE = (
    "© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved."
)
SITE_URL = "https://the-agent-chronicle.netlify.app"
NETLIFY_SITE_ID = "f6696d0a-a7c9-48da-883f-16a00bcbb591"
REPO_URL = "https://github.com/ersenfenerbahce/the-agent-chronicle"
ISSUE_EPOCH = date(2026, 12, 16)
VERSION = "1.0.0"


def compute_issue_number(edition_date: date) -> int:
    """Return calendar-based issue number starting at Issue #1 on 2026-12-16."""
    delta_days = (edition_date - ISSUE_EPOCH).days
    return max(1, delta_days + 1)


def compute_volume_number(issue_number: int) -> int:
    """Return annual volume number starting at Volume 1."""
    return max(1, ((issue_number - 1) // 365) + 1)


__all__ = [
    "COPYRIGHT_NOTICE",
    "CREATOR_NAME",
    "ISSUE_EPOCH",
    "NETLIFY_SITE_ID",
    "PUBLICATION_MOTTO",
    "PUBLICATION_NAME",
    "REPO_URL",
    "SITE_URL",
    "VERSION",
    "compute_issue_number",
    "compute_volume_number",
]
