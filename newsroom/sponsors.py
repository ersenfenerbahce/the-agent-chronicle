"""Direct Broadsheet Sponsorships & Classifieds loader with automatic date expiration.

Loads active campaigns and self-serve media kit tiers from ``sponsors.json`` (or a custom
path / environment override), filters campaigns strictly by ``edition_date`` so expired
placements automatically drop off during each daily Netlify rebuild, and sanitizes all
sponsor copy and URLs.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
from typing import Any
import urllib.parse

from .models import WireLogEntry
from .quarantine import sanitize_untrusted

VALID_SLOTS = frozenset({"masthead_ear", "front_page_box", "directory_classified"})


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_http_url(url: str) -> str:
    raw = (url or "").strip()
    if not raw:
        return ""
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return raw
    return ""


def _safe_logo_url(url: str) -> str:
    raw = (url or "").strip()
    if not raw:
        return ""
    if raw.startswith("assets/") and ".." not in raw and not raw.startswith("assets//"):
        return raw
    return _safe_http_url(raw)


@dataclass(slots=True)
class SponsorTier:
    """Self-serve advertising pricing tier shown in the Advertise modal."""

    id: str
    name: str
    price: str
    cadence: str
    slot: str
    specs: str
    checkout_url: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SponsorCampaign:
    """Single active broadsheet sponsorship or classified placement."""

    id: str
    slot: str  # masthead_ear | front_page_box | directory_classified
    sponsor_name: str
    headline: str
    copy: str
    cta_label: str
    cta_url: str
    badge: str
    start_date: str
    end_date: str
    logo_url: str = ""
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SponsorshipInventory:
    """Resolved active sponsors and self-serve booking metadata for a single edition."""

    headline: str
    subheadline: str
    contact_email: str
    booking_url: str
    booking_provider_label: str
    audience_summary: str
    editorial_firewall: str
    tiers: list[SponsorTier] = field(default_factory=list)
    masthead_ear: SponsorCampaign | None = None
    front_page_box: SponsorCampaign | None = None
    directory_classifieds: list[SponsorCampaign] = field(default_factory=list)
    active_count: int = 0
    expired_count: int = 0
    scheduled_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "headline": self.headline,
            "subheadline": self.subheadline,
            "contact_email": self.contact_email,
            "booking_url": self.booking_url,
            "booking_provider_label": self.booking_provider_label,
            "audience_summary": self.audience_summary,
            "editorial_firewall": self.editorial_firewall,
            "tiers": [t.to_dict() for t in self.tiers],
            "masthead_ear": self.masthead_ear.to_dict() if self.masthead_ear else None,
            "front_page_box": self.front_page_box.to_dict() if self.front_page_box else None,
            "directory_classifieds": [c.to_dict() for c in self.directory_classifieds],
            "active_count": self.active_count,
            "expired_count": self.expired_count,
            "scheduled_count": self.scheduled_count,
        }


def _default_inventory() -> SponsorshipInventory:
    return SponsorshipInventory(
        headline="Reach AI Agent Builders & Autonomous Web Engineers",
        subheadline=(
            "Print-style broadsheet sponsorships read daily by developers building MCP servers, "
            "A2A protocols, coding agents, and autonomous runtimes."
        ),
        contact_email=os.environ.get("CHRONICLE_AD_CONTACT_EMAIL", "ersenanavatan@gmail.com").strip(),
        booking_url=_safe_http_url(os.environ.get("CHRONICLE_STRIPE_CHECKOUT_URL", "")),
        booking_provider_label="Stripe Self-Serve Checkout",
        audience_summary="AI engineers, multi-agent systems architects, and open-source protocol builders.",
        editorial_firewall=(
            "All paid placements are strictly labeled ADVERTISEMENT, SPONSORED, or CLASSIFIED AD "
            "and remain completely separate from editorial reporting, Fact-Checker audits, RSS, llms.txt, and A2A feeds."
        ),
        tiers=[
            SponsorTier(
                id="masthead_ear",
                name="Masthead Ear Sponsor",
                price="$250 / week",
                cadence="7 daily editions",
                slot="masthead_ear",
                specs="Top-right broadsheet masthead ear · Sponsor name + 90-char pitch + direct link",
            ),
            SponsorTier(
                id="front_page_box",
                name="Front-Page Sponsor Dispatch",
                price="$450 / week",
                cadence="7 daily editions",
                slot="front_page_box",
                specs="Framed print-style display box above the fold · Headline, 200-char copy & CTA",
            ),
            SponsorTier(
                id="directory_classified",
                name="Agent Directory Classified",
                price="$125 / week",
                cadence="7 daily editions",
                slot="directory_classified",
                specs="Dedicated Classifieds column inside the Agent Directory · Product pitch + link",
            ),
        ],
    )


def load_sponsorships(
    sponsors_file: Path,
    edition_date: date,
) -> tuple[SponsorshipInventory, WireLogEntry]:
    """Load and date-filter sponsorships from ``sponsors.json`` for ``edition_date``."""
    inventory = _default_inventory()

    if not sponsors_file.exists():
        log = WireLogEntry(
            timestamp=_now_iso(),
            agent_name="Sponsorship & Classifieds Desk",
            role="Direct Ad Operations",
            stage="sponsorships",
            status="ok",
            summary=(
                f"No {sponsors_file.name} file found; activated self-serve house ad slots "
                "and default media kit pricing."
            ),
            details={"active": 0, "expired": 0, "scheduled": 0},
        )
        return inventory, log

    try:
        raw = json.loads(sponsors_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        log = WireLogEntry(
            timestamp=_now_iso(),
            agent_name="Sponsorship & Classifieds Desk",
            role="Direct Ad Operations",
            stage="sponsorships",
            status="degraded",
            summary=f"Could not parse {sponsors_file.name} ({type(exc).__name__}); using house ad defaults.",
            details={"error": str(exc)},
        )
        return inventory, log

    adv = raw.get("advertise") if isinstance(raw, dict) else None
    if isinstance(adv, dict):
        env_email = os.environ.get("CHRONICLE_AD_CONTACT_EMAIL", "").strip()
        env_checkout = _safe_http_url(os.environ.get("CHRONICLE_STRIPE_CHECKOUT_URL", ""))
        inventory.headline = sanitize_untrusted(str(adv.get("headline") or inventory.headline), max_chars=140)[0]
        inventory.subheadline = sanitize_untrusted(
            str(adv.get("subheadline") or inventory.subheadline), max_chars=280
        )[0]
        inventory.contact_email = env_email or str(adv.get("contact_email") or inventory.contact_email).strip()
        inventory.booking_url = env_checkout or _safe_http_url(str(adv.get("booking_url") or ""))
        inventory.booking_provider_label = sanitize_untrusted(
            str(adv.get("booking_provider_label") or inventory.booking_provider_label), max_chars=60
        )[0]
        inventory.audience_summary = sanitize_untrusted(
            str(adv.get("audience_summary") or inventory.audience_summary), max_chars=220
        )[0]
        inventory.editorial_firewall = sanitize_untrusted(
            str(adv.get("editorial_firewall") or inventory.editorial_firewall), max_chars=360
        )[0]

        raw_tiers = adv.get("tiers")
        if isinstance(raw_tiers, list) and raw_tiers:
            parsed_tiers: list[SponsorTier] = []
            for item in raw_tiers:
                if not isinstance(item, dict) or not item.get("name"):
                    continue
                parsed_tiers.append(
                    SponsorTier(
                        id=str(item.get("id") or "tier"),
                        name=sanitize_untrusted(str(item.get("name")), max_chars=80)[0],
                        price=sanitize_untrusted(str(item.get("price") or "Contact"), max_chars=40)[0],
                        cadence=sanitize_untrusted(str(item.get("cadence") or ""), max_chars=60)[0],
                        slot=str(item.get("slot") or "all"),
                        specs=sanitize_untrusted(str(item.get("specs") or ""), max_chars=180)[0],
                        checkout_url=_safe_http_url(str(item.get("checkout_url") or ""))
                        or inventory.booking_url,
                    )
                )
            if parsed_tiers:
                inventory.tiers = parsed_tiers

    raw_campaigns = raw.get("campaigns") if isinstance(raw, dict) else []
    if isinstance(raw_campaigns, list):
        for entry in raw_campaigns:
            if not isinstance(entry, dict) or not entry.get("enabled", False):
                continue
            slot = str(entry.get("slot") or "").strip().lower()
            if slot not in VALID_SLOTS:
                continue

            try:
                start = date.fromisoformat(str(entry.get("start_date") or ""))
                end = date.fromisoformat(str(entry.get("end_date") or ""))
            except ValueError:
                continue

            if edition_date > end:
                inventory.expired_count += 1
                continue
            if edition_date < start:
                inventory.scheduled_count += 1
                continue

            cta_url = _safe_http_url(str(entry.get("cta_url") or ""))
            if not cta_url:
                continue

            default_badge = (
                "SPONSORED"
                if slot == "masthead_ear"
                else "CLASSIFIED AD"
                if slot == "directory_classified"
                else "ADVERTISEMENT"
            )
            campaign = SponsorCampaign(
                id=str(entry.get("id") or f"ad-{slot}"),
                slot=slot,
                sponsor_name=sanitize_untrusted(str(entry.get("sponsor_name") or "Sponsor"), max_chars=70)[0],
                headline=sanitize_untrusted(str(entry.get("headline") or ""), max_chars=120)[0],
                copy=sanitize_untrusted(str(entry.get("copy") or ""), max_chars=260)[0],
                cta_label=sanitize_untrusted(str(entry.get("cta_label") or "Visit Sponsor"), max_chars=40)[0],
                cta_url=cta_url,
                badge=sanitize_untrusted(str(entry.get("badge") or default_badge), max_chars=24)[0].upper(),
                start_date=start.isoformat(),
                end_date=end.isoformat(),
                logo_url=_safe_logo_url(str(entry.get("logo_url") or "")),
                tags=[
                    sanitize_untrusted(str(t), max_chars=24)[0]
                    for t in (entry.get("tags") or [])[:4]
                    if str(t).strip()
                ],
            )
            if not campaign.headline:
                continue

            if slot == "masthead_ear" and inventory.masthead_ear is None:
                inventory.masthead_ear = campaign
                inventory.active_count += 1
            elif slot == "front_page_box" and inventory.front_page_box is None:
                inventory.front_page_box = campaign
                inventory.active_count += 1
            elif slot == "directory_classified":
                inventory.directory_classifieds.append(campaign)
                inventory.active_count += 1

    log = WireLogEntry(
        timestamp=_now_iso(),
        agent_name="Sponsorship & Classifieds Desk",
        role="Direct Ad Operations",
        stage="sponsorships",
        status="ok",
        summary=(
            f"Evaluated {sponsors_file.name} for {edition_date.isoformat()}: "
            f"{inventory.active_count} active placement(s), "
            f"{inventory.expired_count} auto-expired, {inventory.scheduled_count} upcoming. "
            "Editorial firewall enforced (ads excluded from RSS/llms.txt/A2A news feeds)."
        ),
        details={
            "active": inventory.active_count,
            "expired": inventory.expired_count,
            "scheduled": inventory.scheduled_count,
            "has_masthead_ear": inventory.masthead_ear is not None,
            "has_front_page_box": inventory.front_page_box is not None,
            "directory_classifieds": len(inventory.directory_classifieds),
        },
    )
    return inventory, log
