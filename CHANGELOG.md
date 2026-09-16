# Changelog

This file records completed work. The active future plan lives in
[roadmap.md](roadmap.md) and [docs/UPDATE-IDEAS.md](docs/UPDATE-IDEAS.md).

## Unreleased

### Review corrections — implementation awaiting local regression results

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
