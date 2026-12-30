"""Static broadsheet CSS and vanilla JavaScript templates for The Agent Chronicle.

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

NEWSPAPER_CSS = """/* The Agent Chronicle — Editorial Broadsheet Stylesheet
 * © 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
 */

:root {
  --bg-desk: #e9e2d3;
  --paper: #faf6ee;
  --paper-tint: #f3ede0;
  --paper-deep: #ebe3d3;
  --ink: #171513;
  --ink-soft: #3f3a34;
  --ink-muted: #6c645a;
  --rule: #cfc5b3;
  --rule-strong: #1e1b18;
  --crimson: #8b1e1e;
  --crimson-soft: #f5e6e4;
  --emerald: #1c533c;
  --emerald-soft: #e3efe9;
  --navy: #1f3b5c;
  --navy-soft: #e5ecf4;
  --amber: #8a5308;
  --amber-soft: #f7ecda;
  --font-display: 'Playfair Display', Georgia, 'Times New Roman', serif;
  --font-serif: 'Newsreader', Georgia, 'Times New Roman', serif;
  --font-editorial: 'Instrument Serif', Georgia, serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
}

*,
*::before,
*::after {
  box-sizing: border-box;
}

html {
  font-size: 16px;
  scroll-behavior: smooth;
}

body {
  margin: 0;
  padding: 20px 14px 48px;
  background: radial-gradient(circle at top, #f1eadc 0%, var(--bg-desk) 65%, #dfd7c5 100%);
  color: var(--ink);
  font-family: var(--font-serif);
  line-height: 1.58;
  -webkit-font-smoothing: antialiased;
}

a {
  color: inherit;
  text-decoration-thickness: 1px;
  text-underline-offset: 2px;
}

a:hover {
  color: var(--crimson);
}

.paper-sheet {
  max-width: 1260px;
  margin: 0 auto;
  background: var(--paper);
  border: 1px solid var(--rule);
  box-shadow:
    0 18px 46px rgba(23, 21, 19, 0.11),
    0 2px 6px rgba(23, 21, 19, 0.06),
    inset 0 0 0 1px rgba(255, 255, 255, 0.55);
  padding: 18px 34px 36px;
}

/* Top Utility Strip */
.edition-strip {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px 16px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--rule);
  font-family: var(--font-mono);
  font-size: 0.72rem;
  letter-spacing: 0.04em;
  color: var(--ink-muted);
  text-transform: uppercase;
}

.strip-left,
.strip-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.sep {
  color: var(--rule);
}

.mono-meta {
  color: var(--navy);
  font-weight: 500;
}

.utility-link {
  background: transparent;
  border: 0;
  padding: 2px 4px;
  font: inherit;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--ink);
  cursor: pointer;
  text-decoration: none;
  border-bottom: 1px solid transparent;
  transition: color 0.15s ease, border-color 0.15s ease;
}

.utility-link:hover,
.utility-link:focus-visible {
  color: var(--crimson);
  border-bottom-color: var(--crimson);
  outline: none;
}

/* Broadsheet Masthead */
.masthead {
  padding: 20px 0 16px;
  border-bottom: 4px double var(--rule-strong);
}

.masthead-ears {
  display: grid;
  grid-template-columns: 220px 1fr 220px;
  align-items: center;
  gap: 20px;
}

.ear-box {
  border: 1px solid var(--rule);
  background: var(--paper-tint);
  padding: 10px 12px;
  font-size: 0.78rem;
  line-height: 1.4;
  color: var(--ink-soft);
}

.ear-box p {
  margin: 4px 0 0;
}

.ear-right {
  text-align: right;
}

.ear-label {
  display: block;
  font-family: var(--font-mono);
  font-size: 0.66rem;
  font-weight: 500;
  letter-spacing: 0.08em;
  color: var(--crimson);
}

.masthead-center {
  text-align: center;
}

.masthead-kicker {
  margin: 0 0 4px;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  letter-spacing: 0.13em;
  color: var(--crimson);
  text-transform: uppercase;
}

.masthead-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(2.35rem, 5.2vw, 4.1rem);
  font-weight: 800;
  line-height: 1.02;
  letter-spacing: -0.02em;
  color: var(--ink);
}

