# Changelog

This file records completed work. The active future plan lives in
[roadmap.md](roadmap.md) and [docs/UPDATE-IDEAS.md](docs/UPDATE-IDEAS.md).

## Unreleased

### Harmony, truthfulness, and deterministic coverage

- Added canonical WCAG 2.2 Level A/AA metadata and official W3C Understanding URLs (`wcag_auditor.wcag_data`) across Markdown, HTML, and SARIF outputs.
- Aligned `coverage_type` across all rules (`automated`, `partial-heuristic`, `needs-review-only`), fixed VPAT conformance claims (no longer claiming `Supports` for review-only/heuristic rules, properly emitting `Not Applicable`, and escaping Markdown table cells), and regenerated `docs/coverage.md`.
- Fixed SARIF 2.1.0 `helpUri`, `kind: "review"` / `level: "note"` for manual reviews, and `partialFingerprints`.
- Rebuilt the HTML report for WCAG 2.2 AA compliance (skip link, `<header>`/`<nav>`/`<main>` landmarks, AA+ badge contrast, zero `<script>` tags, 320px reflow) with an automated Playwright self-audit test.
- Added 6 deterministic WCAG 2.2 rules (`heading-structure`, `viewport-zoom`, `table-and-fieldset-structure`, `label-in-name`, `aria-hidden-focus`, `duplicate-referenced-ids`) and BCP 47 `<html lang>` validation, bringing coverage to 40 active rules.
- Refactored core, alt-text, and ARIA validation rules into single-pass in-page scans, cached `page.title()` once per page, and centralized `compute_fingerprint` and `STABLE_SELECTOR_JS`.
- Added `--format`, `--output`, `--storage-state`, `--max-findings-per-rule`, and `--fail-on` parity to `check`, and scope/auth options to `summary`.
- Moved `render_executive_markdown` to `reporter.py`, moved `logging.basicConfig` out of `auditor.py` import time, resolved all `mypy` and `flake8` errors, removed unused `urllib3`, and added GitHub Actions CI.

### Review corrections

- Preserve complete contrast outcomes before per-bucket evidence caps; record uncapped rule counts.
- Reject partial execution, rule failures, and truncated evidence for CI success and baseline replacement.
- Normalize actual saved JSON for rendering and preserve execution metadata and review adjudications.
- Keep regex scope syntax compatible, add explicit `glob:` syntax, preserve hash routes, and check redirect destinations.
- Distinguish suppressed manual reviews from defects in VPAT output.
- Preserve legacy colliding review occurrences and reject ambiguous checklist IDs.
- Correct inline target exemptions and spacing checks, keyboard-handler uncertainty, focusable disabled controls,
  media applicability, and page provenance for automatic checks.
- Add focused regression coverage; tests are intentionally left for the operator to run.

### Tranche 3: complete finding evidence and language-safe heuristics

#### Changed

- Removed legacy per-rule result caps. `--max-findings-per-rule` is now the single truncation boundary,
  allowing reports and CI output to disclose the accurate pre-cap total.
- Moved definitive phrase-based heuristics into shared English, German, and Spanish language data.
  Unsupported document languages now receive review-only findings where a hard result would depend on
  language interpretation.
- Extended localized detection to automatic-content controls, link purpose, pointer and drag alternatives,
  error guidance, required-field indicators, accessible authentication, and input-purpose signals.

### Tranche 2: interaction evidence and finding caps

#### Added

- Review-only heuristics for non-focusable custom keyboard controls and custom pointer controls.
- A real Focus Not Obscured pass that focuses each candidate, measures persistent overlay coverage,
  and restores the original focus and scroll state.
- `--max-findings-per-rule` for audit and baseline commands, with engine-level truncation metadata.

### Tranche 1: trustworthy professional workflow

### Added

- Finding provenance and evidence: page URL/title, element selector, accessible name, role, bounding
  box, and frame context where an element can be resolved safely.
- SARIF output, CI impact thresholds, baseline suppression/update, and stderr-only progress output.
- Storage-state authentication, include/exclude crawl scope, robots handling, and crawl delay.
- Manual-review checklist export and merge workflow.
- Complete WCAG 2.2 A/AA VPAT table and generated coverage matrix.

### Changed

- Contrast and Focus Not Obscured uncertainty is routed to manual review; their capped results disclose
  truncation.
- VPAT support claims now require successful automated evidence and do not claim support after a rule
  crash.
- Playwright minimum version is 1.49 to support ARIA snapshots.

### Fixed

- Corrected the WCAG 2.2 A/AA source data to 55 current criteria, including 3.2.6 and 3.3.8 levels and
  removal of obsolete 4.1.1.
- Robots.txt failures no longer silently reduce a crawl to the seed page.
- Ordinary stacking contexts no longer cause contrast checks to become manual review without an actual
  overlapping positioned element.

## Historical foundation

Before Tranche 1, the project delivered the headless Playwright audit engine, the abstract-rule and
metadata model, 34 active rules across the POUR categories, representative crawl/SPA sampling,
WCAG-EM metadata, basic VPAT output, remediation suggestions, and the synthetic user-pass layer.
