# Voice and messaging

Finding Relay · Verbal identity · 12 November 2026

## Positioning

**Find the issue. See the evidence.**

**Category line** — Local, open-source web accessibility auditing.

**One sentence** — Finding Relay is an open-source command-line tool that runs browser-based checks on selected web pages, reports what it finds, and flags findings that need human review.

**Positioning statement** — For developers and QA teams that need to turn accessibility scan results into work they can track, Finding Relay is a local auditing CLI that takes a scoped browser scan through findings, manual review, and export. Saved evidence lets a second person see what was observed and what remains to be checked.

**When space is tight** — Open-source accessibility auditing CLI.

Use the headline once per surface, paired with the category line or one-sentence explanation. Put the tool's name in the title, first heading, or visible lockup. Follow with one action such as **Run your first audit** or **Read the quickstart**.

For short introductions, use **Finding Relay, the web accessibility audit CLI**. The full name is useful in speech and search because “Relay” already appears in other software names. [Naming decision and conflict screen](naming-and-conflicts.md)

## Message hierarchy

| Priority | Message | What to show |
| --- | --- | --- |
| First | Run an accessibility check from your terminal. | A short command and the resulting report. |
| Second | See where the tool found an issue and what to try next. | A labeled example with the page, criterion, finding, and suggested change. Show an element or selector when captured. |
| Third | See what needs a person's judgment. | A visible **Needs Manual Review** item and an example review note or decision. |
| Fourth | Save the evidence for a teammate or a later run. | A JSON snapshot, a review CSV, and an HTML or Markdown report. For QA, show an explicit impact threshold and a known-issue baseline. |
| Detailed docs | Optional AI-assisted review can surface likely usability and copy issues. | Name the **Synthetic User Pass**, identify OpenRouter, describe the page artifacts sent, and label its output as suggestions. |

The order can change with the reader's task. Keep the main claim and one example together, especially when a post or card will travel on its own.

## Audience and proof

| Reader | Their next job | Copy to use | Useful proof |
| --- | --- | --- | --- |
| Developer | Reproduce and fix a finding in a component. | “See which page triggered the check, find the affected element when available, and start from a suggested change.” | One annotated finding and a runnable command. |
| QA or release engineer | Repeat checks across a known scope and handle existing findings. | “Set a page limit and impact threshold. Use a baseline for known findings and keep incomplete runs visible.” | A saved report and a concise explanation of the configured threshold. |
| Accessibility practitioner | Inspect the rule's scope and record a review decision. | “Export flagged items, add reviewer notes and verdicts, and merge the review into the saved audit.” | Coverage matrix and an example checklist row with page and criterion. |
| Agency or client-facing team | Hand off findings and the limits of the review. | “Share the pages checked, the findings, and the work still open for review.” | An anonymized report with scope and next actions, plus an editable checklist. |

## Voice

- **Direct.** Start with the finding or the next action. Write “Open the HTML report and review the flagged items.”
- **Specific.** Give the reader a page, element, status, or command they can use. Write “The email input on `/contact` has no label.”
- **Calm.** Describe impact and recovery plainly. Write “The audit is incomplete. Check the saved report for pages or rules that could not be evaluated.”
- **Careful about evidence.** Name how each observation was made. Write “This check found no issues on the pages tested” or “Review the error message with a screen reader.”
- **Respectful.** Describe the barrier and the task. Write “People who use a screen reader need a programmatic label to identify this field.” Use the language a person or community uses for itself when known.

Use sentence case for interface text, action-first links, and code formatting for commands, filenames, selectors, and flags. Expand **Web Content Accessibility Guidelines (WCAG)** on first use in broad-audience materials. Introduce **continuous integration (CI)** in mixed-audience copy. Use the full names Perceivable, Operable, Understandable, and Robust before the acronym **POUR**. Write “success criterion” for one criterion and “success criteria” for several.

## Names and labels

| Term | Use |
| --- | --- |
| **Finding Relay** | Product name in prose and display. Write it as two words in title case. Say “Finding Relay” in spoken introductions. |
| `wcag-auditor` | Current command, Python package, and repository identifier. Keep the hyphen and lowercase in commands and links. |
| **Web Content Accessibility Guidelines (WCAG) 2.2** | Name of the standard. Put it next to coverage or findings where the relationship matters. Use the product's own mark in visual materials. |
| **Audit** | A run against a defined page scope with available checks. Pair with “automated,” “browser-based,” or the tested scope when the context could imply a formal assessment. |
| **Finding** | An observed result that merits attention. In product UI, preserve exact report categories such as **Violations** and **Needs Manual Review** when referring to those sections. |
| **Evidence** | Captured observations and run context, such as the page URL, rule, selector when available, and execution status. Use “illustrative example” for hand-authored examples. |
| **Needs Manual Review** | Report label for a flagged item that requires human judgment. In prose, use “manual review.” |
| **Passed check** | A check ran and recorded a pass within its own scope. State the check and scope if the wording could be read as a page-level verdict. |
| **Known issue** | A finding matched to a baseline. In detailed copy, explain that it was suppressed in the active findings for that run. |
| **Incomplete audit** | Execution or retained evidence was insufficient. Keep this state prominent and provide the next recovery action. |
| **Synthetic User Pass** | Exact feature name for the optional OpenRouter-backed analysis enabled by `--user-pass`. Introduce it as “optional AI-assisted review.” |
| **VPAT® 2.5 draft** | An export based on the tool's available evidence and known gaps. Introduce it in evaluator-facing materials where a person will review the resulting report. |

