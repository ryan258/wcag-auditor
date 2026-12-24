"""Report generation for WCAG audit results."""

import html
import json
import time
from collections import OrderedDict
from datetime import datetime
from typing import Any, Dict, List
from urllib.parse import urlsplit

from wcag_auditor import __version__
from wcag_auditor.report_model import incomplete_reason, normalize_report
from wcag_auditor.wcag_data import WCAG_22_AA_CRITERIA, understanding_url


def _esc(value: Any) -> str:
    """HTML-escape a value for safe interpolation into markup."""
    return html.escape(str(value))


def _md_cell(value: Any) -> str:
    """Escape a value for safe interpolation inside a Markdown table cell."""
    return str(value).replace("|", "\\|").replace("\r\n", " ").replace("\n", " ")


def _html_link(url: Any, label: Any = None) -> str:
    """Link only absolute web URLs; saved reports may contain untrusted fields."""
    text = _esc(url if label is None else label)
    try:
        parsed = urlsplit(str(url))
    except ValueError:
        return text
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        return text
    return f'<a href="{_esc(url)}">{text}</a>'


class Reporter:
    """Generate reports from audit results."""

    def __init__(self, results: Dict[str, Any]):
        self.results = normalize_report(results)

    def generate(self, format: str) -> str:
        """Generate report in specified format."""
        if format == "json":
            return self._generate_json()
        if format == "html":
            return self._generate_html()
        if format == "markdown":
            return self._generate_markdown()
        if format == "vpat":
            return self._generate_vpat()
        if format == "sarif":
            return self._generate_sarif()
        return self._generate_text()

    def _summary(self) -> Dict[str, Any]:
        return {
            "base_url": self.results.get("base_url"),
            "pages_audited": self.results.get("pages_audited", 0),
            "total_violations": self.results.get("total_violations", 0),
            "total_manual_reviews": self.results.get("total_manual_reviews", 0),
            "total_warnings": self.results.get("total_warnings", 0),
            "total_passed": self.results.get("total_passed", 0),
            "total_not_applicable": self.results.get("total_not_applicable", 0),
            "execution_status": self.results.get("execution_status", "unknown"),
            "evidence_complete": self.results.get("evidence_complete"),
        }

    def _render_markdown_findings(self, findings: List[Dict[str, Any]], heading: str) -> str:
        if not findings:
            return f"## {heading} (0)\n\nNone.\n"

        # Group findings by rule so shared metadata isn't repeated.
        groups: "OrderedDict[str, Dict[str, Any]]" = OrderedDict()
        for finding in findings:
            rule = finding.get("rule", "Unknown")
            if rule not in groups:
                groups[rule] = {
                    "rule": rule,
                    "wcag": finding.get("wcag", "Unknown"),
                    "level": finding.get("level", "Unknown"),
                    "impact": finding.get("impact", "Unknown"),
                    "description": finding.get("description", "No description"),
                    "suggestion": finding.get("suggestion", "No suggestion"),
                    "remediation_code": finding.get("remediation_code"),
                    "instances": [],
                }
            groups[rule]["instances"].append(finding)

        total = len(findings)
        blocks = [f"## {heading} ({total} across {len(groups)} rules)\n"]
        for group in groups.values():
            instances = group["instances"]

            # Check if any instance was truncated, and display a note
            is_truncated = any(inst.get("truncated") for inst in instances)
            page_totals: Dict[str, int] = {}
            for inst in instances:
                p_url = inst.get("page_url", "")
                if inst.get("truncated") and "total" in inst:
                    page_totals[p_url] = max(page_totals.get(p_url, 0), inst["total"])
                elif p_url not in page_totals:
                    page_totals[p_url] = len([i for i in instances if i.get("page_url") == p_url])
            total_matched = sum(page_totals.values()) if is_truncated else len(instances)
            truncation_suffix = f" (showing {len(instances)} of {total_matched})" if is_truncated else ""

            wcag_ref = group["wcag"]
            wcag_url = understanding_url(wcag_ref)
            wcag_display = f"[{wcag_ref}]({wcag_url})" if wcag_url else str(wcag_ref)

            block = [
                f"### {group['rule']} ({len(instances)}){truncation_suffix}",
                f"- **WCAG:** {wcag_display} (Level {group['level']})",
                f"- **Impact:** {group['impact']}",
                f"- **Description:** {group['description']}",
                f"- **Suggestion:** {group['suggestion']}",
            ]
            remediation = group.get("remediation_code")
            if remediation:
                block.append("\n```html")
                block.append(remediation)
                block.append("```")

            block.append("")
            block.append("| # | Page | Element | Message / Identity |")
            block.append("|---|------|---------|--------------------|")
            for idx, instance in enumerate(instances, 1):
                page_url = instance.get("page_url")
                page_title = _md_cell(instance.get("page_title", "Page")).replace("]", "\\]")
                page_cell = f"[{page_title}]({page_url})" if page_url else "Unknown"

                element = _md_cell(instance.get("element", "Unknown"))
                message = _md_cell(instance.get("message", ""))

                details = []
                if instance.get("selector"):
                    details.append(f"**Selector:** `{instance['selector']}`")
                if instance.get("accessible_name"):
                    details.append(f"**Name:** \"{instance['accessible_name']}\"")
                if instance.get("role"):
                    details.append(f"**Role:** `{instance['role']}`")
                if instance.get("bounding_box"):
                    bbox = instance["bounding_box"]
                    coords = (
                        f"x={bbox.get('x')}, y={bbox.get('y')}, "
                        f"w={bbox.get('width')}, h={bbox.get('height')}"
                    )
                    details.append(f"**Coords:** {coords}")
                if instance.get("frame_context"):
                    fc = instance["frame_context"]
                    details.append(f"**Frame:** `{fc.get('src') or fc.get('name')}`")

                if details:
                    escaped_details = [_md_cell(d) for d in details]
                    message += " <br>" + " \\| ".join(escaped_details)

                block.append(f"| {idx} | {page_cell} | `{element}` | {message} |")

            blocks.append("\n".join(block))
            blocks.append("")
        return "\n".join(blocks)

    def _render_text_findings(self, findings: List[Dict[str, Any]], heading: str) -> str:
        lines = [f"{heading.upper()} ({len(findings)})", "-" * (len(heading) + 4), ""]
        if not findings:
            lines.append("None.")
            lines.append("")
            return "\n".join(lines)

        for finding in findings:
            lines.append(f"Rule: {finding.get('rule', 'Unknown')}")
            if finding.get("wcag") or finding.get("level"):
                wcag = finding.get("wcag", "Unknown")
                level = finding.get("level", "Unknown")
                lines.append(f"WCAG: {wcag} (Level {level})")
            if finding.get("impact"):
                lines.append(f"Impact: {finding['impact']}")
            if finding.get("description"):
                lines.append(f"Description: {finding['description']}")
            lines.append(f"Element: {finding.get('element', 'Unknown')}")
            lines.append(f"Message: {finding.get('message', 'No message')}")
            if finding.get("suggestion"):
                lines.append(f"Suggestion: {finding['suggestion']}")
            remediation = finding.get("remediation_code")
            if remediation:
                lines.append("Remediation:")
                lines.append(remediation)
            lines.append("")
        return "\n".join(lines)

    def _render_text_messages(self, items: List[Dict[str, Any]], heading: str) -> str:
        lines = [f"{heading.upper()} ({len(items)})", "-" * (len(heading) + 4), ""]
        if not items:
            lines.append("None.")
            lines.append("")
            return "\n".join(lines)

        for item in items:
            lines.append(f"Rule: {item.get('rule', 'Unknown')}")
            lines.append(f"Message: {item.get('message', 'No message')}")
            lines.append("")
        return "\n".join(lines)

    def _render_text_passed_checks(self, items: List[Dict[str, Any]]) -> str:
        lines = [f"PASSED CHECKS ({len(items)})", "-----------------", ""]
        if not items:
            lines.append("None.")
            lines.append("")
            return "\n".join(lines)

        for item in items:
            lines.append(f"Rule: {item.get('rule', 'Unknown')}")
            lines.append(f"Description: {item.get('description', 'No description')}")
            lines.append(f"WCAG: {item.get('wcag', 'Unknown')} (Level {item.get('level', 'Unknown')})")
            lines.append("")
        return "\n".join(lines)

    def _render_markdown_user_pass(self) -> str:
        user_pass = self.results.get("user_pass")
        if not user_pass:
            return ""

        lines = [
            "## Synthetic User Pass",
            "",
            "- **Status:** {0}".format(user_pass.get("status", "unknown")),
            "- **Provider:** {0}".format(user_pass.get("provider", "unknown")),
            "- **Pages reviewed:** {0}".format(user_pass.get("pages_reviewed", 0)),
        ]

        agents = user_pass.get("agents", [])
        if agents:
            lines.append("- **Models:** {0}".format(", ".join(
                "{0}={1}".format(agent.get("agent_id", "unknown"), agent.get("model", "unknown"))
                for agent in agents
            )))

        limitations = user_pass.get("limitations", [])
        if limitations:
            lines.extend(["", "### Limits", ""])
            for limitation in limitations:
                lines.append("- {0}".format(limitation))

        errors = user_pass.get("errors", [])
        if errors:
            lines.extend(["", "### Errors", ""])
            for error in errors:
                lines.append("- **{0}:** {1}".format(error.get("stage", "stage"), error.get("message", "Unknown error")))

        themes = user_pass.get("themes", [])
        lines.extend(["", "### Themes ({0})".format(len(themes)), ""])
        if themes:
            for theme in themes:
                lines.append("#### {0} on {1}".format(
                    theme.get("category", "general"),
                    theme.get("page_title") or theme.get("page_url", "Unknown page"),
                ))
                lines.append("- **Target:** {0}".format(theme.get("target_text", "General page flow")))
                lines.append("- **Issue:** {0}".format(theme.get("issue", "No issue provided")))
                lines.append("- **Suggested change:** {0}".format(theme.get("suggested_change", "No suggestion provided")))
                lines.append("- **Agents:** {0}".format(", ".join(theme.get("agent_ids", [])) or "None"))
                lines.append("")
        else:
            lines.append("None.")

        rewrites = user_pass.get("rewrite_suggestions", [])
        lines.extend(["", "### Rewrite Suggestions ({0})".format(len(rewrites)), ""])
        if rewrites:
            for rewrite in rewrites:
                lines.append("- **Page:** {0}".format(rewrite.get("page_url", "Unknown")))
                lines.append("  **Location:** {0}".format(rewrite.get("location", "General copy")))
                lines.append("  **Current:** `{0}`".format(rewrite.get("current_text", "")))
                lines.append("  **Proposed:** `{0}`".format(rewrite.get("proposed_text", "")))
                lines.append("  **Why:** {0}".format(rewrite.get("rationale", "No rationale provided")))
        else:
            lines.append("None.")

        lines.append("")
        return "\n".join(lines)

    def _render_text_user_pass(self) -> str:
        user_pass = self.results.get("user_pass")
        if not user_pass:
            return ""

        lines = [
            "SYNTHETIC USER PASS",
            "-------------------",
            "",
            "Status: {0}".format(user_pass.get("status", "unknown")),
            "Provider: {0}".format(user_pass.get("provider", "unknown")),
            "Pages reviewed: {0}".format(user_pass.get("pages_reviewed", 0)),
            "",
        ]

        agents = user_pass.get("agents", [])
        if agents:
            lines.append("Models: {0}".format(", ".join(
                "{0}={1}".format(agent.get("agent_id", "unknown"), agent.get("model", "unknown"))
                for agent in agents
            )))
            lines.append("")

        for limitation in user_pass.get("limitations", []):
            lines.append("Limit: {0}".format(limitation))
        if user_pass.get("limitations"):
            lines.append("")

        for error in user_pass.get("errors", []):
            lines.append("Error ({0}): {1}".format(error.get("stage", "stage"), error.get("message", "Unknown error")))
        if user_pass.get("errors"):
            lines.append("")

        themes_header = "Themes ({0})".format(len(user_pass.get("themes", [])))
        lines.append(themes_header)
        lines.append("-" * len(themes_header))
        lines.append("")
        for theme in user_pass.get("themes", []):
            lines.append("Category: {0}".format(theme.get("category", "general")))
            lines.append("Page: {0}".format(theme.get("page_title") or theme.get("page_url", "Unknown page")))
            lines.append("Target: {0}".format(theme.get("target_text", "General page flow")))
            lines.append("Issue: {0}".format(theme.get("issue", "No issue provided")))
            lines.append("Suggested change: {0}".format(theme.get("suggested_change", "No suggestion provided")))
            lines.append("Agents: {0}".format(", ".join(theme.get("agent_ids", [])) or "None"))
            lines.append("")
        if not user_pass.get("themes"):
            lines.append("None.")
            lines.append("")

        rewrites_header = "Rewrite Suggestions ({0})".format(len(user_pass.get("rewrite_suggestions", [])))
        lines.append(rewrites_header)
        lines.append("-" * len(rewrites_header))
        lines.append("")
        for rewrite in user_pass.get("rewrite_suggestions", []):
            lines.append("Page: {0}".format(rewrite.get("page_url", "Unknown")))
            lines.append("Location: {0}".format(rewrite.get("location", "General copy")))
            lines.append("Current: {0}".format(rewrite.get("current_text", "")))
            lines.append("Proposed: {0}".format(rewrite.get("proposed_text", "")))
            lines.append("Why: {0}".format(rewrite.get("rationale", "No rationale provided")))
            lines.append("")
        if not user_pass.get("rewrite_suggestions"):
            lines.append("None.")
            lines.append("")

        return "\n".join(lines)

    def _render_html_user_pass(self) -> str:
        user_pass = self.results.get("user_pass")
        if not user_pass:
            return ""

        html_output = """
    <div class="user-pass">
        <h2>Synthetic User Pass</h2>
        <p><strong>Status:</strong> {status}</p>
        <p><strong>Provider:</strong> {provider}</p>
        <p><strong>Pages reviewed:</strong> {pages_reviewed}</p>
""".format(
            status=_esc(user_pass.get("status", "unknown")),
            provider=_esc(user_pass.get("provider", "unknown")),
            pages_reviewed=_esc(user_pass.get("pages_reviewed", 0)),
        )

        agents = user_pass.get("agents", [])
        if agents:
            html_output += """
        <p><strong>Models:</strong> {models}</p>
""".format(
                models=_esc(", ".join(
                    "{0}={1}".format(agent.get("agent_id", "unknown"), agent.get("model", "unknown"))
                    for agent in agents
                ))
            )

        if user_pass.get("limitations"):
            html_output += "        <h3>Limits</h3>\n        <ul>\n"
            for limitation in user_pass.get("limitations", []):
                html_output += "            <li>{0}</li>\n".format(_esc(limitation))
            html_output += "        </ul>\n"

        if user_pass.get("errors"):
            html_output += "        <h3>Errors</h3>\n"
            for error in user_pass.get("errors", []):
                html_output += """
        <div class="warning">
            <div class="rule">{stage}</div>
            <p>{message}</p>
        </div>
""".format(
                    stage=_esc(error.get("stage", "stage")),
                    message=_esc(error.get("message", "Unknown error")),
                )

        html_output += "        <h3>Themes ({0})</h3>\n".format(len(user_pass.get("themes", [])))
        if user_pass.get("themes"):
            for theme in user_pass.get("themes", []):
                html_output += """
        <div class="user-pass-theme">
            <div class="rule">{category}</div>
            <p><strong>Page:</strong> {page}</p>
            <p><strong>Target:</strong> {target}</p>
            <p><strong>Issue:</strong> {issue}</p>
            <p><strong>Suggested change:</strong> {suggested_change}</p>
            <p><strong>Agents:</strong> {agents}</p>
        </div>
""".format(
                    category=_esc(theme.get("category", "general")),
                    page=_esc(theme.get("page_title") or theme.get("page_url", "Unknown page")),
                    target=_esc(theme.get("target_text", "General page flow")),
                    issue=_esc(theme.get("issue", "No issue provided")),
                    suggested_change=_esc(theme.get("suggested_change", "No suggestion provided")),
                    agents=_esc(", ".join(theme.get("agent_ids", [])) or "None"),
                )
        else:
            html_output += "        <p>None.</p>\n"

        html_output += "        <h3>Rewrite Suggestions ({0})</h3>\n".format(len(user_pass.get("rewrite_suggestions", [])))
        if user_pass.get("rewrite_suggestions"):
            for rewrite in user_pass.get("rewrite_suggestions", []):
                html_output += """
        <div class="user-pass-rewrite">
            <p><strong>Page:</strong> {page}</p>
            <p><strong>Location:</strong> {location}</p>
            <p><strong>Current:</strong> <code>{current_text}</code></p>
            <p><strong>Proposed:</strong> <code>{proposed_text}</code></p>
            <p><strong>Why:</strong> {rationale}</p>
        </div>
""".format(
                    page=_esc(rewrite.get("page_url", "Unknown")),
                    location=_esc(rewrite.get("location", "General copy")),
                    current_text=_esc(rewrite.get("current_text", "")),
                    proposed_text=_esc(rewrite.get("proposed_text", "")),
                    rationale=_esc(rewrite.get("rationale", "No rationale provided")),
                )
        else:
            html_output += "        <p>None.</p>\n"

        html_output += "    </div>\n"
        return html_output

    def _generate_json(self) -> str:
        report_data = {
            **self.results,
            "schema_version": 1,
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                **self.results.get("metadata", {}),
                "tool": "WCAG Auditor",
                "version": __version__,
            },
            "summary": self._summary(),
            "violation_types": self.results.get("violation_types", {}),
            "manual_review_types": self.results.get("manual_review_types", {}),
            "violations": self.results.get("violations", []),
            "manual_reviews": self.results.get("manual_reviews", []),
            "known_issues": self.results.get("known_issues", []),
            "warnings": self.results.get("warnings", []),
            "passed": self.results.get("passed", []),
            "pages": self.results.get("pages", []),
            "page_artifacts": self.results.get("page_artifacts", []),
            "sampling": self.results.get("sampling", {}),
            "wcag_em": self.results.get("wcag_em", {}),
            "user_pass": self.results.get("user_pass", {}),
        }
        return json.dumps(report_data, indent=2)

    def _generate_html(self) -> str:
        violations = self.results.get("violations", [])
        manual_reviews = self.results.get("manual_reviews", [])
        warnings = self.results.get("warnings", [])
        passed = self.results.get("passed", [])
        sampling = self.results.get("sampling", {})
        wcag_em = self.results.get("wcag_em", {})
        summary = self._summary()

        def _wcag_html(finding: Dict[str, Any]) -> str:
            wcag_code = finding.get("wcag")
            level = _esc(finding.get("level", "Unknown"))
            url = understanding_url(wcag_code)
            if url:
                return f'{_html_link(url, wcag_code)} (Level {level})'
            return f'{_esc(wcag_code or "Unknown")} (Level {level})'

        html_output = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WCAG Audit Report - {_esc(summary.get('base_url', 'Unknown'))}</title>
    <style>
        *, *::before, *::after {{ box-sizing: border-box; }}
        body {{
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            margin: 0;
            padding: 1.25rem;
            line-height: 1.55;
            color: #14171a;
            background: #fbfaf7;
            overflow-wrap: anywhere;
        }}
        .skip-link {{
            position: absolute;
            left: -9999px;
            top: 0;
            background: #14171a;
            color: #ffffff;
            padding: 0.5rem 0.75rem;
            text-decoration: none;
            font-weight: 600;
        }}
        .skip-link:focus {{
            left: 1rem;
            top: 1rem;
            z-index: 1000;
        }}
        a {{ color: #1d4ed8; }}
        a:focus-visible, summary:focus-visible {{
            outline: 3px solid #1d4ed8;
            outline-offset: 2px;
        }}
        header, main, footer {{ max-width: 68rem; margin: 0 auto; }}
        nav.section-nav {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
            margin: 0.75rem 0 1.25rem;
        }}
        nav.section-nav a {{
            padding: 0.25rem 0.6rem;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            background: #ffffff;
            text-decoration: none;
            font-size: 0.9rem;
        }}
        code, pre {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
        pre {{
            white-space: pre-wrap;
            word-break: break-word;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 0.75rem;
            border-radius: 4px;
        }}
        .summary, .sampling {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            padding: 1rem;
            border-radius: 6px;
            margin-bottom: 1.25rem;
        }}
        .violation {{
            border-left: 4px solid #991b1b;
            padding: 0.85rem 1rem;
            margin: 0.75rem 0;
            background: #fef2f2;
        }}
        .manual-review {{
            border-left: 4px solid #581c87;
            padding: 0.85rem 1rem;
            margin: 0.75rem 0;
            background: #faf5ff;
        }}
        .warning {{
            border-left: 4px solid #9a3412;
            padding: 0.85rem 1rem;
            margin: 0.75rem 0;
            background: #fff7ed;
        }}
        .passed {{
            border-left: 4px solid #166534;
            padding: 0.85rem 1rem;
            margin: 0.75rem 0;
            background: #f0fdf4;
        }}
        .user-pass {{
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            padding: 1rem;
            border-radius: 6px;
            margin: 1.25rem 0;
        }}
        .user-pass-theme, .user-pass-rewrite {{
            border-left: 4px solid #1e40af;
            padding: 0.75rem 1rem;
            margin: 0.75rem 0;
            background: #ffffff;
        }}
        .rule {{ font-weight: 700; }}
        .impact {{
            display: inline-block;
            padding: 0.125rem 0.45rem;
            border-radius: 3px;
            font-size: 0.8rem;
            font-weight: 700;
        }}
        .impact-critical {{ background: #991b1b; color: #ffffff; }}
        .impact-serious {{ background: #9a3412; color: #ffffff; }}
        .impact-moderate {{ background: #fef08a; color: #14171a; border: 1px solid #ca8a04; }}
        .impact-minor {{ background: #374151; color: #ffffff; }}
        .impact-unknown {{ background: #334155; color: #ffffff; }}
        .impact-truncated {{ background: #3730a3; color: #ffffff; }}
    </style>
</head>
<body>
    <a class="skip-link" href="#main-content">Skip to main content</a>
    <header>
        <h1>WCAG Audit Report</h1>
        <nav class="section-nav" aria-label="Report sections">
            <a href="#summary">Summary</a>
            <a href="#violations">Violations ({len(violations)})</a>
            <a href="#manual-reviews">Needs Manual Review ({len(manual_reviews)})</a>
            <a href="#warnings">Warnings ({len(warnings)})</a>
            <a href="#passed">Passed ({len(passed)})</a>
        </nav>
    </header>
    <main id="main-content">
    <section id="summary" class="summary">
        <h2>Summary</h2>
        <p><strong>URL:</strong> {_html_link(summary.get('base_url', 'Unknown'))}</p>
        <p><strong>Pages Audited:</strong> {summary.get('pages_audited', 0)}</p>
        <p><strong>Total Violations:</strong> {summary.get('total_violations', 0)}</p>
        <p><strong>Needs Manual Review:</strong> {summary.get('total_manual_reviews', 0)}</p>
        <p><strong>Execution:</strong> {_esc(summary.get('execution_status', 'unknown'))}</p>
        <p><strong>Evidence:</strong> {_esc(incomplete_reason(self.results) or 'No recorded execution or truncation gaps')}</p>
        <p><strong>Total Warnings:</strong> {summary.get('total_warnings', 0)}</p>
        <p><strong>Total Passed:</strong> {summary.get('total_passed', 0)}</p>
        <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </section>
    <section class="sampling">
        <h2>WCAG-EM Sampling</h2>
        <p><strong>Strategy:</strong> {_esc(sampling.get('strategy', 'Unknown'))}</p>
        <p><strong>Sampled Pages:</strong> {_esc(sampling.get('sampled_pages', 0))}</p>
        <p><strong>Unique Templates:</strong> {_esc(sampling.get('unique_templates', 0))}</p>
        <p><strong>Methodology:</strong> {_esc(wcag_em.get('methodology', 'Not provided'))}</p>
    </section>
    <section id="violations">
    <h2>Violations ({len(violations)})</h2>
"""

        for finding in violations:
            impact = _esc(finding.get("impact", "unknown"))
            page_url = finding.get("page_url", "")
            page_title = finding.get("page_title", "Page")
            page_html = f'<p><strong>Page:</strong> {_html_link(page_url, page_title)}</p>' if page_url else ''

            trunc_badge = ""
            if finding.get("truncated"):
                trunc_badge = (
                    f' <span class="impact impact-truncated">'
                    f'TRUNCATED (showing some of {_esc(finding.get("total"))})</span>'
                )

            html_output += f"""
    <div class="violation">
        <div class="rule">{_esc(finding.get('rule', 'Unknown'))} <span class="impact impact-{impact}">{impact.upper()}</span>{trunc_badge}</div>
        {page_html}
        <p><strong>Description:</strong> {_esc(finding.get('description', 'No description'))}</p>
        <p><strong>WCAG:</strong> {_wcag_html(finding)}</p>
        <p><strong>Element:</strong> <code>{_esc(finding.get('element', 'Unknown'))}</code></p>
"""
            if finding.get("selector"):
                html_output += f"        <p><strong>Selector:</strong> <code>{_esc(finding['selector'])}</code></p>\n"
            if finding.get("accessible_name"):
                html_output += (
                    f"        <p><strong>Accessible Name:</strong> "
                    f"<code>\"{_esc(finding['accessible_name'])}\"</code></p>\n"
                )
            if finding.get("role"):
                html_output += f"        <p><strong>Role:</strong> <code>{_esc(finding['role'])}</code></p>\n"
            if finding.get("bounding_box"):
                bbox = finding["bounding_box"]
                html_output += (
                    f"        <p><strong>Bounding Box:</strong> "
                    f"<code>x={bbox.get('x')}, y={bbox.get('y')}, "
                    f"w={bbox.get('width')}, h={bbox.get('height')}</code></p>\n"
                )
            if finding.get("frame_context"):
                fc = finding["frame_context"]
                html_output += f"        <p><strong>Frame Context:</strong> <code>{_esc(fc)}</code></p>\n"

            html_output += f"""
        <p><strong>Message:</strong> {_esc(finding.get('message', 'No message'))}</p>
        <p><strong>Suggestion:</strong> {_esc(finding.get('suggestion', 'No suggestion'))}</p>
"""
            if finding.get("remediation_code"):
                html_output += f"""        <pre>{_esc(finding.get('remediation_code'))}</pre>
"""
            html_output += "    </div>\n"

        html_output += f"""    </section>
    <section id="manual-reviews">
    <h2>Needs Manual Review ({len(manual_reviews)})</h2>
"""
        for finding in manual_reviews:
            page_url = finding.get("page_url", "")
            page_title = finding.get("page_title", "Page")
            page_html = f'<p><strong>Page:</strong> {_html_link(page_url, page_title)}</p>' if page_url else ''

            trunc_badge = ""
            if finding.get("truncated"):
                trunc_badge = (
                    f' <span class="impact impact-truncated">'
                    f'TRUNCATED (showing some of {_esc(finding.get("total"))})</span>'
                )

            html_output += f"""
    <div class="manual-review">
        <div class="rule">{_esc(finding.get('rule', 'Unknown'))}{trunc_badge}</div>
        {page_html}
        <p><strong>Description:</strong> {_esc(finding.get('description', 'No description'))}</p>
        <p><strong>WCAG:</strong> {_wcag_html(finding)}</p>
        <p><strong>Element:</strong> <code>{_esc(finding.get('element', 'Unknown'))}</code></p>
"""
            if finding.get("selector"):
                html_output += f"        <p><strong>Selector:</strong> <code>{_esc(finding['selector'])}</code></p>\n"
            if finding.get("accessible_name"):
                html_output += (
                    f"        <p><strong>Accessible Name:</strong> "
                    f"<code>\"{_esc(finding['accessible_name'])}\"</code></p>\n"
                )
            if finding.get("role"):
                html_output += f"        <p><strong>Role:</strong> <code>{_esc(finding['role'])}</code></p>\n"
            if finding.get("bounding_box"):
                bbox = finding["bounding_box"]
                html_output += (
                    f"        <p><strong>Bounding Box:</strong> "
                    f"<code>x={bbox.get('x')}, y={bbox.get('y')}, "
                    f"w={bbox.get('width')}, h={bbox.get('height')}</code></p>\n"
                )
            if finding.get("frame_context"):
                fc = finding["frame_context"]
                html_output += f"        <p><strong>Frame Context:</strong> <code>{_esc(fc)}</code></p>\n"

            html_output += f"""
        <p><strong>Message:</strong> {_esc(finding.get('message', 'No message'))}</p>
        <p><strong>Suggestion:</strong> {_esc(finding.get('suggestion', 'No suggestion'))}</p>
    </div>
"""

        html_output += f"""    </section>
    <section id="warnings">
    <h2>Warnings ({len(warnings)})</h2>
"""
        for warning in warnings:
            html_output += f"""
    <div class="warning">
        <div class="rule">{_esc(warning.get('rule', 'Unknown'))}</div>
        <p><strong>Message:</strong> {_esc(warning.get('message', 'No message'))}</p>
    </div>
"""

        html_output += "    </section>\n"
        html_output += self._render_html_user_pass()

        html_output += f"""    <section id="passed">
    <h2>Passed Checks ({len(passed)})</h2>
"""
        for passed_item in passed:
            html_output += f"""
    <div class="passed">
        <div class="rule">{_esc(passed_item.get('rule', 'Unknown'))}</div>
        <p><strong>Description:</strong> {_esc(passed_item.get('description', 'No description'))} - WCAG {_wcag_html(passed_item)}</p>
    </div>
"""

        html_output += "    </section>\n    </main>\n</body>\n</html>"
        return html_output

    def _generate_markdown(self) -> str:
        summary = self._summary()
        sampling = self.results.get("sampling", {})
        wcag_em = self.results.get("wcag_em", {})

        report = f"""# WCAG Audit Report

## Summary

- **URL:** {summary.get('base_url', 'Unknown')}
- **Pages Audited:** {summary.get('pages_audited', 0)}
- **Total Violations:** {summary.get('total_violations', 0)}
- **Needs Manual Review:** {summary.get('total_manual_reviews', 0)}
- **Execution:** {summary.get('execution_status', 'unknown')}
- **Evidence:** {incomplete_reason(self.results) or 'No recorded execution or truncation gaps'}
- **Total Warnings:** {summary.get('total_warnings', 0)}
- **Total Passed:** {summary.get('total_passed', 0)}
- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## WCAG-EM Evaluation Summary

- **Sampling strategy:** {sampling.get('strategy', 'Unknown')}
- **Sampled pages:** {sampling.get('sampled_pages', 0)}
- **Unique templates:** {sampling.get('unique_templates', 0)}
- **Methodology:** {wcag_em.get('methodology', 'Not provided')}

### Representative Pages

"""

        for sample in wcag_em.get("sample", []):
            report += f"- **{sample.get('page_type', 'content')}:** {sample.get('url', 'Unknown')} ({sample.get('template', 'Unknown')})\n"

        report += "\n"
        report += self._render_markdown_findings(self.results.get("violations", []), "Violations")
        report += "\n"
        report += self._render_markdown_findings(self.results.get("manual_reviews", []), "Needs Manual Review")
        report += "\n## Warnings ({})\n\n".format(len(self.results.get("warnings", [])))
        if self.results.get("warnings"):
            for warning in self.results.get("warnings", []):
                report += f"- **{warning.get('rule', 'Unknown')}:** {warning.get('message', 'No message')}\n"
        else:
            report += "None.\n"

        report += "\n"
        report += self._render_markdown_user_pass()
        report += "\n## Passed Checks ({})\n\n".format(len(self.results.get("passed", [])))
        for passed_item in self.results.get("passed", []):
            report += (
                f"- **{passed_item.get('rule', 'Unknown')}:** {passed_item.get('description', 'No description')} "
                f"(WCAG {passed_item.get('wcag', 'Unknown')})\n"
            )

        return report

    def _generate_text(self) -> str:
        summary = self._summary()
        sampling = self.results.get("sampling", {})
        wcag_em = self.results.get("wcag_em", {})

        report = f"""WCAG AUDIT REPORT
==================

URL: {summary.get('base_url', 'Unknown')}
Pages Audited: {summary.get('pages_audited', 0)}
Total Violations: {summary.get('total_violations', 0)}
Needs Manual Review: {summary.get('total_manual_reviews', 0)}
Execution: {summary.get('execution_status', 'unknown')}
Evidence: {incomplete_reason(self.results) or 'No recorded execution or truncation gaps'}
Total Warnings: {summary.get('total_warnings', 0)}
Total Passed: {summary.get('total_passed', 0)}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

WCAG-EM SAMPLING
----------------

Strategy: {sampling.get('strategy', 'Unknown')}
Sampled Pages: {sampling.get('sampled_pages', 0)}
Unique Templates: {sampling.get('unique_templates', 0)}
Methodology: {wcag_em.get('methodology', 'Not provided')}

"""
        if wcag_em.get("sample"):
            report += "Representative Pages:\n"
            for sample in wcag_em.get("sample", []):
                report += f"- {sample.get('page_type', 'content')}: {sample.get('url', 'Unknown')} ({sample.get('template', 'Unknown')})\n"
            report += "\n"

        report += self._render_text_findings(self.results.get("violations", []), "Violations")
        report += "\n"
        report += self._render_text_findings(self.results.get("manual_reviews", []), "Needs Manual Review")
        report += "\n"
        report += self._render_text_messages(self.results.get("warnings", []), "Warnings")
        report += "\n"
        report += self._render_text_user_pass()
        report += "\n"
        report += self._render_text_passed_checks(self.results.get("passed", []))
        return report

    def _generate_vpat(self) -> str:
        violations = self.results.get("violations", [])
        manual_reviews = self.results.get("manual_reviews", [])
        passed = self.results.get("passed", [])
        warnings = self.results.get("warnings", [])

        from wcag_auditor.rules.core_rules import get_core_rules
        rules = get_core_rules()

        report = f"""# Accessibility Conformance Report (VPAT® Version 2.5)

* **Name of Product/Version:** Automated WCAG Scan
* **Report Date:** {datetime.now().strftime('%Y-%m-%d')}
* **Target:** {self.results.get('base_url', 'Unknown')}
* **Evaluation Methods Used:** Playwright automated testing with representative sampling (`wcag-auditor` version {__version__})

## Applicable Standards/Guidelines

This report covers the degree of conformance for the following accessibility standard/guidelines:
- Web Content Accessibility Guidelines 2.2 Level A and AA

## Terminology

* **Supports:** The functionality of the product has at least one method that meets the criterion without known defects, or meets with equivalent facilitation.
* **Partially Supports:** Some functionality of the product does not meet the criterion.
* **Does Not Support:** The majority of product functionality does not meet the criterion.
* **Not Applicable:** The criterion is not relevant to the product.
* **Not Evaluated:** The criterion has not been fully evaluated (needs manual review or requires manual assessment).

## Table 1: Success Criteria, Level A & AA

| Criteria | Conformance Level | Remarks and Explanations |
| --- | --- | --- |
"""
        known_issues = self.results.get("known_issues", [])
        not_applicable_items = self.results.get("not_applicable", [])
        incomplete = incomplete_reason(self.results)
        # Sort criteria by numerical parts
        for wcag, info in sorted(WCAG_22_AA_CRITERIA.items(), key=lambda x: [int(c) for c in x[0].split('.')]):
            # Get findings for this criterion
            crit_violations = [f for f in violations if f.get("wcag") == wcag]
            crit_known = [f for f in known_issues if f.get("wcag") == wcag and f.get("finding_type") != "needs_review"]
            crit_reviews = [f for f in manual_reviews if f.get("wcag") == wcag]
            crit_reviews += [f for f in known_issues if f.get("wcag") == wcag and f.get("finding_type") == "needs_review"]
            crit_na = [f for f in not_applicable_items if f.get("wcag") == wcag]

            # Find rules covering this
            matching_rules = [r for r in rules if r.metadata.wcag_criterion == wcag]
            matching_rule_ids = {rule.metadata.id for rule in matching_rules}
            automated_rule_ids = {
                rule.metadata.id
                for rule in matching_rules
                if getattr(rule.metadata, "coverage_type", "automated") == "automated"
            }
            matching_passed = [f for f in passed if f.get("rule") in matching_rule_ids or f.get("wcag") == wcag]
            successful_automated_ids = {
                finding.get("rule")
                for finding in matching_passed
                if finding.get("rule") in automated_rule_ids and finding.get("status") != "not_applicable"
            }
            human_passed = [f for f in matching_passed if f.get("verdict") == "pass"]
            all_not_applicable = (
                bool(matching_passed)
                and all(f.get("status") == "not_applicable" for f in matching_passed)
            ) or (bool(crit_na) and not matching_passed)
            crashed_rule_ids = {
                warning.get("rule")
                for warning in warnings
                if warning.get("rule") in matching_rule_ids
            }

            all_crit_issues = crit_violations + crit_known
            if all_crit_issues:
                messages = list(dict.fromkeys(_md_cell(f.get("message", "")) for f in all_crit_issues))
                pages = list(dict.fromkeys(_md_cell(f.get("page_url", "general")) for f in all_crit_issues))
                pages_str = ", ".join(pages)
                known_note = " (includes baseline-suppressed issues)" if (crit_known and not crit_violations) else ""
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Partially Supports | "
                    f"Issues found{known_note}: {'; '.join(messages)} (on {pages_str}). |\n"
                )
            elif crit_reviews:
                messages = list(dict.fromkeys(_md_cell(f.get("message", "")) for f in crit_reviews))
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Not Evaluated | "
                    f"Requires manual review. Findings needing evaluation: {'; '.join(messages)}. |\n"
                )
            elif all_not_applicable and not crashed_rule_ids and not incomplete:
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Not Applicable | "
                    f"Applicable content was not present or was adjudicated not applicable. |\n"
                )
            elif human_passed and not crashed_rule_ids and not incomplete:
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Supports | "
                    f"Verified through manual review adjudication. |\n"
                )
            elif successful_automated_ids and not crashed_rule_ids and not incomplete:
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Supports | "
                    f"Supports (automated checks only). No violations detected. |\n"
                )
            elif matching_rules and not automated_rule_ids and matching_passed and not crashed_rule_ids:
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Not Evaluated | "
                    f"Heuristic scan detected no obvious indicators; manual evaluation is required. |\n"
                )
            elif matching_rules:
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Not Evaluated | "
                    f"No successful automated check was recorded. |\n"
                )
            else:
                report += (
                    f"| {wcag} {info['name']} (Level {info['level']}) | Not Evaluated | "
                    f"Requires manual assessment (not covered by automated checks). |\n"
                )

        return report

    def _generate_sarif(self) -> str:
        violations = self.results.get("violations", [])
        manual_reviews = self.results.get("manual_reviews", [])

        rules_map: Dict[str, Dict[str, Any]] = {}
        for rule in violations + manual_reviews:
            rule_id = rule.get("rule", "Unknown")
            if rule_id not in rules_map:
                help_url = understanding_url(rule.get("wcag"))
                rule_entry: Dict[str, Any] = {
                    "id": rule_id,
                    "name": rule_id,
                    "shortDescription": {
                        "text": rule.get("description", "No description provided")
                    },
                }
                if help_url:
                    rule_entry["helpUri"] = help_url
                rules_map[rule_id] = rule_entry

        results_list = []
        for finding in violations + manual_reviews:
            rule_id = finding.get("rule", "Unknown")
            is_manual = finding.get("finding_type") == "needs_review"
            message = finding.get("message", "No message")
            if is_manual:
                message = f"[Needs Review] {message}"

            if is_manual:
                level = "note"
                kind = "review"
            else:
                kind = "fail"
                impact = finding.get("impact", "moderate")
                if impact in ["minor", "moderate"]:
                    level = "warning"
                else:
                    level = "error"

            region: Dict[str, Any] = {}
            if finding.get("element"):
                region["snippet"] = {
                    "text": finding["element"]
                }

            result_item: Dict[str, Any] = {
                "ruleId": rule_id,
                "kind": kind,
                "message": {
                    "text": message
                },
                "level": level,
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {
                                "uri": finding.get("page_url", self.results.get("base_url", ""))
                            },
                            "region": region
                        }
                    }
                ]
            }
            if finding.get("fingerprint"):
                result_item["partialFingerprints"] = {
                    "wcagAuditorFingerprint": finding["fingerprint"]
                }
            results_list.append(result_item)

        sarif_data = {
            "$schema": "https://schemastore.azurewebsites.net/schemas/json/sarif-2.1.0-rtm.5.json",
            "version": "2.1.0",
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "WCAG Auditor",
                            "version": __version__,
                            "rules": list(rules_map.values())
                        }
                    },
                    "results": results_list
                }
            ]
        }
        return json.dumps(sarif_data, indent=2)


def render_executive_markdown(data: Dict[str, Any], url: str, raw_report_name: str) -> str:
    """Assemble the executive report markdown from structured data."""
    sc = data.get("scorecard", {})
    lines = [
        "# WCAG Compliance Executive Report",
        "",
        "**Site:** {0}".format(url),
        "**Date:** {0}".format(time.strftime("%Y-%m-%d %H:%M")),
        "**Pages Audited:** {0}".format(sc.get("pages_audited", 0)),
        "**Risk Assessment:** {0}".format(data.get("risk_assessment", "unknown").upper()),
        "",
    ]

    summary = data.get("executive_summary", "")
    if summary:
        lines.append("## Executive Summary")
        lines.append("")
        lines.append(summary)
        lines.append("")

    lines.append("## Compliance Scorecard")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|--------|-------|")
    lines.append("| Pages Audited | {0} |".format(sc.get("pages_audited", 0)))
    lines.append("| Total Violations | {0} |".format(sc.get("total_violations", 0)))
    lines.append("| Unique Rules Violated | {0} |".format(sc.get("unique_rules_violated", 0)))
    lines.append("| Critical Issues | {0} |".format(sc.get("critical_count", 0)))
    lines.append("| Serious Issues | {0} |".format(sc.get("serious_count", 0)))
    lines.append("| Moderate Issues | {0} |".format(sc.get("moderate_count", 0)))
    lines.append("| WCAG Level A Failures | {0} |".format(sc.get("level_a_failures", 0)))
    lines.append("| WCAG Level AA Failures | {0} |".format(sc.get("level_aa_failures", 0)))
    lines.append("| Passed Checks | {0} |".format(sc.get("total_passed", 0)))
    lines.append("| Needs Manual Review | {0} |".format(sc.get("total_manual_reviews", 0)))
    lines.append("")

    priority_actions = data.get("priority_actions", [])
    if priority_actions:
        lines.append("## Priority Action Plan")
        lines.append("")
        icons = {"P1": "\U0001f534", "P2": "\U0001f7e1", "P3": "\U0001f7e2"}
        for action in priority_actions:
            if not isinstance(action, dict):
                continue
            priority = str(action.get("priority", "P3"))
            icon = icons.get(priority, "\u26aa")
            rule = action.get("rule", "unknown")
            lines.append("### {0} {1}: {2}".format(icon, priority, rule))
            lines.append("")
            what_text = action.get("what", "")
            if what_text:
                lines.append("**What:** {0}".format(what_text))
                lines.append("")
            why_text = action.get("why", "")
            if why_text:
                lines.append("**Why:** {0}".format(why_text))
                lines.append("")
            fix_text = action.get("fix", "")
            if fix_text:
                lines.append("**Fix:**")
                lines.append("")
                lines.append(fix_text)
                lines.append("")

    quick_wins = data.get("quick_wins", [])
    if quick_wins:
        lines.append("## Quick Wins")
        lines.append("")
        for win in quick_wins:
            if isinstance(win, str) and win.strip():
                lines.append("- {0}".format(win.strip()))
        lines.append("")

    insights = data.get("synthetic_reviewer_insights", [])
    if insights:
        lines.append("## Synthetic Reviewer Insights")
        lines.append("")
        lines.append(
            "*These findings come from simulated screen-reader and cognitive-load reviewers "
            "examining representative pages.*"
        )
        lines.append("")
        for insight in insights:
            if not isinstance(insight, dict):
                continue
            agents = ", ".join(insight.get("agent_ids", []))
            confidence = insight.get("confidence", 0.0)
            lines.append("### {0}".format(insight.get("target_text", "General")))
            lines.append("")
            lines.append("- **Category:** {0}".format(insight.get("category", "general")))
            lines.append("- **Reviewers:** {0}".format(agents))
            lines.append("- **Confidence:** {0:.0%}".format(confidence))
            issue = insight.get("issue", "")
            if issue:
                lines.append("- **Issue:** {0}".format(issue))
            change = insight.get("suggested_change", "")
            if change:
                lines.append("- **Suggested Change:** {0}".format(change))
            page = insight.get("page_url", "")
            if page:
                lines.append("- **Page:** {0}".format(page))
            lines.append("")

    rewrites = data.get("rewrite_suggestions", [])
    if rewrites:
        lines.append("## Recommended Copy Changes")
        lines.append("")
        lines.append("*These suggestions come from a semantic and inclusive copywriter review.*")
        lines.append("")
        lines.append("| Location | Current Text | Proposed Text | Rationale |")
        lines.append("|----------|-------------|---------------|-----------|")
        for rewrite in rewrites:
            if not isinstance(rewrite, dict):
                continue
            location = _md_cell(rewrite.get("location", ""))
            current = _md_cell(rewrite.get("current_text", ""))
            proposed = _md_cell(rewrite.get("proposed_text", ""))
            rationale = _md_cell(rewrite.get("rationale", ""))
            lines.append("| {0} | {1} | {2} | {3} |".format(location, current, proposed, rationale))
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("*This report was generated by wcag-auditor with AI analysis via OpenRouter.*")
    lines.append("*Raw findings: {0}*".format(raw_report_name))
    lines.append("")

    return "\n".join(lines)
