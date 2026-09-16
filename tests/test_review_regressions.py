"""Evidence integrity regressions from the September project review."""

import csv
import json
import re
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from wcag_auditor.auditor import Auditor
from wcag_auditor.cli import cli
from wcag_auditor.reporter import Reporter
from wcag_auditor.report_model import normalize_report, incomplete_reason
from wcag_auditor.rules.perceivable_rules import ContrastMinimumRule, AudioDescriptionRule, FocusAppearanceRule
from wcag_auditor.rules.operable_rules import TargetSizeRule, KeyboardAccessibilityRule


def snapshot(**updates):
    result = {
        "base_url": "https://example.test/", "pages_audited": 1,
        "execution_status": "completed", "evidence_complete": True,
        "pages_attempted": 1, "pages_completed": 1, "pages_failed": 0,
        "total_violations": 0, "total_manual_reviews": 0, "total_passed": 0,
        "total_warnings": 0, "violations": [], "manual_reviews": [],
        "passed": [], "warnings": [], "pages": [],
    }
    result.update(updates)
    return result


def review_finding(**updates):
    finding = {
        "rule": "keyboard-trap", "wcag": "2.1.2", "impact": "critical",
        "finding_type": "needs_review", "element": '<div title="A|B">Dialog</div>',
        "message": "Check escape behavior", "page_url": "https://example.test/a",
        "fingerprint": "shared-template-key",
    }
    finding.update(updates)
    return finding


@pytest.mark.parametrize("output_format", ["json", "markdown", "html", "vpat"])
def test_render_accepts_actual_exported_json(tmp_path, output_format):
    original = snapshot(pages_audited=3, total_violations=1,
                        violations=[{"rule": "missing-lang", "wcag": "3.1.1", "message": "Missing language"}],
                        not_applicable=[{"finding_id": "reviewed", "verdict": "n-a", "reviewer": "Alice"}])
    saved = tmp_path / "audit.json"
    saved.write_text(Reporter(original).generate("json"))
    output = tmp_path / "rendered"
    result = CliRunner().invoke(cli, ["render", str(saved), "-f", output_format, "-o", str(output)])
    assert result.exit_code == 0, result.output
    text = output.read_text()
    assert "https://example.test/" in text
    if output_format == "json":
        data = json.loads(text)
        assert data["summary"]["pages_audited"] == 3
        assert data["summary"]["total_violations"] == 1
        assert data["execution_status"] == "completed"
        assert data["pages_completed"] == 1
        assert data["not_applicable"] == original["not_applicable"]
        assert data["metadata"] == json.loads(saved.read_text())["metadata"]


def test_legacy_summary_is_normalized_without_mutation():
    saved = {"summary": {"base_url": "https://example.test", "pages_audited": 4}, "violations": []}
    before = deepcopy(saved)
    assert normalize_report(saved)["pages_audited"] == 4
    assert saved == before


@pytest.mark.parametrize("updates", [
    {"execution_status": "partial", "pages_failed": 1},
    {"execution_status": "failed", "pages_audited": 0},
    {"warnings": [{"rule": "contrast-minimum", "status": "failed", "message": "Rule evaluation crashed"}]},
    {"evidence_complete": False},
])
@pytest.mark.parametrize("command", ["audit", "baseline", "check", "summary"])
def test_incomplete_results_never_pass_or_replace_baselines(tmp_path, monkeypatch, updates, command):
    monkeypatch.chdir(tmp_path)
    baseline = tmp_path / "baseline.json"
    baseline.write_text('[{"fingerprint":"keep-existing"}]')
    before = baseline.read_bytes()
    args = {
        "audit": ["audit", "https://example.test", "--fail-on", "minor", "-f", "json"],
        "baseline": ["baseline", "update", "https://example.test", "-o", str(baseline)],
        "check": ["check", "https://example.test"],
        "summary": ["summary", "https://example.test"],
    }[command]
    with patch("wcag_auditor.cli.Auditor") as auditor:
        auditor.return_value.audit.return_value = snapshot(**updates)
        result = CliRunner().invoke(cli, args)
    assert result.exit_code == 2, result.output
    assert baseline.read_bytes() == before


def test_contrast_cap_cannot_hide_later_violation(page):
    page.set_content('<html lang="en"><title>Test</title>'
                     '<p style="background:linear-gradient(white,black)">Uncertain</p>'
                     '<p style="color:#eee;background:white">Low contrast</p></html>')
    auditor = Auditor("https://example.test/", respect_robots=False, max_findings_per_rule=1)
    auditor.wcag_rules = [ContrastMinimumRule()]
    result = auditor._check_page(page, auditor.base_url)
    assert len(result.violations) == 1
    assert len(result.manual_reviews) == 1
    assert result.rule_outcomes[0]["violations"] == 1
    assert result.rule_outcomes[0]["manual_reviews"] == 1


