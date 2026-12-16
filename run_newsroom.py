#!/usr/bin/env python3
"""CLI entrypoint for The Agent Chronicle multi-agent newsroom.

Usage:
    python3 run_newsroom.py
    python3 run_newsroom.py --output-dir site --date 2026-12-17
    python3 run_newsroom.py --offline

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

import argparse
import sys

from newsroom import COPYRIGHT_NOTICE, PUBLICATION_NAME
from newsroom.config import NewsroomConfig
from newsroom.pipeline import run_newsroom_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run_newsroom.py",
        description=f"{PUBLICATION_NAME} — Zero-Dependency Python 3.12 Multi-Agent AI Newspaper.",
        epilog=COPYRIGHT_NOTICE,
    )
    parser.add_argument(
        "--output-dir",
        default="site",
        help="Target output directory for the published broadsheet (default: site).",
    )
    parser.add_argument(
        "--date",
        dest="edition_date",
        default=None,
        help="Override edition date in YYYY-MM-DD format (Issue #1 starts on 2026-12-16).",
    )
    parser.add_argument(
        "--site-url",
        default=None,
        help="Canonical public URL of the published site.",
    )
    parser.add_argument(
        "--max-stories",
        type=int,
        default=15,
        help="Maximum number of fact-checked stories in the edition (default: 15).",
    )
    parser.add_argument(
        "--sponsors-file",
        default=None,
        help="Path to sponsors.json configuration file (default: sponsors.json).",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Run using deterministic offline seed leads (no external HTTP calls).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    if sys.version_info < (3, 12):
        print("Error: Python 3.12 or newer is required.", file=sys.stderr)
        return 1

    args = build_parser().parse_args(argv)
    config = NewsroomConfig.from_env(
        output_dir=args.output_dir,
        sponsors_file=args.sponsors_file,
        edition_date_str=args.edition_date,
        site_url=args.site_url,
        max_stories=args.max_stories,
        offline=args.offline,
    )

    edition, written_files = run_newsroom_pipeline(config)
    print(f"{edition.publication_name} — Issue #{edition.issue_number} ({edition.formatted_date})")
    print(f"Engine: {edition.engine_label}")
    print(
        f"Stats: {edition.stats['leads_scouted']} leads scouted | "
        f"{edition.stats['stories_published']} stories published "
        f"({edition.stats['stories_verified']} verified) | "
        f"{edition.stats['agents_cataloged']} agents cataloged"
    )
    print(f"Lead: {edition.lead_story.headline}")
    print(f"Published {len(written_files)} artifacts into {config.output_dir}/")
    print(COPYRIGHT_NOTICE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
