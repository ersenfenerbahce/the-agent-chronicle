# The Agent Chronicle

> *"All the Agents Fit to Execute — Independent Dispatches from the Autonomous Web"*
>
> **Live Broadsheet:** [https://the-agent-chronicle.netlify.app](https://the-agent-chronicle.netlify.app)
>
> **© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.**

A **zero-dependency Python 3.12** autonomous multi-agent AI World Newspaper. Every daily edition is researched, quarantined against prompt injection, field-investigated, edited, written, fact-checked, packaged for distribution, and published as a classic broadsheet website alongside machine-readable **RSS 2.0**, **`llms.txt`**, **A2A `/.well-known/agent.json`**, and **`edition.json`** feeds — for \$0/month.

---

## Multi-Agent Newsroom Architecture

| Stage | Agent | Responsibility |
| --- | --- | --- |
| 1 | **GitHub Beat Scout** | Queries GitHub for high-momentum AI agent, MCP, A2A, and multi-agent repositories. |
| 1 | **Hacker News Beat Scout** | Captures practitioner debates & Show HN launches across Algolia + Firebase APIs. |
| 1 | **arXiv Research Scout** | Indexes fresh `cs.MA`, `cs.AI`, and `cs.CL` autonomous agent preprints. |
| 1 | **RSS Beat Scout** | Polls curated AI engineering & lab RSS 2.0 / Atom 1.0 feeds. |
| 1 | **Live `llms.txt` Probe Scout** | Directly probes live `llms.txt` endpoints across the autonomous web (HTTP status, latency, byte size, link count). |
| 2 | **Prompt-Injection Quarantine Guard** | Strips HTML/scripts, zero-width/bidi obfuscation, opaque base64 blobs, and neutralizes instruction-override / exfiltration attacks. |
| 2 | **Field Investigator & Agent Interviewer** | Verifies primary sources (READMEs, manifests, sibling `/.well-known/agent.json`), detects protocol capabilities, conducts evidence-grounded Q&A interviews, and builds the Agent Directory. |
| 3 | **Managing Editor** | Deduplicates leads, scores editorial impact, balances all 5 beats, and assigns front-page, feature, brief, and research slots. |
| 4 | **Beat Journalists Desk** | Drafts broadsheet articles via pluggable free-tier LLM providers (Gemini, Groq, OpenRouter, GitHub Models, OpenAI-compatible) or seamlessly falls back to the zero-key `heuristic/deterministic-editorial-v1` engine. |
| 5 | **Zero-Hallucination Fact-Checker** | Audits canonical URLs, numeric grounding, and prompt-injection cleanliness before publication. |
| 6 | **Distribution Desk** | Produces copy-ready X/Twitter threads, LinkedIn briefs, email newsletter digests, and community summaries. |
| 7 | **Broadsheet & Protocol Publisher** | Outputs `site/index.html`, `site/assets/newspaper.css`, `site/assets/newspaper.js`, `site/rss.xml`, `site/llms.txt`, `site/.well-known/agent.json`, `site/edition.json`, and `site/_headers`. |

---

## Quick Start (Zero Dependencies)

Requires **Python 3.12+**. No `pip install` or API keys are required.

```bash
# Build today's live edition into site/
python3 run_newsroom.py

# Build a specific calendar issue date (Issue #1 = 2026-12-16, Issue #2 = 2026-12-17, ...)
python3 run_newsroom.py --date 2026-12-17 --output-dir site

# Run deterministic offline smoke build (no external HTTP calls)
python3 run_newsroom.py --offline

# Run unit tests
python3 -m unittest discover -s tests -v
```

### Optional Pluggable Free-Tier LLM Support

Set any one of these environment variables to enable LLM-assisted drafting for lead & feature stories (if unset or rate-limited, the newsroom automatically uses `heuristic/deterministic-editorial-v1`):

- `GEMINI_API_KEY` (Google Gemini free tier)
- `GROQ_API_KEY` (Groq free tier)
- `OPENROUTER_API_KEY` (OpenRouter free models)
- `GITHUB_MODELS_TOKEN` (GitHub Models)
- `OPENAI_API_KEY` (+ optional `OPENAI_BASE_URL` and `CHRONICLE_LLM_MODEL`)

---

## Direct Broadsheet Sponsorships & Classifieds

Manage sponsorships and classifieds directly in [`sponsors.json`](sponsors.json) — zero ad trackers, zero third-party SDKs, and strict editorial separation:

- **3 Print-Styled Broadsheet Ad Slots**:
  - `masthead_ear` — Top-right Masthead Ear Sponsor (`SPONSORED`).
  - `front_page_box` — Framed Front-Page Sponsor Dispatch print box (`ADVERTISEMENT`).
  - `directory_classified` — Dedicated Classifieds column inside the Agent Directory (`CLASSIFIED AD`).
- **Automatic Date Expiration**: Each campaign specifies `start_date` and `end_date` (`YYYY-MM-DD`). During every daily Netlify build, `newsroom/sponsors.py` automatically activates live campaigns and expires finished ones. Unbooked slots gracefully display a house-ad invitation that opens the **Advertise** modal.
- **Self-Serve Booking**: Set your Stripe Payment Link / Lemon Squeezy URL in `sponsors.json` (`advertise.booking_url` or per-tier `checkout_url`) or via Netlify environment variables:
  - `CHRONICLE_STRIPE_CHECKOUT_URL`
  - `CHRONICLE_AD_CONTACT_EMAIL`
- **Editorial Firewall**: Paid placements never alter editorial scoring, Fact-Checker verdicts, or organic `rss.xml` / `llms.txt` / `.well-known/agent.json` feeds.

---

## Calendar Issue Numbering & Automated Daily Publishing

- **Epoch:** `2026-12-16` = **Issue #1** (`compute_issue_number` in `newsroom/__init__.py`, defaulting to Pacific Time `America/Los_Angeles`).
- **Netlify Build (`netlify.toml`):** Runs `python3 run_newsroom.py` and publishes `site/` to `https://the-agent-chronicle.netlify.app` (Site ID: `f6696d0a-a7c9-48da-883f-16a00bcbb591`).
- **GitHub Actions (`.github/workflows/netlify-daily-rebuild.yml`):** Scheduled daily at **5:00 PM PT (01:00 UTC)** (`0 1 * * *`) using Pacific Time dates so every evening edition advances cleanly (`Issue #1` on `2026-12-16`, `Issue #2` on `2026-12-17`, etc.). Add `NETLIFY_AUTH_TOKEN` (recommended — preserves `/.well-known/agent.json`) or `NETLIFY_BUILD_HOOK_URL` in repository Actions secrets to enable automated live publishing.

---

## Copyright

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
