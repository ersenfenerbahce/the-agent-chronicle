"""Zero-dependency HTTP utility built on Python 3.12 stdlib urllib.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from dataclasses import dataclass
import gzip
import json
import os
import time
from typing import Any
import urllib.error
import urllib.request
import zlib

from . import CREATOR_NAME, SITE_URL, VERSION

USER_AGENT = f"TheAgentChronicle/{VERSION} (+{SITE_URL}; Creator: {CREATOR_NAME})"
DEFAULT_MAX_BYTES = 2_000_000  # 2 MB cap prevents memory abuse on untrusted endpoints


@dataclass(slots=True)
class HttpResponse:
    """Lightweight HTTP response container."""

    url: str
    status: int
    body: str
    headers: dict[str, str]
    latency_ms: int
    byte_length: int


def fetch_text(
    url: str,
    *,
    timeout: float = 12.0,
    headers: dict[str, str] | None = None,
    max_bytes: int = DEFAULT_MAX_BYTES,
    retries: int = 1,
) -> HttpResponse:
    """Fetch text over HTTP/HTTPS with gzip support, timeout, and bounded size."""
    req_headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json, application/xml, text/plain, text/html;q=0.9, */*;q=0.5",
        "Accept-Encoding": "gzip, deflate",
    }
    if headers:
        req_headers.update(headers)

    if "api.github.com" in url and "Authorization" not in req_headers:
        gh_token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if gh_token:
            req_headers["Authorization"] = f"Bearer {gh_token}"
        req_headers.setdefault("Accept", "application/vnd.github+json")
        req_headers.setdefault("X-GitHub-Api-Version", "2022-11-28")

    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        started = time.monotonic()
        try:
            request = urllib.request.Request(url, headers=req_headers, method="GET")
            with urllib.request.urlopen(request, timeout=timeout) as resp:
                raw = resp.read(max_bytes)
                elapsed_ms = int((time.monotonic() - started) * 1000)
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                encoding = resp_headers.get("content-encoding", "").lower()
                if encoding == "gzip":
                    raw = gzip.decompress(raw)
                elif encoding == "deflate":
                    raw = zlib.decompress(raw)
                charset = resp.headers.get_content_charset() or "utf-8"
                text = raw.decode(charset, errors="replace")
                return HttpResponse(
                    url=resp.geturl(),
                    status=int(getattr(resp, "status", 200)),
                    body=text,
                    headers=resp_headers,
                    latency_ms=elapsed_ms,
                    byte_length=len(raw),
                )
        except (urllib.error.URLError, TimeoutError, OSError, zlib.error) as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(0.35 * (attempt + 1))

    assert last_exc is not None
    raise last_exc


def fetch_json(
    url: str,
    *,
    timeout: float = 12.0,
    headers: dict[str, str] | None = None,
    retries: int = 1,
) -> tuple[Any, HttpResponse]:
    """Fetch and parse a JSON payload."""
    merged = {"Accept": "application/json"}
    if headers:
        merged.update(headers)
    resp = fetch_text(url, timeout=timeout, headers=merged, retries=retries)
    return json.loads(resp.body), resp


def post_json(
    url: str,
    payload: dict[str, Any],
    *,
    timeout: float = 25.0,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """POST JSON payload and return decoded JSON response."""
    encoded = json.dumps(payload).encode("utf-8")
    req_headers = {
        "User-Agent": USER_AGENT,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if headers:
        req_headers.update(headers)
    request = urllib.request.Request(url, data=encoded, headers=req_headers, method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as resp:
        raw = resp.read(DEFAULT_MAX_BYTES)
        return json.loads(raw.decode("utf-8", errors="replace"))
