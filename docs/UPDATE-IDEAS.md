# UPDATE-IDEAS — Next Improvements for wcag-auditor

This is the active backlog as of 2026-12-24. Completed roadmap work and implementation tranches are recorded in
[CHANGELOG.md](../CHANGELOG.md). The operating principle remains: improve the trustworthiness and
workflow fit of findings before adding broad new coverage.

Effort tags: S = hours, M = days, L = a week or more.

## P1 — Remaining professional workflow work

### 1.2 Screenshots of findings

Add an opt-in `--screenshots` flow, deduped and capped per rule/page. Save locator or bounded-box
evidence as report assets and link it from HTML and Markdown. **Effort: M**

### 1.3 Interactive client-side HTML report enhancements

The HTML report now meets WCAG 2.2 AA contrast and landmark checks with W3C Understanding links and
zero CDN/script dependencies. Next: add client-side filtering/sorting/grouping while preserving
self-audited WCAG compliance. **Effort: M**

### 1.8 Finish crawl controls

Include/exclude patterns, delay, and robots behavior are available. Add sitemap seeding and document
the intended fail-open behavior when robots.txt cannot be read. **Effort: S**

## P2 — Coverage expansion

### 2.1 Remaining responsive & behavioral rules

The core deterministic batch (heading structure, viewport zoom, focusable content in `aria-hidden`,
duplicate referenced IDs, table headers/fieldsets, valid `lang`, and Label in Name) is now shipped.
Next candidates: reflow (1.4.10), consistent help (3.2.6), non-text contrast (1.4.11), orientation
(1.3.4), and text-spacing survival (1.4.12). **Effort: M**

### 2.2 Keyboard-navigation walk

Provide an optional, bounded Tab traversal that records focus stops. Use its evidence for keyboard
accessibility, traps, focus order, focus visibility, and Focus Not Obscured. **Effort: L**

### 2.3 Optional axe-core engine

Offer `--engine native|axe|both`; map axe `incomplete` results to `needs_review`, identify source
engine, and deduplicate using criterion and element identity. **Effort: M**

### 2.4–2.6 Better semantics and configuration

- Reuse browser-computed accessible names in name-dependent rules. **M**
- Add viewport, reduced-motion, dark-mode, and zoom contexts. **M**
- Add `.wcag-auditor.toml` for rule settings, crawl scope, output, and extension of built-in i18n data. **S–M**

## P3 — Differentiators and intelligence

- Run-to-run diffing and trends built on baseline fingerprints. **M**
- Parallel, retryable, cost-accounted, evidence-grounded synthetic-user review. **S–M**
- Opt-in severity-weighted site score with an explicit non-conformance disclaimer. **S**
- WCAG-EM scope notes, conformance target, and richer interchange output. **S–M**

## P4 — Engineering health

1. Add bounded parallel page auditing. **M**
2. Add page-level progress rather than a single spinner. **S**
3. Summarize audio-description review findings to keep the review queue high-signal. **S**

## Recommended sequence

1. Deliver `--screenshots`, sitemap seeding, and interactive filters on the WCAG 2.2 AA HTML report.
2. Add responsive/behavioral rules (reflow, non-text contrast, text spacing) and bounded keyboard walk.
3. Add optional `axe-core` execution (`--engine native|axe|both`) and computed accessible-name alignment.
4. Add `.wcag-auditor.toml`, multi-context runs, run-to-run diffs, and grounded synthetic-user findings.