.masthead-motto {
  margin: 8px 0 4px;
  font-family: var(--font-serif);
  font-style: italic;
  font-size: 1rem;
  color: var(--ink-soft);
}

.masthead-credit {
  margin: 4px 0 0;
  font-family: var(--font-mono);
  font-size: 0.68rem;
  letter-spacing: 0.04em;
  color: var(--ink-muted);
}

/* Navigation & Search Bar */
.editorial-nav {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px 18px;
  padding: 12px 0;
  border-bottom: 1px solid var(--rule-strong);
  margin-bottom: 24px;
}

.nav-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.nav-tab {
  background: transparent;
  border: 1px solid transparent;
  padding: 6px 13px;
  font-family: var(--font-mono);
  font-size: 0.76rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--ink-soft);
  cursor: pointer;
  transition: all 0.15s ease;
}

.nav-tab:hover {
  color: var(--ink);
  border-color: var(--rule);
  background: var(--paper-tint);
}

.nav-tab.is-active {
  background: var(--ink);
  color: var(--paper);
  border-color: var(--ink);
}

.nav-search {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-search input {
  width: 240px;
  max-width: 100%;
  padding: 6px 10px;
  border: 1px solid var(--rule);
  background: #fffdf8;
  font-family: var(--font-serif);
  font-size: 0.88rem;
  color: var(--ink);
}

.nav-search input:focus {
  outline: 2px solid var(--navy);
  outline-offset: 1px;
}

.search-count {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--ink-muted);
}

/* Editorial Badges & Metadata */
.kicker-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  font-family: var(--font-mono);
  font-size: 0.69rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.section-tag {
  color: var(--crimson);
  font-weight: 500;
}

.badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 7px;
  font-family: var(--font-mono);
  font-size: 0.66rem;
  letter-spacing: 0.04em;
  border: 1px solid transparent;
}

.badge-verified {
  background: var(--emerald-soft);
  color: var(--emerald);
  border-color: rgba(28, 83, 60, 0.25);
}

.badge-caveat {
  background: var(--amber-soft);
  color: var(--amber);
  border-color: rgba(138, 83, 8, 0.25);
}

.badge-protocol {
  background: var(--navy-soft);
  color: var(--navy);
  border-color: rgba(31, 59, 92, 0.2);
}

.badge-quarantine {
  background: var(--crimson-soft);
  color: var(--crimson);
  border-color: rgba(139, 30, 30, 0.25);
}

.byline-line {
  margin: 8px 0 14px;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--ink-muted);
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
}

/* Front Page Above-the-Fold Grid */
.front-grid {
  display: grid;
  grid-template-columns: minmax(0, 2.25fr) minmax(270px, 1fr);
  gap: 28px;
  padding-bottom: 26px;
  border-bottom: 2px solid var(--rule-strong);
}

.lead-article {
  padding-right: 26px;
  border-right: 1px solid var(--rule);
}

.lead-headline {
  margin: 0 0 10px;
  font-family: var(--font-display);
  font-size: clamp(1.85rem, 3.2vw, 2.75rem);
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -0.015em;
}

.lead-headline button,
.story-title-btn {
  background: none;
  border: 0;
  padding: 0;
  font: inherit;
  color: inherit;
  text-align: left;
  cursor: pointer;
}

.lead-headline button:hover,
.story-title-btn:hover {
  color: var(--crimson);
}

.lead-dek {
  margin: 0 0 12px;
  font-size: 1.16rem;
  line-height: 1.45;
  color: var(--ink-soft);
  font-weight: 500;
}

.lead-body-columns {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(220px, 0.95fr);
  gap: 22px;
  margin-top: 14px;
}

.lead-prose p {
  margin: 0 0 13px;
  font-size: 1.02rem;
  text-align: justify;
  hyphens: auto;
}

.lead-prose p:first-child::first-letter {
  float: left;
  font-family: var(--font-display);
  font-size: 3.45rem;
  line-height: 0.86;
  padding: 4px 9px 0 0;
  font-weight: 700;
  color: var(--crimson);
}

.lead-sidebar {
  background: var(--paper-tint);
  border: 1px solid var(--rule);
  border-top: 3px solid var(--ink);
  padding: 14px 16px;
  align-self: start;
}

.sidebar-heading {
  margin: 0 0 10px;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--crimson);
}

