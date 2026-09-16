"""Tests for the CLI module."""
import pytest
from click.testing import CliRunner
from wcag_auditor.cli import cli
from unittest.mock import patch, MagicMock


class TestCLI:
    """Test cases for CLI commands."""
    
    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()
    
    def test_cli_help(self):
        """Test CLI help command."""
        result = self.runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert "WCAG Auditor" in result.output
        assert "Audit websites for WCAG 2.2 compliance" in result.output
    
    def test_cli_version(self):
        """Test CLI version command."""
        result = self.runner.invoke(cli, ['--version'])
        assert result.exit_code == 0
        assert "version" in result.output
    
    @patch('wcag_auditor.cli.Auditor')
    def test_audit_command(self, mock_auditor_class):
        """Test audit command."""
        mock_auditor = MagicMock()
        mock_auditor.audit.return_value = {
            "base_url": "https://example.com",
            "pages_audited": 1,
            "total_violations": 0,
            "total_warnings": 0,
            "total_passed": 5,
            "violation_types": {},
            "violations": [],
            "warnings": [],
            "passed": [],
            "pages": []
        }
        mock_auditor_class.return_value = mock_auditor
        
        result = self.runner.invoke(cli, ['audit', 'https://example.com'])
        
        assert result.exit_code == 0
        mock_auditor_class.assert_called_once()
        mock_auditor.audit.assert_called_once()

    @patch('wcag_auditor.cli.Auditor')
    def test_audit_command_supports_vpat(self, mock_auditor_class):
        """VPAT output should be reachable from the public CLI."""
        mock_auditor = MagicMock()
        mock_auditor.audit.return_value = {
            "base_url": "https://example.com",
            "pages_audited": 1,
            "total_violations": 0,
            "total_warnings": 0,
            "total_passed": 5,
            "violation_types": {},
            "violations": [],
            "warnings": [],
            "passed": [],
            "pages": []
        }
        mock_auditor_class.return_value = mock_auditor

        result = self.runner.invoke(cli, ['audit', 'https://example.com', '--format', 'vpat'])

        assert result.exit_code == 0
        assert "Accessibility Conformance Report" in result.output

    @patch('wcag_auditor.cli.UserPassRunner')
    @patch('wcag_auditor.cli.load_user_pass_config')
    @patch('wcag_auditor.cli.Auditor')
    def test_audit_command_runs_user_pass_when_enabled(self, mock_auditor_class, mock_load_config, mock_runner_class):
        mock_auditor = MagicMock()
        mock_auditor.audit.return_value = {
            "base_url": "https://example.com",
            "pages_audited": 1,
            "total_violations": 0,
            "total_manual_reviews": 0,
            "total_warnings": 0,
            "total_passed": 5,
            "violation_types": {},
            "manual_review_types": {},
            "violations": [],
            "manual_reviews": [],
            "warnings": [],
            "passed": [],
            "pages": [],
            "sampling": {},
            "wcag_em": {},
            "page_artifacts": [],
        }
        mock_auditor_class.return_value = mock_auditor
        mock_load_config.return_value = object()

        mock_runner = MagicMock()
        mock_runner.run.return_value = {
            "status": "completed",
            "provider": "openrouter",
            "pages_reviewed": 1,
            "agents": [],
            "findings": [],
            "themes": [],
            "rewrite_suggestions": [],
            "errors": [],
            "limitations": [],
        }
        mock_runner_class.return_value = mock_runner

        result = self.runner.invoke(cli, ['audit', 'https://example.com', '--user-pass'])

        assert result.exit_code == 0
        mock_load_config.assert_called_once_with('.env')
        mock_runner.run.assert_called_once()
        assert "SYNTHETIC USER PASS" in result.output
    
    @patch('wcag_auditor.cli.Auditor')
    def test_check_command(self, mock_auditor_class):
        """Test check command."""
        mock_auditor = MagicMock()
        mock_auditor.audit.return_value = {
            "base_url": "https://example.com",
            "pages_audited": 1,
            "total_violations": 2,
            "total_warnings": 0,
            "total_passed": 3,
            "violation_types": {"missing-alt-text": 2},
            "violations": [
                {
                    "rule": "missing-alt-text",
                    "count": 2,
                    "impact": "critical"
                }
            ],
            "warnings": [],
            "passed": [],
            "pages": []
        }
        mock_auditor_class.return_value = mock_auditor
        
        result = self.runner.invoke(cli, ['check', 'https://example.com'])
        
        assert result.exit_code == 0
        assert "missing-alt-text" in result.output
        assert "2" in result.output

    @patch('wcag_auditor.cli.Auditor')
    def test_check_command_uses_violation_types_for_counts(self, mock_auditor_class):
        """Check summary counts must come from aggregated violation_types."""
        mock_auditor = MagicMock()
        mock_auditor.audit.return_value = {
            "base_url": "https://example.com",
            "pages_audited": 1,
            "total_violations": 2,
            "total_warnings": 0,
            "total_passed": 3,
            "violation_types": {"missing-alt-text": 2},
            "violations": [
                {
                    "rule": "missing-alt-text",
                    "impact": "critical"
                },
                {
                    "rule": "missing-alt-text",
                    "impact": "critical"
                }
            ],
            "warnings": [],
            "passed": [],
            "pages": []
        }
        mock_auditor_class.return_value = mock_auditor

        result = self.runner.invoke(cli, ['check', 'https://example.com'])

        assert result.exit_code == 0
        assert "missing-alt-text" in result.output
        assert "2" in result.output
    
    @patch('wcag_auditor.cli.Auditor')
    def test_summary_command(self, mock_auditor_class):
        """Test summary command."""
        mock_auditor = MagicMock()
        mock_auditor.audit.return_value = {
            "base_url": "https://example.com",
            "pages_audited": 5,
            "total_violations": 10,
            "total_warnings": 2,
            "total_passed": 20,
            "violation_types": {
                "missing-alt-text": 5,
                "empty-links": 3,
                "missing-lang": 2
            },
            "violations": [],
            "warnings": [],
            "passed": [],
            "pages": []
        }
        mock_auditor_class.return_value = mock_auditor
        
        result = self.runner.invoke(cli, ['summary', 'https://example.com'])
        
        assert result.exit_code == 0
        assert "Pages audited: 5" in result.output
        assert "Total violations: 10" in result.output

    def test_render_command(self, tmp_path):
        """Test render command produces requested format from audit JSON."""
        import json
        audit_file = tmp_path / "audit.json"
        audit_file.write_text(
            json.dumps({
                "base_url": "https://example.com",
                "pages_audited": 1,
                "total_violations": 0,
                "total_manual_reviews": 0,
                "total_warnings": 0,
                "total_passed": 1,
                "violations": [],
                "manual_reviews": [],
                "warnings": [],
                "passed": [{"rule": "missing-lang", "wcag": "3.1.1", "level": "A", "description": "Lang attribute"}],
                "pages": []
            }),
            encoding="utf-8"
        )
        out_vpat = tmp_path / "vpat.md"
        result = self.runner.invoke(cli, ['render', str(audit_file), '--format', 'vpat', '-o', str(out_vpat)])
        assert result.exit_code == 0
        assert out_vpat.exists()
        assert "Accessibility Conformance Report" in out_vpat.read_text(encoding="utf-8")

    @patch('wcag_auditor.cli.Auditor')
    def test_audit_execution_failure_exits_with_code_2(self, mock_auditor_class):
        """When execution_status == 'failed', audit must exit with code 2."""
        mock_auditor = MagicMock()
        mock_auditor.audit.return_value = {
            "base_url": "https://example.com",
            "execution_status": "failed",
            "pages_attempted": 1,
            "pages_completed": 0,
            "pages_failed": 1,
            "warnings": [{"rule": "execution-failure", "message": "Failed to load page"}],
            "violations": [],
            "manual_reviews": [],
            "passed": [],
            "pages": []
        }
        mock_auditor_class.return_value = mock_auditor

        result = self.runner.invoke(cli, ['audit', 'https://example.com'])
        assert result.exit_code == 2

    def test_review_merge_na_verdict(self, tmp_path):
        """Review merge with n-a verdict retains adjudication in not_applicable."""
        import json, csv
        audit_file = tmp_path / "audit.json"
        audit_file.write_text(
            json.dumps({
                "base_url": "https://example.com",
                "manual_reviews": [{
                    "finding_id": "finding-test-1",
                    "rule": "focus-not-obscured",
                    "wcag": "2.4.11",
                    "level": "AA",
                    "impact": "serious",
                    "element": "<a>",
                    "page_url": "https://example.com/test",
                }],
                "violations": [],
                "passed": [],
            }),
            encoding="utf-8"
        )
        csv_file = tmp_path / "checklist.csv"
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["finding_id", "page", "wcag", "element", "evidence", "verdict (pass/fail/n-a)", "reviewer", "notes"])
            writer.writerow(["finding-test-1", "https://example.com/test", "2.4.11", "<a>", "", "n-a", "Auditor Alice", "Component is hidden on mobile"])

        merged_file = tmp_path / "merged.json"
        result = self.runner.invoke(cli, ['review', 'merge', str(audit_file), str(csv_file), '-o', str(merged_file)])
        assert result.exit_code == 0

        merged_data = json.loads(merged_file.read_text(encoding="utf-8"))
        assert len(merged_data["manual_reviews"]) == 0
        assert len(merged_data["violations"]) == 0
        assert len(merged_data["not_applicable"]) == 1
        assert merged_data["not_applicable"][0]["verdict"] == "n-a"
        assert merged_data["not_applicable"][0]["reviewer"] == "Auditor Alice"
