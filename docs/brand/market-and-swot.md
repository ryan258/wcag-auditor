# Market position and SWOT

**Finding Relay · 12 November 2026**

## Recommended position

**A command-line accessibility auditor for websites.** Finding Relay helps developers and site maintainers run scoped WCAG 2.2 checks, see where findings came from, and hand unresolved items to a human reviewer. Operators can keep a versioned JSON report, record review decisions in a CSV checklist, merge them, and render an updated report from the saved evidence. The standard workflow runs locally with Playwright and needs no AI account. [Project README](../../README.md) · [CLI implementation](../../wcag_auditor/cli.py)

The best initial audience is an independent developer or small-site maintainer comfortable with a terminal who needs a repeatable review before release or after a site change. A secondary audience is a QA or accessibility practitioner who wants a scoped first pass with evidence they can take into a broader evaluation. Someone who needs a visual walkthrough of one page, a guided full assessment, or managed monitoring across a portfolio has viable alternatives below. Audience fit is a hypothesis based on the workflow.

Lead with the review handoff. Show the same issue through three steps: a finding tied to a page and criterion, a review decision with a note, and an updated report. Show the scope and execution state alongside the result. That sequence is a specific way to demonstrate value without relying on scan counts. [Audit engine](../../wcag_auditor/auditor.py) · [Review and render commands](../../wcag_auditor/cli.py)

## Demand and market context