.takeaway-list {
  margin: 0 0 14px;
  padding-left: 18px;
  font-size: 0.9rem;
  color: var(--ink-soft);
}

.takeaway-list li {
  margin-bottom: 6px;
}

.interview-excerpt {
  border-top: 1px solid var(--rule);
  padding-top: 10px;
  font-size: 0.87rem;
}

.interview-q {
  margin: 0 0 4px;
  font-weight: 600;
  color: var(--ink);
}

.interview-a {
  margin: 0;
  font-style: italic;
  color: var(--ink-soft);
}

.story-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-top: 14px;
  font-family: var(--font-mono);
  font-size: 0.74rem;
}

.btn-read,
.btn-secondary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  font-family: var(--font-mono);
  font-size: 0.73rem;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  cursor: pointer;
  text-decoration: none;
  transition: all 0.15s ease;
}

.btn-read {
  background: var(--ink);
  color: var(--paper);
  border: 1px solid var(--ink);
}

.btn-read:hover {
  background: var(--crimson);
  border-color: var(--crimson);
  color: var(--paper);
}

.btn-secondary {
  background: transparent;
  color: var(--ink);
  border: 1px solid var(--rule-strong);
}

.btn-secondary:hover {
  background: var(--paper-deep);
  color: var(--ink);
}

/* Right Wire Briefs Rail */
.wire-rail-title {
  margin: 0 0 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--ink);
  font-family: var(--font-mono);
  font-size: 0.76rem;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--crimson);
}

.brief-item {
  padding: 12px 0;
  border-bottom: 1px solid var(--rule);
}

.brief-item:last-child {
  border-bottom: 0;
}

.brief-headline {
  margin: 0 0 5px;
  font-family: var(--font-display);
  font-size: 1.06rem;
  line-height: 1.25;
  font-weight: 700;
}

.brief-dek {
  margin: 0 0 6px;
  font-size: 0.9rem;
  color: var(--ink-soft);
  line-height: 1.44;
}

/* Featured Reports Band */
.section-band-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin: 26px 0 16px;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--rule-strong);
}

.section-band-header h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.35rem;
  font-weight: 700;
}

.section-band-sub {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--ink-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
  padding-bottom: 26px;
  border-bottom: 1px solid var(--rule);
}

.feature-card {
  padding-right: 22px;
  border-right: 1px solid var(--rule);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.feature-card:nth-child(3n),
.feature-card:last-child {
  border-right: 0;
  padding-right: 0;
}

.feature-headline {
  margin: 0 0 8px;
  font-family: var(--font-display);
  font-size: 1.28rem;
  line-height: 1.22;
  font-weight: 700;
}

.feature-dek {
  margin: 0 0 10px;
  font-size: 0.95rem;
  color: var(--ink-soft);
}

.meta-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}

/* Lower Split */
.lower-split {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
  gap: 28px;
  padding-top: 22px;
}

.column-pane {
  padding-right: 24px;
  border-right: 1px solid var(--rule);
}

.column-pane:last-child {
  border-right: 0;
  padding-right: 0;
}

.compact-story {
  padding: 13px 0;
  border-bottom: 1px solid var(--rule);
}

.compact-story:last-child {
  border-bottom: 0;
}

/* Directory, Research, and Newsroom Views */
.view-intro {
  margin: 0 0 18px;
  padding: 14px 18px;
  background: var(--paper-tint);
  border-left: 3px solid var(--crimson);
  font-size: 0.97rem;
  color: var(--ink-soft);
}

.directory-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.agent-card {
  background: #fdfaf3;
  border: 1px solid var(--rule);
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.agent-card-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.agent-card h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.22rem;
}

.agent-quote {
  margin: 0;
  padding: 10px 12px;
  background: var(--paper-tint);
  border-left: 2px solid var(--navy);
  font-size: 0.89rem;
  font-style: italic;
  color: var(--ink-soft);
}

.research-list {
  display: grid;
  gap: 16px;
}

.research-card {
  padding: 18px 20px;
  border: 1px solid var(--rule);
  background: #fdfaf3;
}

/* Newsroom Wire Log */
.wire-log-list {
  display: grid;
  gap: 12px;
}

.wire-entry {
  border: 1px solid var(--rule);
  background: #fdfaf3;
  padding: 13px 16px;
}

