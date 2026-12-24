"""Regression tests for VPAT/SARIF truthfulness, HTML self-audit, and rule fixes."""

import json

from unittest.mock import patch

from click.testing import CliRunner

from wcag_auditor.cli import cli
from wcag_auditor.reporter import Reporter
from wcag_auditor.rules.core_rules import EmptyLinksRule, MissingLangRule, MissingTitleRule, get_core_rules
from wcag_auditor.rules.operable_rules import LabelInNameRule, NavigableRule
from wcag_auditor.rules.perceivable_rules import (
    AdaptableLandmarksRule,
    ComplexAltTextRule,
    ContrastMinimumRule,
    HeadingStructureRule,
    TableAndFieldsetRule,
    ViewportZoomRule,
)
from wcag_auditor.rules.robust_rules import (
    ARIAValidationRule,
    AriaHiddenFocusRule,
    DuplicateReferencedIdsRule,
)
from wcag_auditor.wcag_data import WCAG_22_AA_CRITERIA, understanding_url


def test_wcag_data_understanding_urls_use_official_slugs():
    assert len(WCAG_22_AA_CRITERIA) == 55
    assert understanding_url("1.1.1") == "https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html"
    assert understanding_url("2.4.4") == "https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html"
    assert understanding_url("2.4.11") == "https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html"
    assert understanding_url("9.9.9") is None


def test_vpat_never_claims_supports_for_needs_review_only_rules():
    results = {
        "base_url": "https://example.test",
        "pages_audited": 1,
        "execution_status": "completed",
        "evidence_complete": True,
        "violations": [],
        "manual_reviews": [],
        "warnings": [],
        "passed": [
            {"rule": "keyboard-accessibility", "wcag": "2.1.1", "status": "passed"},
            {"rule": "focus-not-obscured", "wcag": "2.4.11", "status": "passed"},
            {"rule": "missing-lang", "wcag": "3.1.1", "status": "passed"},
        ],
    }
    vpat = Reporter(results).generate("vpat")
    row_211 = next(line for line in vpat.splitlines() if line.startswith("| 2.1.1 "))
    row_2411 = next(line for line in vpat.splitlines() if line.startswith("| 2.4.11 "))
    row_311 = next(line for line in vpat.splitlines() if line.startswith("| 3.1.1 "))

    assert "| Not Evaluated |" in row_211
    assert "| Not Evaluated |" in row_2411
    assert "| Supports |" in row_311


def test_vpat_emits_not_applicable_and_escapes_pipes():
    results = {
        "base_url": "https://example.test",
        "pages_audited": 1,
        "execution_status": "completed",
        "evidence_complete": True,
        "violations": [
            {
                "rule": "empty-links",
                "wcag": "2.4.4",
                "message": "Broken | pipe\nnewline",
                "page_url": "https://example.test/",
            }
        ],
        "manual_reviews": [],
        "warnings": [],
        "passed": [
            {"rule": "audio-description-track", "wcag": "1.2.5", "status": "not_applicable"},
        ],
    }
    vpat = Reporter(results).generate("vpat")
    row_125 = next(line for line in vpat.splitlines() if line.startswith("| 1.2.5 "))
    row_244 = next(line for line in vpat.splitlines() if line.startswith("| 2.4.4 "))

    assert "| Not Applicable |" in row_125
    assert "Broken \\| pipe newline" in row_244