def test_full_counts_survive_truncation(page):
    page.set_content('<html lang="en"><title>Test</title>' +
                     '<p style="color:#eee;background:white">Low contrast</p>' * 3 + '</html>')
    auditor = Auditor("https://example.test/", respect_robots=False, max_findings_per_rule=1)
    auditor.wcag_rules = [ContrastMinimumRule()]
    result = auditor._check_page(page, auditor.base_url)
    assert len(result.violations) == 1
    assert result.rule_outcomes[0]["violations"] == 3
    assert result.violations[0]["total"] == 3
    assert incomplete_reason(snapshot(violations=result.violations)) is not None


def test_regex_and_explicit_glob_scope():
    for pattern in [r"/private/.*", "glob:*/private/*", r"regex:/private/.*"]:
        auditor = Auditor("https://example.test", excludes=[pattern], respect_robots=False)
        assert not auditor._should_visit("https://example.test/private/account")
        assert auditor._should_visit("https://example.test/public")
    auditor = Auditor("https://example.test", includes=[r"/items?/\d+$"], respect_robots=False)
    assert auditor._should_visit("https://example.test/item/12")
    assert auditor._should_visit("https://example.test/items/12")
    assert not auditor._should_visit("https://outside.test/items/12")
    with pytest.raises(re.error):
        Auditor("https://example.test", excludes=["["], respect_robots=False)


def test_hash_routes_preserve_document_and_query(page):
    page.set_content('<a href="#/settings">Settings</a><a href="https://example.test/app/?lang=en#/help">Help</a>')
    auditor = Auditor("https://example.test/app/", respect_robots=False)
    assert auditor._extract_links(page, "https://example.test/app/?lang=en") == {
        "https://example.test/app/?lang=en#/settings", "https://example.test/app/?lang=en#/help",
    }


@pytest.mark.parametrize("destination", ["https://outside.test/", "https://example.test/private/account"])
def test_redirect_destination_is_not_audited_outside_scope(destination):
    auditor = Auditor("https://example.test/", respect_robots=False, excludes=[r"/private/.*"])
    with patch("wcag_auditor.auditor.sync_playwright") as pw, patch.object(auditor, "_check_page") as check:
        page = pw.return_value.__enter__.return_value.chromium.launch.return_value.new_context.return_value.new_page.return_value
        page.goto.return_value = SimpleNamespace(status=200)
        page.url = destination
        result = auditor.audit()
    check.assert_not_called()
    assert result["execution_status"] == "failed"
    assert result["pages_completed"] == 0
    assert result["pages_failed"] == 1


def test_rule_crash_marks_run_partial():
    auditor = Auditor("https://example.test/", respect_robots=False, max_depth=0)
    rule = MagicMock()
    rule.metadata.id = "broken-rule"
    rule.evaluate.side_effect = RuntimeError("broken")
    auditor.wcag_rules = [rule]
    with patch("wcag_auditor.auditor.sync_playwright") as pw, patch.object(
        auditor, "_collect_page_insights", return_value={"url": auditor.base_url, "template": "/", "page_type": "home"}
    ):
        page = pw.return_value.__enter__.return_value.chromium.launch.return_value.new_context.return_value.new_page.return_value
        page.goto.return_value = SimpleNamespace(status=200)
        page.url = auditor.base_url
        page.title.return_value = "Test"
        result = auditor.audit()
    assert result["execution_status"] == "partial"
    assert result["rule_outcomes"][0]["status"] == "failed"
    assert incomplete_reason(result)


def test_media_applicability_and_pass_provenance(page):
    page.set_content('<html lang="en"><title>No video</title><main>Hello</main></html>')
    auditor = Auditor("https://example.test/", respect_robots=False)
    auditor.wcag_rules = [AudioDescriptionRule()]
    result = auditor._check_page(page, auditor.base_url)
    assert result.passed[0]["status"] == "not_applicable"
    assert result.passed[0]["page_url"] == auditor.base_url
    assert result.passed[0]["page_title"] == "No video"


@pytest.mark.parametrize("finding_type,expected", [("needs_review", "Not Evaluated"), ("violation", "Partially Supports")])
def test_vpat_keeps_suppressed_review_and_defect_distinct(finding_type, expected):
    report = Reporter(snapshot(known_issues=[review_finding(finding_type=finding_type)])).generate("vpat")
    row = next(line for line in report.splitlines() if line.startswith("| 2.1.2"))
    assert f"| {expected} |" in row


def test_small_inline_navigation_is_not_prose(page):
    page.set_content('<nav><a href="/a">A</a><a href="/b">B</a><a href="/c">C</a></nav>')
    assert len(TargetSizeRule().evaluate(page)) == 3