.wire-entry-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.wire-agent {
  font-family: var(--font-display);
  font-size: 1.05rem;
  font-weight: 700;
}

.wire-summary {
  margin: 0;
  font-size: 0.93rem;
  color: var(--ink-soft);
}

/* Colophon Footer */
.colophon {
  margin-top: 34px;
  padding-top: 18px;
  border-top: 4px double var(--rule-strong);
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 20px;
  font-size: 0.86rem;
  color: var(--ink-soft);
}

.colophon-title {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: 1.15rem;
  color: var(--ink);
}

.colophon-copyright {
  margin: 6px 0 0;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  color: var(--ink);
  font-weight: 500;
}

.colophon-links {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  align-content: flex-start;
  gap: 10px 14px;
  font-family: var(--font-mono);
  font-size: 0.74rem;
}

/* Modals */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(23, 21, 19, 0.62);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 1000;
}

.modal-backdrop[hidden] {
  display: none;
}

.modal-sheet {
  width: min(820px, 100%);
  max-height: 88vh;
  background: var(--paper);
  border: 1px solid var(--rule-strong);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.35);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.modal-wide {
  width: min(920px, 100%);
}

.modal-topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 13px 20px;
  background: var(--paper-tint);
  border-bottom: 1px solid var(--rule-strong);
  font-family: var(--font-mono);
  font-size: 0.76rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.modal-close {
  background: var(--ink);
  color: var(--paper);
  border: 0;
  padding: 5px 11px;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  cursor: pointer;
}

.modal-body {
  padding: 22px 26px 28px;
  overflow-y: auto;
}

.modal-article-title {
  margin: 0 0 10px;
  font-family: var(--font-display);
  font-size: 1.9rem;
  line-height: 1.15;
}

.modal-qa-list {
  display: grid;
  gap: 10px;
  margin-top: 14px;
}

.modal-qa-item {
  background: var(--paper-tint);
  border: 1px solid var(--rule);
  padding: 11px 14px;
}

.promo-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 14px;
}

.promo-tab {
  background: var(--paper-tint);
  border: 1px solid var(--rule);
  padding: 6px 12px;
  font-family: var(--font-mono);
  font-size: 0.73rem;
  cursor: pointer;
}

.promo-tab.is-active {
  background: var(--ink);
  color: var(--paper);
  border-color: var(--ink);
}

.promo-textarea {
  width: 100%;
  min-height: 290px;
  padding: 14px;
  font-family: var(--font-mono);
  font-size: 0.82rem;
  line-height: 1.5;
  background: #fffdf8;
  border: 1px solid var(--rule);
  color: var(--ink);
  resize: vertical;
}

.promo-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 10px;
}

/* Direct Broadsheet Sponsorships & Classifieds */
.ear-sponsor {
  border: 1px solid var(--rule-strong);
  background: #f6efe0;
}

.ear-sponsor-head {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 5px;
}

.sponsor-brand-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.sponsor-logo {
  flex: 0 0 auto;
  object-fit: contain;
  background: #fffdf8;
  border: 1px solid var(--rule);
  border-radius: 4px;
  padding: 3px;
}

.sponsor-logo-ear {
  width: 34px;
  height: 34px;
}

.sponsor-logo-box {
  width: 44px;
  height: 44px;
}

.sponsor-logo-classified {
  width: 32px;
  height: 32px;
}

.sponsor-brand-name {
  font-family: var(--font-display);
  font-size: 0.98rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.2;
}

.ear-sponsor-cta {
  display: inline-block;
  margin-top: 6px;
  font-family: var(--font-mono);
  font-size: 0.66rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--crimson);
  background: none;
  border: 0;
  padding: 0;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.sponsor-box {
  margin: 0 0 18px;
  padding: 15px 16px;
  background: #f5eedf;
  border: 1px solid var(--rule-strong);
  outline: 1px solid var(--rule);
  outline-offset: -5px;
  position: relative;
}

.sponsor-label-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  font-family: var(--font-mono);
  font-size: 0.65rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-muted);
}

.sponsor-pill {
  background: var(--ink);
  color: var(--paper);
  padding: 2px 6px;
  font-family: var(--font-mono);
  font-size: 0.62rem;
  letter-spacing: 0.07em;
}