def test_sarif_uses_official_help_uri_review_kind_and_fingerprints():
    results = {
        "base_url": "https://example.test",
        "violations": [
            {
                "rule": "empty-links",
                "wcag": "2.4.4",
                "impact": "serious",
                "description": "Links must have discernible text",
                "message": "Link has no text",
                "page_url": "https://example.test/",
                "element": "<a></a>",
                "fingerprint": "fp-violation-1",
            }
        ],
        "manual_reviews": [
            {
                "rule": "focus-not-obscured",
                "wcag": "2.4.11",
                "impact": "serious",
                "finding_type": "needs_review",
                "description": "Focused controls must not be obscured",
                "message": "Sticky bar overlaps focus",
                "page_url": "https://example.test/",
                "element": "<button>Save</button>",
                "fingerprint": "fp-review-1",
            }
        ],
    }
    sarif = json.loads(Reporter(results).generate("sarif"))
    run = sarif["runs"][0]
    rules = {r["id"]: r for r in run["tool"]["driver"]["rules"]}
    assert rules["empty-links"]["helpUri"] == "https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html"
    assert (
        rules["focus-not-obscured"]["helpUri"]
        == "https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html"
    )

    by_rule = {r["ruleId"]: r for r in run["results"]}
    assert by_rule["empty-links"]["kind"] == "fail"
    assert by_rule["empty-links"]["level"] == "error"
    assert by_rule["empty-links"]["partialFingerprints"]["wcagAuditorFingerprint"] == "fp-violation-1"

    assert by_rule["focus-not-obscured"]["kind"] == "review"
    assert by_rule["focus-not-obscured"]["level"] == "note"
    assert by_rule["focus-not-obscured"]["partialFingerprints"]["wcagAuditorFingerprint"] == "fp-review-1"


def test_html_report_passes_wcag_self_audit(page):
    results = {
        "base_url": "https://example.test",
        "pages_audited": 1,
        "execution_status": "completed",
        "evidence_complete": True,
        "total_violations": 1,
        "total_manual_reviews": 1,
        "total_warnings": 1,
        "total_passed": 1,
        "violations": [
            {
                "rule": "empty-links",
                "wcag": "2.4.4",
                "level": "A",
                "impact": "serious",
                "description": "Links must have discernible text",
                "element": '<a href="/x"></a>',
                "message": "Link has no discernible text",
                "suggestion": "Add link text",
                "truncated": True,
                "total": 25,
            }
        ],
        "manual_reviews": [
            {
                "rule": "focus-not-obscured",
                "wcag": "2.4.11",
                "level": "AA",
                "impact": "moderate",
                "description": "Check sticky overlap",
                "element": "<button>Go</button>",
                "message": "Check manually",
                "suggestion": "Verify scroll-margin",
            }
        ],
        "warnings": [{"rule": "note", "message": "Sample warning"}],
        "passed": [{"rule": "missing-lang", "wcag": "3.1.1", "level": "A", "description": "Lang present"}],
    }
    html = Reporter(results).generate("html")
    page.set_content(html)

    for rule in (
        MissingLangRule(),
        MissingTitleRule(),
        AdaptableLandmarksRule(),
        NavigableRule(),
        ContrastMinimumRule(),
    ):
        findings = [f for f in rule.evaluate(page) if f.get("finding_type", "violation") != "needs_review"]
        assert findings == [], f"HTML report failed self-audit rule {rule.metadata.id}: {findings}"


def test_decorative_svg_inside_labelled_button_is_not_flagged(page):
    page.set_content('<button><svg viewBox="0 0 16 16"><path d="M0 0h16v16H0z"/></svg>Save</button>')
    assert ComplexAltTextRule().evaluate(page) == []


def test_broken_aria_labelledby_is_flagged_for_links_and_images(page):
    page.set_content('<a href="/home" aria-labelledby="missing-id"></a><img src="x.png" aria-labelledby="missing-id">')
    assert len(EmptyLinksRule().evaluate(page)) == 1
    assert len(ComplexAltTextRule().evaluate(page)) == 1


def test_tabpanel_with_aria_label_is_valid(page):
    page.set_content('<div role="tabpanel" aria-label="Account settings">Content</div>')
    assert ARIAValidationRule().evaluate(page) == []


def test_core_rules_registry_has_40_active_rules():
    assert len(get_core_rules()) == 40


def test_missing_lang_validates_bcp47_syntax(page):
    page.set_content('<html lang="not a valid tag!"><body>Hi</body></html>')
    findings = MissingLangRule().evaluate(page)
    assert len(findings) == 1
    assert "invalid BCP 47" in findings[0]["message"]

    page.set_content('<html lang="en-US"><body>Hi</body></html>')
    assert MissingLangRule().evaluate(page) == []