WebAIM found automatically detectable WCAG 2 failures on **95.9% of home pages** in its February 2026 sample of one million sites. Low text contrast, missing image alternative text, and missing form labels were among the most common findings. This is evidence of recurring, detectable barriers on sampled home pages. Adoption, willingness to pay, and the addressable audience for this project remain unknown. [2026 WebAIM Million](https://webaim.org/projects/million/)

W3C recommends evaluating accessibility throughout development and using knowledgeable human evaluation. WCAG-EM describes a broader process that includes defining scope, selecting a representative sample, evaluating it, and reporting findings. W3C also recommends involving people with disabilities to learn how barriers affect actual use. The product fits into that process as a way to collect evidence and prepare review work. [W3C evaluating web accessibility](https://www.w3.org/WAI/test-evaluate/) · [WCAG-EM overview](https://www.w3.org/WAI/test-evaluate/conformance/wcag-em/) · [Involving users in evaluation](https://www.w3.org/WAI/test-evaluate/involving-users/)

## Competitive landscape

The capabilities column reflects the tools’ own documentation. The role column describes how a prospective operator might choose among them.

| Alternative | Documented capabilities | Role in the evaluation workflow |
| --- | --- | --- |
| **Pa11y CI** | Tests URL lists, sitemaps, and local HTML. Offers configurable runners, page actions, thresholds, and JSON output. [Pa11y CI](https://github.com/pa11y/pa11y-ci) | Closest open-source comparison for terminal automation. Demonstrate Finding Relay’s linked-page crawl, review checklist round trip, and readable report together. |
| **axe-core and Axe DevTools** | axe-core returns violations, passes, incomplete results for human review, and inapplicable rules. The DevTools CLI generates reports from URL or workflow scans. The browser extension offers guided tests. [axe-core API](https://github.com/dequelabs/axe-core/blob/develop/doc/API.md#results-object) · [Axe CLI](https://docs.deque.com/devtools-for-web/4/en/cli-home/) · [Guided tests](https://docs.deque.com/devtools-for-web/4/en/devtools-igt/) | Strong options for embedding an engine, scripting page states, and guiding browser-based review. Review flags, saved reports, and AI guidance already exist in this category. |
| **WAVE by WebAIM** | Web tool and browser extensions present findings in context and support human evaluation. APIs and a standalone engine support multi-page test data collection. [WAVE tools](https://wave.webaim.org/) | Useful when a reviewer wants to inspect a page visually. Finding Relay’s demonstration should start with a site scope and show how the resulting evidence moves into review. |
| **Google Lighthouse** | Open-source page-quality audits span accessibility, performance, and SEO. Manual checks sit outside the weighted accessibility score. DevTools, CLI, and Lighthouse CI are available. [Lighthouse overview](https://developer.chrome.com/docs/lighthouse/overview) · [Accessibility scoring](https://developer.chrome.com/docs/lighthouse/accessibility/scoring) | Familiar quick check for a page. A Finding Relay example can show the usefulness of explicit unresolved items and where to investigate them. |
| **Accessibility Insights for Web** | FastPass combines axe-core checks, assisted keyboard testing, and review items. Assessment provides automated, assisted, and manual steps for WCAG 2.2 AA and supports sharing results. [FastPass](https://accessibilityinsights.io/docs/web/getstarted/fastpass/) · [Assessment](https://accessibilityinsights.io/docs/web/getstarted/assessment/) | Good companion for working through human checks in a browser. Finding Relay’s exported checklist covers the review items the run discovered. |
| **Axe Auditor and BrowserStack Accessibility** | Axe Auditor provides guided checkpoints for manual testing and records results and evidence. BrowserStack documents workflow scans, assisted tests, a reporting dashboard, and consolidated exports. [Axe Auditor manual testing](https://docs.deque.com/auditor/2.33/en/manual-testing/) · [BrowserStack dashboard](https://www.browserstack.com/docs/accessibility/accessibility-testing-dashboard/overview) | Established options when someone needs guided assessments or shared reporting across tools and runs. The initial audience for Finding Relay can work with local files and an existing review process. |

## SWOT

### Strengths

- **A usable path from crawl to human decision.** Scoped Playwright crawling, findings with page provenance, saved JSON, and a review export and merge give a maintainer a way to resume the work and see what still needs judgment. The workflow is the strongest demonstration of the product. [Project README](../../README.md) · [Audit engine](../../wcag_auditor/auditor.py) · [CLI implementation](../../wcag_auditor/cli.py)
- **Explicit handling of incomplete evidence.** A run with failed or partial execution, rule crashes, or truncated evidence cannot count as a successful CI gate or replace a baseline. Reports can still preserve the evidence collected for diagnosis. [Completeness checks](../../wcag_auditor/report_model.py) · [CLI implementation](../../wcag_auditor/cli.py)
- **Local operation and reusable outputs.** The MIT-licensed command runs on the operator’s machine. HTML and Markdown support sharing, while JSON and SARIF support further processing. The OpenRouter-backed pass is opt-in. [MIT license](../../LICENSE) · [CLI implementation](../../wcag_auditor/cli.py)

### Weaknesses

- **Coverage and workflow limits need to be visible.** Some criteria are manual-only, and some rules flag possible issues for human judgment. Results reflect the scoped crawl, visited page states, and checks implemented. The repository’s keyboard documentation describes handler detection as advisory without interaction evidence. [Coverage matrix](../coverage.md) · [Project README](../../README.md)
- **Alpha status and setup friction.** Version 0.1.0 is classified as Alpha, and first use requires a Python environment and a Playwright Chromium install. The evidence here comes from source inspection. Installation success across target environments, reporting usability, and repeat usage are open questions. [Version](../../wcag_auditor/__init__.py) · [Package metadata](../../pyproject.toml) · [Installation](../../README.md#installation)
- **Some current wording sets the wrong expectation.** The README and CLI use “compliance” in descriptions, and the draft ACR can show “Supports” based on successful automated checks with a qualification in the remarks. Marketing should use evidence language and describe that export as a draft for qualified review. [Project README](../../README.md) · [CLI implementation](../../wcag_auditor/cli.py) · [ACR draft generation](../../wcag_auditor/reporter.py) · [ITI VPAT guidance](https://www.itic.org/policy/accessibility/vpat)

### Opportunities

- **Make small-site repeat reviews the first use case.** A starter example can teach someone to limit a crawl, prioritize an observed issue, and send a reviewer a focused checklist. Recurring detectable barriers and W3C’s guidance to evaluate during development support the use case. Interest in this particular workflow needs validation with maintainers. [2026 WebAIM Million](https://webaim.org/projects/million/) · [W3C evaluating web accessibility](https://www.w3.org/WAI/test-evaluate/)
- **Make evidence useful to the next person.** A controlled sample report and a worked manual-review item can give a developer, reviewer, or content editor a shared reference. Use the existing JSON, CSV, and HTML handoff for the first demonstration. [Review and render commands](../../wcag_auditor/cli.py)
- **Use AI for a bounded editorial task.** The optional pass can suggest clearer headings, link labels, and instructions from sampled page artifacts. Demonstrate this in a separate example that identifies the model-generated suggestions and the human decision about which edits to accept. [Reviewer prompts](../../wcag_auditor/user_pass/agents.py) · [User-pass runner](../../wcag_auditor/user_pass/runner.py)

### Threats

- **Existing tools cover much of the workflow.** Pa11y CI and Axe DevTools already serve terminal workflows, while Accessibility Insights and Axe Auditor offer structured human review. The distinct value to validate is whether operators can carry a finding from a scoped crawl through review with less effort in this project. [Pa11y CI](https://github.com/pa11y/pa11y-ci) · [Axe CLI](https://docs.deque.com/devtools-for-web/4/en/cli-home/) · [Accessibility Insights Assessment](https://accessibilityinsights.io/docs/web/getstarted/assessment/) · [Axe Auditor](https://www.deque.com/axe/auditor/)
- **Name discovery still needs context.** A separate accessibility extension uses the former working name **WCAG Auditor**, and another GitHub project uses the `wcag-auditor` slug. The kit adopts **Finding Relay** as the product name. Other software uses **Relay** on its own, so introduce the full name with the web accessibility audit CLI descriptor and a direct project link. [Chrome Web Store listing](https://chromewebstore.google.com/detail/wcag-auditor/pecofigcikdijlmjkkgcamlkpimbfmck) · [Other GitHub project](https://github.com/petro-nazarenko/wcag-auditor) · [Naming decision and conflict screen](naming-and-conflicts.md)
- **Readers may act on an overbroad report interpretation.** An empty finding list, passing threshold, representative sample, or draft ACR may be read as site-wide conformance if the scope is omitted. Pair any result with pages audited, execution state, unresolved review, and the next human check. [Project README](../../README.md) · [WCAG 2.2 conformance requirements](https://www.w3.org/TR/WCAG22/#conformance) · [W3C evaluating web accessibility](https://www.w3.org/WAI/test-evaluate/)
- **An opt-in provider can affect trust on private pages.** The synthetic pass sends selected page artifacts, including excerpts and labels, to OpenRouter. Keep the standard crawl and external pass clear in the command examples and describe what is sent when the optional feature is enabled. [Page artifact collection](../../wcag_auditor/auditor.py) · [Synthetic prompt inputs](../../wcag_auditor/user_pass/agents.py) · [OpenRouter client](../../wcag_auditor/user_pass/client.py)

## Priorities for marketing and validation

| Priority | Action | What to verify |
| --- | --- | --- |
| **First** | Build the first walkthrough around a controlled sample. Include one detected issue, one unresolved human-review item, and the scope and execution state. Show the same review item after merging the decision into saved JSON. | A reader can identify what was checked, what the tool detected, and what a human still needs to decide. |
| **Before public promotion** | Use Finding Relay with the CLI descriptor and a direct repository link. Complete name clearance and align public copy, package copy, and draft report terminology with the revision being shared. | Someone can find this project from the full name, identify the current command, and explain what the tool does. |
| **Then** | Observe a site maintainer and an accessibility practitioner completing the walkthrough. Keep the CLI and local files as the starting workflow. | Record setup friction, successful first runs, time to the first actionable finding, and whether each person can save, resume, and complete the review handoff. |

This is a point-in-time strategy based on the project source and first-party product documentation. Comparative accuracy, benchmark performance, adoption, trademark clearance, and formal accessibility acceptance remain unverified.