## Claims matrix

| Subject | Copy to use | Scope or proof to carry with it |
| --- | --- | --- |
| Local and open source | “Run Finding Relay locally from your terminal. The project is MIT licensed.” | Local describes where the scanner runs. The browser visits target pages. The optional AI-assisted review sends selected page artifacts to OpenRouter. [License](../../LICENSE) · [Implementation boundaries](../architecture/boundaries.md) |
| WCAG 2.2 | “Run checks mapped to selected WCAG 2.2 Level A and AA success criteria.” | The matrix documents automated, heuristic, needs-review, and manual-only areas. A rule pass covers the tested behavior and page. A conformance statement requires broader evaluation. [Coverage matrix](../coverage.md) · [Evidence guidance](../../README.md#evidence-ci-and-saved-reports) |
| Scope | “Set a crawl depth and page limit, or check a single URL.” | Describe the run's actual scope and any incomplete results. Use “sampled pages” in site summaries where applicable. [CLI commands](../../wcag_auditor/cli.py) · [Crawl and sampling](../../wcag_auditor/auditor.py) |
| Evidence and remediation | “See the affected page and a suggested change. Many findings include a selector and other element details.” | Evidence fields vary by rule and available element context. A suggested change needs implementation and retesting. [Finding enrichment](../../wcag_auditor/auditor.py) · [Report formats](../../wcag_auditor/reporter.py) |
| Manual review | “Export flagged items to a checklist, record verdicts and notes, and merge them into the saved audit.” | The checklist starts with flagged findings from that run. Other criteria, pages, and states can require independent assessment. [Review commands](../../wcag_auditor/cli.py) |
| CI and baselines | “Apply a severity threshold in CI and track existing findings with a baseline.” | Name the configured threshold and the run's scope. An incomplete audit produces a separate outcome. A successful run means the configured checks completed within the configured gate. [Exit and baseline semantics](../../README.md#evidence-ci-and-saved-reports) |
| Exports | “Save results as JSON, HTML, Markdown, text, SARIF, or a VPAT 2.5 draft.” | Show one verified example for the audience's format. A format's availability alone establishes export support. Confirm a specific consumer's interoperability before promising an integration. [Report generation](../../wcag_auditor/reporter.py) |
| Optional AI-assisted review | “Enable the Synthetic User Pass to send selected page artifacts to OpenRouter for suggestions about semantics, clarity, and copy.” | Treat suggestions as inputs to a human review. Describe lived experience using consented evidence from real participants. Keep the opt-in behavior visible where the feature is described. [Review inputs](../../wcag_auditor/user_pass/agents.py) · [Reviewer workflow](../../wcag_auditor/user_pass/runner.py) |
| Maturity | “The project is in alpha.” | Confirm the current version and which changes have shipped before announcing release availability. [Package metadata](../../pyproject.toml) · [Changelog](../../CHANGELOG.md) |

Words such as “certified,” “guaranteed,” “complete coverage,” “privacy-first,” and “best” need independent evidence for the exact claim. Use concrete descriptions of the workflow and its scope in public copy.

## Copy patterns

| Situation | Example |
| --- | --- |
| Finding | **Form input missing label.** Add a visible label and associate it with the email field. |
| Manual review | **Needs Manual Review.** Tab to the Send button and check whether the sticky footer fully hides it. |
| No findings in the completed scope | **No violations detected on the pages tested.** Review the coverage and any items marked Needs Manual Review. |
| Partial run | **Audit incomplete.** Open the saved report to see which pages or rules could not be evaluated. |
| Baseline match | **Known issue.** This finding matched the baseline and was excluded from the active CI threshold. |
| Main action | **Read the quickstart**, **View the sample report**, **Export review checklist**, **Open the saved report**. |
| Example disclosure | **Illustrative finding.** This example uses a fictional contact form. |

For any new message, check the product name, the reader's next action, and the source of the claim. Update examples after changing a command, default, report label, release status, or coverage claim.