def test_small_prose_links_and_spaced_controls_are_exempt(page):
    page.set_content('<p>Read our <a href="/policy">policy</a> for details.</p>')
    assert TargetSizeRule().evaluate(page) == []
    page.set_content('<style>button{width:16px;height:16px;padding:0;margin:20px}</style><button>A</button><button>B</button>')
    assert TargetSizeRule().evaluate(page) == []


def test_external_keyboard_listener_is_not_a_confirmed_failure(page):
    page.set_content('''<div role="button" tabindex="0" onclick="window.activated=true">Save</div>
        <script>document.querySelector('div').addEventListener('keydown', e => {
            if (e.key === 'Enter') e.target.click();
        });</script>''')
    page.locator("div").focus()
    page.keyboard.press("Enter")
    assert page.evaluate("window.activated") is True
    findings = KeyboardAccessibilityRule().evaluate(page)
    assert findings and all(f["finding_type"] == "needs_review" for f in findings)


@pytest.mark.parametrize("attribute", ['aria-disabled="true"', 'tabindex="-1"'])
def test_focusable_controls_still_need_an_indicator(page, attribute):
    page.set_content(f'<style>button{{outline:none;box-shadow:none}}</style><button {attribute}>Save</button>')
    assert len(FocusAppearanceRule().evaluate(page)) == 1


def test_natively_disabled_control_is_not_focus_failure(page):
    page.set_content('<button disabled>Save</button>')
    assert FocusAppearanceRule().evaluate(page) == []


@pytest.mark.parametrize("format", ["csv", "md"])
def test_legacy_colliding_findings_survive_blank_round_trip(tmp_path, format):
    audit = tmp_path / "audit.json"
    checklist = tmp_path / f"checklist.{format}"
    output = tmp_path / "merged.json"
    findings = [review_finding(), review_finding(page_url="https://example.test/b")]
    audit.write_text(Reporter(snapshot(manual_reviews=findings, total_manual_reviews=2)).generate("json"))
    runner = CliRunner()
    exported = runner.invoke(cli, ["review", "export", str(audit), "-f", format, "-o", str(checklist)])
    assert exported.exit_code == 0, exported.output
    merged = runner.invoke(cli, ["review", "merge", str(audit), str(checklist), "-o", str(output)])
    assert merged.exit_code == 0, merged.output
    data = json.loads(output.read_text())
    assert len(data["manual_reviews"]) == 2
    assert len({f["finding_id"] for f in data["manual_reviews"]}) == 2
    assert data["summary"]["total_manual_reviews"] == 2


def test_merge_preserves_na_and_automatic_page_counts_through_render(tmp_path):
    audit, checklist, merged, rendered = [tmp_path / name for name in ["audit.json", "review.csv", "merged.json", "rendered.json"]]
    finding = review_finding(finding_id="review-1")
    passed = [{"rule": "missing-title", "page_url": finding["page_url"], "status": "passed"}]
    data = snapshot(manual_reviews=[finding], total_manual_reviews=1, passed=passed, total_passed=1,
                    pages=[{"url": finding["page_url"], "passed_count": 1}])
    audit.write_text(Reporter(data).generate("json"))
    runner = CliRunner()
    assert runner.invoke(cli, ["review", "export", str(audit), "-o", str(checklist)]).exit_code == 0
    with checklist.open(newline="") as f:
        rows = list(csv.reader(f))
    rows[1][5:8] = ["n-a", "Alice", "No applicable component"]
    with checklist.open("w", newline="") as f:
        csv.writer(f).writerows(rows)
    result = runner.invoke(cli, ["review", "merge", str(audit), str(checklist), "-o", str(merged)])
    assert result.exit_code == 0, result.output
    result = runner.invoke(cli, ["render", str(merged), "-f", "json", "-o", str(rendered)])
    assert result.exit_code == 0, result.output
    data = json.loads(rendered.read_text())
    assert data["not_applicable"][0]["reviewer"] == "Alice"
    assert data["summary"]["total_manual_reviews"] == 0
    assert data["pages"][0]["passed_count"] == 1


def test_ambiguous_old_checklist_does_not_overwrite_audit(tmp_path):
    audit = tmp_path / "audit.json"
    checklist = tmp_path / "old.csv"
    audit.write_text(Reporter(snapshot(manual_reviews=[review_finding(), review_finding()])).generate("json"))
    before = audit.read_bytes()
    checklist.write_text("finding_id,verdict\nshared-template-key,fail\n")
    result = CliRunner().invoke(cli, ["review", "merge", str(audit), str(checklist)])
    assert result.exit_code == 1
    assert "re-export" in result.output
    assert audit.read_bytes() == before


def test_focus_probe_restores_original_focus(page):
    page.set_content('<input id="original"><button>Next</button>')
    page.locator('#original').focus()
    FocusAppearanceRule().evaluate(page)
    assert page.locator('#original').evaluate('el => document.activeElement === el')