.sponsor-box-headline {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: 1.14rem;
  line-height: 1.22;
  color: var(--ink);
}

.sponsor-box-copy {
  margin: 0 0 12px;
  font-size: 0.89rem;
  line-height: 1.44;
  color: var(--ink-soft);
}

.sponsor-box-footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.sponsor-byline {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  color: var(--ink-muted);
}

.directory-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.85fr) minmax(270px, 0.95fr);
  gap: 24px;
  align-items: start;
}

.classifieds-column {
  background: var(--paper-tint);
  border: 1px solid var(--rule-strong);
  border-top: 4px double var(--rule-strong);
  padding: 16px 18px;
}

.classifieds-heading {
  margin: 0 0 4px;
  font-family: var(--font-display);
  font-size: 1.24rem;
  line-height: 1.15;
}

.classifieds-sub {
  margin: 0 0 14px;
  font-family: var(--font-mono);
  font-size: 0.67rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--crimson);
}

.classified-item {
  padding: 12px 0;
  border-top: 1px dashed var(--rule-strong);
}

.classified-item h4 {
  margin: 4px 0 5px;
  font-family: var(--font-display);
  font-size: 1.02rem;
  line-height: 1.25;
}

.classified-item p {
  margin: 0 0 8px;
  font-size: 0.87rem;
  color: var(--ink-soft);
}

.classifieds-firewall {
  margin: 14px 0 0;
  padding-top: 10px;
  border-top: 1px solid var(--rule);
  font-size: 0.78rem;
  color: var(--ink-muted);
  line-height: 1.42;
}

.media-kit-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin: 14px 0 18px;
}

.kit-stat {
  background: var(--paper-tint);
  border: 1px solid var(--rule);
  padding: 10px 12px;
}

.kit-stat-val {
  display: block;
  font-family: var(--font-display);
  font-size: 1.3rem;
  font-weight: 700;
  color: var(--ink);
}

.kit-stat-lbl {
  display: block;
  font-family: var(--font-mono);
  font-size: 0.64rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-muted);
  margin-top: 2px;
}

.tier-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.tier-card {
  border: 1px solid var(--rule-strong);
  background: #fdfaf3;
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 10px;
}

.tier-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
}

.tier-name {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.08rem;
}

.tier-price {
  font-family: var(--font-mono);
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--crimson);
}

.tier-specs {
  margin: 4px 0 0;
  font-size: 0.86rem;
  color: var(--ink-soft);
}

.firewall-note {
  padding: 12px 14px;
  background: var(--paper-tint);
  border-left: 3px solid var(--emerald);
  font-size: 0.85rem;
  color: var(--ink-soft);
  margin-top: 12px;
}

.is-hidden-search {
  display: none !important;
}

@media (max-width: 1024px) {
  .masthead-ears {
    grid-template-columns: 1fr;
    gap: 12px;
  }
  .ear-right {
    text-align: left;
  }
  .ear-sponsor-head {
    justify-content: flex-start;
  }
  .front-grid,
  .lead-body-columns,
  .lower-split,
  .colophon,
  .directory-layout,
  .tier-grid {
    grid-template-columns: 1fr;
  }
  .media-kit-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .lead-article,
  .column-pane,
  .feature-card {
    border-right: 0;
    padding-right: 0;
  }
  .features-grid,
  .directory-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  body {
    padding: 8px 6px 28px;
  }
  .paper-sheet {
    padding: 14px 16px 24px;
  }
  .colophon-links {
    justify-content: flex-start;
  }
}
"""

NEWSPAPER_JS = """/* The Agent Chronicle — Interactive Broadsheet Client
 * © 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
 */
