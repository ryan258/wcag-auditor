# Architecture Decisions

- Preserve the 3-part split: `cli.py` is adapter, `auditor.py` is domain engine, `reporter.py` is formatter.
- Keep the synthetic user pass as a fourth, optional layer that consumes the audit snapshot after crawling; it must not be embedded inside WCAG rule checks.
- Preserve the rule-registry pattern in `rules.core_rules.get_core_rules()`; add or change rules by editing one registry entry plus one rule class.
- Preserve the normalized result schema from `Auditor.audit()`; extend it with additive keys such as `page_artifacts`, `sampling`, or `user_pass` instead of coupling renderers to crawl internals.
- Preserve `AuditResult` as the per-page boundary object; aggregate once, render later.
- Preserve `wcag_auditor.__version__` as the single version source of truth; downstream metadata should read it, not duplicate it.
- Keep crawling synchronous and single-threaded until ordering, retries, and shared-state contracts are redesigned explicitly.
- Keep the crawler same-domain only; widening scope is an architectural change, not a small feature.
- Keep raw host calls concentrated: Playwright in `Auditor.audit()`, OpenRouter HTTP in `user_pass.client`, filesystem writes in CLI, escaping in `_esc`.
- Keep HTML escaping centralized; any new HTML output path must route page-derived values through `_esc`.
- Keep unsupported checks honest: rule coverage is intentionally partial; uncertain contrast results require manual review.
- Keep capability gaps surfaced as warnings, never as silent passes.
- Keep command handlers thin; new commands should compose `Auditor` and `Reporter`, not fork crawl logic.
- Keep synthetic reviewer output clearly labeled as advisory; do not mix it into WCAG violations, manual review counts, or VPAT conformance language.
- Keep package metadata synchronized across duplicate sources until version data is consolidated.
- Keep tests patching stable boundaries; move seams only with corresponding test rewrites.
- Keep result payloads serializable and host-neutral so new outputs or APIs can reuse them without re-crawling.
- Keep browser-specific assumptions inside the audit and rule layers; serialized reports contain plain data.
- Keep timestamps and logging as peripheral concerns; they must not alter rule outcomes or result counts.

- Saved JSON and engine snapshots are normalized through `report_model.normalize_report`; serialization retains execution status, rule outcomes, and adjudication evidence.
- Truncation limits retained examples, separately by outcome; uncapped counts live in `rule_outcomes`. Incomplete execution or evidence cannot authorize CI success or baseline replacement.
- Bare scope patterns remain regular expressions; `glob:` explicitly opts into glob syntax.