def test_heading_structure_flags_missing_h1_empty_and_skipped_levels(page):
    page.set_content("<h2>Section</h2><h4>Skipped</h4><h3></h3>")
    findings = HeadingStructureRule().evaluate(page)
    messages = [f["message"] for f in findings]
    assert any("missing a top-level <h1>" in m for m in messages)
    assert any("Skipped heading level" in m for m in messages)
    assert any("is empty" in m for m in messages)

    page.set_content("<h1>Title</h1><h2>Section</h2><h3>Subsection</h3>")
    assert HeadingStructureRule().evaluate(page) == []


def test_viewport_zoom_flags_disabled_or_restricted_scaling(page):
    page.set_content('<head><meta name="viewport" content="width=device-width, user-scalable=no"></head>')
    assert len(ViewportZoomRule().evaluate(page)) == 1

    page.set_content('<head><meta name="viewport" content="width=device-width, maximum-scale=1.0"></head>')
    assert len(ViewportZoomRule().evaluate(page)) == 1

    page.set_content('<head><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>')
    assert ViewportZoomRule().evaluate(page) == []


def test_aria_hidden_focus_flags_focusable_descendants(page):
    page.set_content('<div aria-hidden="true"><button>Hidden trap</button></div>')
    assert len(AriaHiddenFocusRule().evaluate(page)) == 1

    page.set_content('<div aria-hidden="true"><button tabindex="-1">Safe</button></div>')
    assert AriaHiddenFocusRule().evaluate(page) == []


def test_duplicate_referenced_ids_flags_only_referenced_duplicates(page):
    page.set_content(
        '<label for="dup">Name</label><input id="dup"><input id="dup">'
        '<div id="unreferenced"></div><div id="unreferenced"></div>'
    )
    findings = DuplicateReferencedIdsRule().evaluate(page)
    assert len(findings) == 1
    assert 'id="dup"' in findings[0]["message"]


def test_table_and_fieldset_structure_flags_missing_headers_and_ungrouped_radios(page):
    page.set_content(
        '<table><tr><td>A</td><td>B</td></tr></table>'
        '<input type="radio" name="plan" value="a"><input type="radio" name="plan" value="b">'
    )
    findings = TableAndFieldsetRule().evaluate(page)
    assert len(findings) == 2

    page.set_content(
        '<table role="presentation"><tr><td>Layout</td></tr></table>'
        '<table><thead><tr><th scope="col">Col</th></tr></thead><tbody><tr><td>Val</td></tr></tbody></table>'
        '<fieldset><legend>Plan</legend>'
        '<input type="radio" name="plan" value="a"><input type="radio" name="plan" value="b">'
        '</fieldset>'
    )
    assert TableAndFieldsetRule().evaluate(page) == []


def test_label_in_name_flags_mismatched_aria_label(page):
    page.set_content('<button aria-label="Submit form">Continue</button><button aria-label="Save changes">Save</button>')
    findings = LabelInNameRule().evaluate(page)
    assert len(findings) == 1
    assert "Submit form" in findings[0]["message"]


def test_check_command_supports_format_output_and_fail_on(tmp_path):
    out_file = tmp_path / "single.json"
    with patch("wcag_auditor.cli.Auditor") as mock_auditor:
        mock_auditor.return_value.audit.return_value = {
            "base_url": "https://example.test",
            "pages_audited": 1,
            "execution_status": "completed",
            "evidence_complete": True,
            "total_violations": 1,
            "violation_types": {"empty-links": 1},
            "violations": [
                {
                    "rule": "empty-links",
                    "wcag": "2.4.4",
                    "impact": "serious",
                    "message": "Link has no text",
                }
            ],
            "manual_reviews": [],
            "warnings": [],
            "passed": [],
            "pages": [],
        }
        result = CliRunner().invoke(
            cli,
            [
                "check",
                "https://example.test",
                "--format",
                "json",
                "--output",
                str(out_file),
                "--fail-on",
                "serious",
            ],
        )
    assert result.exit_code == 1
    assert out_file.exists()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["summary"]["total_violations"] == 1