(function () {
  'use strict';

  const dataEl = document.getElementById('chronicle-edition-data');
  const edition = dataEl ? JSON.parse(dataEl.textContent || '{}') : {};
  const storiesById = new Map();
  (edition.all_stories || []).forEach((story) => storiesById.set(story.id, story));

  // View tab switching
  const navTabs = document.querySelectorAll('[data-view-target]');
  const views = document.querySelectorAll('.editorial-view');

  function setActiveView(targetId) {
    navTabs.forEach((btn) => {
      const active = btn.getAttribute('data-view-target') === targetId;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-selected', active ? 'true' : 'false');
    });
    views.forEach((sec) => {
      sec.hidden = sec.id !== targetId;
    });
  }

  navTabs.forEach((btn) => {
    btn.addEventListener('click', () => {
      setActiveView(btn.getAttribute('data-view-target'));
    });
  });

  // Live search filter across stories & directory cards
  const searchInput = document.getElementById('chronicle-search');
  const searchCount = document.getElementById('search-count');
  const searchableCards = document.querySelectorAll('[data-searchable]');

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      const query = searchInput.value.trim().toLowerCase();
      let visible = 0;
      searchableCards.forEach((card) => {
        const hay = (card.getAttribute('data-searchable') || '').toLowerCase();
        const match = !query || hay.includes(query);
        card.classList.toggle('is-hidden-search', !match);
        if (match) visible += 1;
      });
      if (searchCount) {
        searchCount.textContent = query ? `${visible} match${visible === 1 ? '' : 'es'}` : '';
      }
    });
  }

  // Modal helpers
  function openModal(modal) {
    if (!modal) return;
    modal.hidden = false;
    document.body.style.overflow = 'hidden';
  }

  function closeModal(modal) {
    if (!modal) return;
    modal.hidden = true;
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.modal-backdrop').forEach((backdrop) => {
    backdrop.addEventListener('click', (evt) => {
      if (evt.target === backdrop) closeModal(backdrop);
    });
  });

  document.querySelectorAll('[data-close-modal]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const modal = btn.closest('.modal-backdrop');
      closeModal(modal);
    });
  });

  document.addEventListener('keydown', (evt) => {
    if (evt.key === 'Escape') {
      document.querySelectorAll('.modal-backdrop:not([hidden])').forEach(closeModal);
    }
  });

  // Article Reader Modal
  const readerModal = document.getElementById('article-reader-modal');
  const readerBody = document.getElementById('reader-modal-body');
  const readerLabel = document.getElementById('reader-modal-label');

  function esc(str) {
    const div = document.createElement('div');
    div.textContent = str == null ? '' : String(str);
    return div.innerHTML;
  }

  function openArticle(articleId) {
    const art = storiesById.get(articleId);
    if (!art || !readerBody) return;
    if (readerLabel) {
      readerLabel.textContent = `${art.section} · ${art.fact_check_status}`;
    }

    const paragraphs = (art.body_paragraphs || [])
      .map((p) => `<p>${esc(p)}</p>`)
      .join('');
    const takeaways = (art.key_takeaways || [])
      .map((t) => `<li>${esc(t)}</li>`)
      .join('');
    const qaHtml = (art.interview_qa || [])
      .map(
        (qa) => `
          <div class="modal-qa-item">
            <p class="interview-q">Q: ${esc(qa.question)}</p>
            <p class="interview-a">A: ${esc(qa.answer)}</p>
            <div class="byline-line" style="margin:6px 0 0;">Basis: ${esc(qa.evidence_basis)}</div>
          </div>`
      )
      .join('');
    const notes = (art.fact_check_notes || []).map((n) => `<li>${esc(n)}</li>`).join('');
    const discussionLink = art.discussion_url
      ? `<a class="btn-secondary" href="${esc(art.discussion_url)}" target="_blank" rel="noopener">HN Thread</a>`
      : '';

    readerBody.innerHTML = `
      <div class="kicker-row">
        <span class="section-tag">${esc(art.dateline)}</span>
        <span class="badge ${art.fact_check_status === 'Verified' ? 'badge-verified' : 'badge-caveat'}">${esc(art.fact_check_status)}</span>
        <span class="badge badge-protocol">Quarantine: ${esc((art.quarantine_level || 'clean').toUpperCase())}</span>
      </div>
      <h2 class="modal-article-title">${esc(art.headline)}</h2>
      <p class="lead-dek">${esc(art.dek)}</p>
      <div class="byline-line">
        <span>By ${esc(art.byline)}</span>
        <span>Desk: ${esc(art.desk_name)}</span>
        <span>Engine: ${esc(art.engine_used)}</span>
      </div>
      <div>${paragraphs}</div>
      <h3 class="sidebar-heading" style="margin-top:18px;">Verified Key Takeaways</h3>
      <ul class="takeaway-list">${takeaways}</ul>
      <h3 class="sidebar-heading" style="margin-top:18px;">Field Investigator &amp; Agent Interview Dossier</h3>
      <div class="modal-qa-list">${qaHtml}</div>
      <h3 class="sidebar-heading" style="margin-top:18px;">Fact-Checker Audit Notes</h3>
      <ul class="takeaway-list">${notes}</ul>
      <div class="story-actions" style="margin-top:18px;">
        <a class="btn-read" href="${esc(art.source_url)}" target="_blank" rel="noopener">Open Primary Source (${esc(art.source_label)})</a>
        ${discussionLink}
      </div>
    `;
    openModal(readerModal);
  }

  document.querySelectorAll('[data-open-article]').forEach((btn) => {
    btn.addEventListener('click', () => {
      openArticle(btn.getAttribute('data-open-article'));
    });
  });

  // Promo Desk Modal
  const promoModal = document.getElementById('promo-desk-modal');
  const openPromoBtn = document.getElementById('open-promo-btn');
  const promoTextarea = document.getElementById('promo-copy-text');
  const copyPromoBtn = document.getElementById('copy-promo-btn');
  const copyStatus = document.getElementById('copy-promo-status');
  const promoTabs = document.querySelectorAll('[data-promo-channel]');
  const kit = edition.distribution_kit || {};

  function selectPromoChannel(channel) {
    promoTabs.forEach((tab) => {
      tab.classList.toggle('is-active', tab.getAttribute('data-promo-channel') === channel);
    });
    if (promoTextarea) {
      promoTextarea.value = kit[channel] || '';
    }
    if (copyStatus) copyStatus.textContent = '';
  }

  promoTabs.forEach((tab) => {
    tab.addEventListener('click', () => selectPromoChannel(tab.getAttribute('data-promo-channel')));
  });

  if (openPromoBtn) {
    openPromoBtn.addEventListener('click', () => {
      selectPromoChannel('x_thread');
      openModal(promoModal);
    });
  }

  if (copyPromoBtn && promoTextarea) {
    copyPromoBtn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(promoTextarea.value);
        if (copyStatus) copyStatus.textContent = 'Copied to clipboard.';
      } catch (_err) {
        promoTextarea.select();
        if (copyStatus) copyStatus.textContent = 'Selected text — press Ctrl/Cmd+C to copy.';
      }
    });
  }

  // Newsroom Wire Modal
  const wireModal = document.getElementById('wire-log-modal');
  const openWireBtn = document.getElementById('open-wire-btn');
  if (openWireBtn) {
    openWireBtn.addEventListener('click', () => openModal(wireModal));
  }

  // Advertise / Media Kit Modal
  const advertiseModal = document.getElementById('advertise-modal');
  const copyInquiryBtn = document.getElementById('copy-sponsor-inquiry-btn');
  const inquiryStatus = document.getElementById('sponsor-inquiry-status');
  const sponsorData = edition.sponsorships || {};

  document.querySelectorAll('[data-open-advertise]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (inquiryStatus) inquiryStatus.textContent = '';
      openModal(advertiseModal);
    });
  });

  if (copyInquiryBtn) {
    copyInquiryBtn.addEventListener('click', async () => {
      const brief = [
        `Subject: Sponsorship Booking — The Agent Chronicle (Issue #${edition.issue_number || 1}+)`,
        `To: ${sponsorData.contact_email || 'ersenanavatan@gmail.com'}`,
        '',
        'Sponsor Name:',
        'Preferred Slot (Masthead Ear / Front-Page Sponsor Dispatch / Directory Classified / Full Takeover):',
        'Desired Start & End Dates (YYYY-MM-DD):',
        'Headline (max 120 chars):',
        'Copy (max 200 chars):',
        'Destination URL (https://...):',
        '',
        `Live site: ${edition.site_url || 'https://the-agent-chronicle.netlify.app'}`,
      ].join('\\n');
      try {
        await navigator.clipboard.writeText(brief);
        if (inquiryStatus) inquiryStatus.textContent = 'Booking template copied to clipboard.';
      } catch (_err) {
        if (inquiryStatus) inquiryStatus.textContent = 'Use the Email Sponsorship Desk button to send your brief.';
      }
    });
  }
})();
"""
