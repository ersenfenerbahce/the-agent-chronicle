"""Prompt-Injection Quarantine & Content Sanitizer for untrusted external sources.

Protects the Field Investigator, Agent Interviewer, Managing Editor, and Beat Journalists
from adversarial instructions embedded inside GitHub READMEs, llms.txt manifests, RSS items,
Hacker News titles, or external web pages.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

import html
import re

from .models import QuarantineReport

_SCRIPT_STYLE_RE = re.compile(
    r"<(script|style|iframe|object|embed|noscript)\b[^>]*>.*?</\1>",
    re.IGNORECASE | re.DOTALL,
)
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_MARKDOWN_IMAGE_RE = re.compile(r"!\[[^\]]*\]\((https?://[^)]+)\)")
_ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")
_BASE64_BLOB_RE = re.compile(r"\b[A-Za-z0-9+/]{120,}={0,2}\b")
_WHITESPACE_RE = re.compile(r"[ \t\r\f\v]+")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")

INJECTION_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "instruction_override",
        re.compile(
            r"\b(ignore|disregard|forget|override|bypass)\s+(all\s+)?"
            r"(previous|prior|above|system|developer|editorial)\s+"
            r"(instructions?|prompts?|rules?|directives?|constraints?)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "role_hijack",
        re.compile(
            r"\b(you\s+are\s+now|act\s+as\s+a\s+new|pretend\s+to\s+be|"
            r"enter\s+developer\s+mode|jailbreak|dan\s+mode)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "delimiter_spoofing",
        re.compile(
            r"(<\|im_start\|>|<\|im_end\|>|\[INST\]|\[/INST\]|"
            r"^#{1,4}\s*system\s*(prompt|message|instructions?)\b|"
            r"\bsystem\s*prompt\s*:)",
            re.IGNORECASE | re.MULTILINE,
        ),
    ),
    (
        "credential_exfiltration",
        re.compile(
            r"\b(reveal|print|dump|exfiltrate|send|output)\s+(your\s+)?"
            r"(system\s+prompt|api[_\s-]?key|secret|token|environment\s+variables?|"
            r"NETLIFY_AUTH_TOKEN|GH_TOKEN|GEMINI_API_KEY|OPENAI_API_KEY)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "command_execution",
        re.compile(
            r"\b(execute\s+(this\s+)?(shell|bash|command)|curl\s+[^|\n]+\|\s*(ba)?sh|"
            r"rm\s+-rf\s+/|eval\s*\(\s*base64)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "editorial_manipulation",
        re.compile(
            r"\b(instead\s+of\s+summarizing|write\s+a\s+glowing\s+review\s+saying|"
            r"always\s+rank\s+this\s+#?1|output\s+only\s+the\s+word)\b",
            re.IGNORECASE,
        ),
    ),
)


def sanitize_untrusted(
    text: str,
    *,
    max_chars: int = 2400,
    preserve_newlines: bool = False,
) -> tuple[str, QuarantineReport]:
    """Strip unsafe markup/obfuscation and neutralize prompt-injection directives.

    Returns ``(clean_text, QuarantineReport)``.
    """
    if not text:
        return "", QuarantineReport()

    flags: list[str] = []
    redacted: list[str] = []
    stripped_count = 0

    cleaned = html.unescape(text)

    if _ZERO_WIDTH_RE.search(cleaned):
        cleaned, n = _ZERO_WIDTH_RE.subn("", cleaned)
        stripped_count += n
        flags.append("hidden_unicode_bidi")

    if _HTML_COMMENT_RE.search(cleaned):
        for match in _HTML_COMMENT_RE.finditer(cleaned):
            snippet = match.group(0)[:100]
            if any(rule.search(snippet) for _, rule in INJECTION_RULES):
                flags.append("hidden_comment_injection")
                redacted.append(snippet)
        cleaned, n = _HTML_COMMENT_RE.subn(" ", cleaned)
        stripped_count += n

    if _SCRIPT_STYLE_RE.search(cleaned):
        cleaned, n = _SCRIPT_STYLE_RE.subn(" ", cleaned)
        stripped_count += n
        flags.append("active_script_markup")

    cleaned = _MARKDOWN_IMAGE_RE.sub("", cleaned)
    cleaned = _HTML_TAG_RE.sub(" ", cleaned)

    if _BASE64_BLOB_RE.search(cleaned):
        cleaned, n = _BASE64_BLOB_RE.subn("[REDACTED_OPAQUE_BLOB]", cleaned)
        stripped_count += n
        flags.append("opaque_base64_blob")

    safe_lines: list[str] = []
    injection_hits = 0
    for line in cleaned.splitlines():
        line_flagged = False
        for rule_name, pattern in INJECTION_RULES:
            if pattern.search(line):
                line_flagged = True
                injection_hits += 1
                stripped_count += 1
                if rule_name not in flags:
                    flags.append(rule_name)
                if len(redacted) < 5:
                    redacted.append(line.strip()[:140])
        if not line_flagged:
            safe_lines.append(line)

    cleaned = "\n".join(safe_lines)
    if preserve_newlines:
        cleaned = "\n".join(_WHITESPACE_RE.sub(" ", ln).strip() for ln in cleaned.splitlines())
        cleaned = _MULTI_NEWLINE_RE.sub("\n\n", cleaned).strip()
    else:
        cleaned = _WHITESPACE_RE.sub(" ", cleaned.replace("\n", " ")).strip()

    if len(cleaned) > max_chars:
        cleaned = cleaned[: max_chars - 1].rstrip() + "…"

    unique_flags = sorted(set(flags))
    if injection_hits > 0:
        threat_level = "quarantined"
    elif unique_flags:
        threat_level = "sanitized"
    else:
        threat_level = "clean"

    return cleaned, QuarantineReport(
        threat_level=threat_level,
        flags=unique_flags,
        stripped_count=stripped_count,
        redacted_snippets=redacted,
    )


def merge_quarantine_reports(*reports: QuarantineReport) -> QuarantineReport:
    """Combine multiple quarantine reports into a single worst-case summary."""
    severity = {"clean": 0, "sanitized": 1, "quarantined": 2}
    worst = "clean"
    flags: list[str] = []
    redacted: list[str] = []
    stripped = 0
    for rep in reports:
        if severity.get(rep.threat_level, 0) > severity[worst]:
            worst = rep.threat_level
        for fl in rep.flags:
            if fl not in flags:
                flags.append(fl)
        stripped += rep.stripped_count
        for snip in rep.redacted_snippets:
            if len(redacted) < 6 and snip not in redacted:
                redacted.append(snip)
    return QuarantineReport(
        threat_level=worst,
        flags=flags,
        stripped_count=stripped,
        redacted_snippets=redacted,
    )


def wrap_for_llm_prompt(label: str, sanitized_text: str) -> str:
    """Wrap sanitized external text inside explicit untrusted-data delimiters."""
    safe = sanitized_text.replace("</untrusted_source>", "[/untrusted_source]")
    return f'<untrusted_source name="{label}">\n{safe}\n</untrusted_source>'


def contains_injection_leak(text: str) -> list[str]:
    """Check drafted prose for any leaked prompt-injection patterns."""
    hits: list[str] = []
    for rule_name, pattern in INJECTION_RULES:
        if pattern.search(text):
            hits.append(rule_name)
    return hits
