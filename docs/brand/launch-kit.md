# Launch and marketing kit

Finding Relay · Copy and rollout materials · 12 November 2026

Use this copy with the version or revision you intend to share. It describes capabilities in the working project. The package metadata identifies an alpha, and the changelog records several workflows under **Unreleased**. Confirm that the public revision, quickstart, and sample show the same behavior before an announcement. [Package metadata](../../pyproject.toml) · [Changelog](../../CHANGELOG.md) · [Voice and messaging](voice-and-messaging.md)

Use **Finding Relay** in public-facing copy and keep the current `wcag-auditor` repository link and command where the reader needs them. Pair the name with “the web accessibility audit CLI” on first mention where space is tight. [Naming decision and conflict screen](naming-and-conflicts.md)

## Landing page

**Page title** — Finding Relay | Open-source web accessibility auditing

**Meta description** — Run browser-based accessibility checks from your terminal. See findings, flag what needs manual review, and save reports you can share.

**Hero**

> # Find the issue. See the evidence.
>
> Finding Relay is a local, open-source command-line tool for web accessibility checks. Scan selected pages, see what the tool observed, and know which findings need manual review.
>
> **Run your first audit** · **See an example finding**

Link these calls to action to the quickstart and example sections on this page. Put the project name and repository link in the page header.

### What you can do

**Check the pages that matter**

Start with a single URL or crawl a set of pages. Set a page limit, depth, and scope, then see how many pages the tool checked.

**Give each finding a starting point**

Read the page, the mapped WCAG criterion, and the suggested change. When element details are available, use them to find the relevant control in your code.

**Keep track of what needs review**

Export flagged items to a checklist, record your verdicts and notes, and merge them into a saved audit.

**Share the evidence**

Keep a JSON snapshot or render an HTML or Markdown report. Use impact thresholds and a known-issue baseline if you run the checks in continuous integration.

### Example finding

**Illustrative finding from a fictional contact form.**

| Evidence | Example |
| --- | --- |
| Page | `/contact` |
| Finding | Form input missing label |
| Element | `input#email` |
| WCAG 2.2 success criterion | 3.3.2 Labels or Instructions |
| Impact | Serious |
| Suggested change | Add a visible label and associate it with the field. |

**Needs Manual Review** — Tab to the Send button and check whether the sticky footer fully hides it.

### Quickstart

From your local checkout, install the dependencies and Playwright's Chromium browser. Replace the example URL with a site you can test.

```bash
uv sync
uv run playwright install chromium
./run.sh audit https://example.com --max-pages 5 --format html --output audit.html
```

Open `audit.html` and read the audited scope, findings, and manual review items. The quickstart also covers one-page checks and saved reports. [Project quickstart](https://github.com/ryan258/wcag-auditor)

### FAQ

**What does it check?**

It runs browser-based checks mapped to selected Web Content Accessibility Guidelines (WCAG) 2.2 Level A and AA success criteria. A broader conformance assessment requires human evaluation of criteria and page states beyond the automated checks. [Coverage matrix](../coverage.md)

**Where does it run?**

The scanner runs from your terminal and uses Chromium to visit the target pages. It writes audit files locally.

**What does the optional AI-assisted review do?**

The Synthetic User Pass sends selected page artifacts to OpenRouter to generate suggestions about semantics, clarity, and copy. Enable it explicitly with `--user-pass` and your own provider configuration. Treat its output as suggestions for human review.

**How can I use the results?**

Start with the findings your team can reproduce. Share the report and record decisions on flagged items. Use the coverage matrix and scope details when planning further assessment.

**How is it licensed?**

Finding Relay is open source under the MIT License. [Source and license](https://github.com/ryan258/wcag-auditor)

## Repository and package

**GitHub About** and **package short description**

> Open-source CLI for browser-based web accessibility checks, manual review, and evidence reports.

**README opening**

> Finding Relay is a local, open-source CLI for web accessibility auditing. It runs Chromium checks on selected pages, maps findings to WCAG 2.2 success criteria, and flags findings that need manual review.
>
> Set a crawl scope, save a report, and use the evidence to plan fixes and further evaluation. The coverage matrix explains which areas have automated checks and which require human assessment.

**Repository topics** — `accessibility`, `wcag`, `a11y`, `python`, `playwright`, `cli`.

**Usage line for links and buttons** — Read the quickstart.

## Announcement and outreach

### Short social post

> Find the issue. See the evidence. Finding Relay is an open-source CLI for browser-based web accessibility checks. See what the scan found, what needs manual review, and what to fix next. https://github.com/ryan258/wcag-auditor

### Developer community post

> When an accessibility check flags a form field, the next step is finding the field and reproducing the issue. Finding Relay is a local CLI that records the page, the WCAG rule, and element details when available. Findings come with suggested changes and a separate list of items for human review.
>
> Start with one URL or set the crawl scope. Save an HTML report for a teammate or keep the audit as JSON to add manual review verdicts later.
>
> If you try it on a page you can test, I’d like to know which finding helped you act or where the report left you looking for more evidence.
>
> [Quickstart and source](https://github.com/ryan258/wcag-auditor)

### Email to a practitioner or developer

**Subject** — A small accessibility audit you can run locally

> Hi,
>
> I’m sharing Finding Relay, an open-source command-line tool for checking selected web pages against available WCAG 2.2 rules. It saves findings, shows what needs manual review, and lets you record review decisions in a checklist.
>
> If you have a page you can test, I’d value one observation. Could you tell from the report which issue to check or fix first?
>
> [Quickstart and source on GitHub](https://github.com/ryan258/wcag-auditor)
>
> Thanks,
>
> Ryan

### Release description

**Title** — Finding Relay · scoped checks, review, and reports

> Run browser-based accessibility checks against a single page or a scoped crawl. Review findings and suggested changes, export the items that need human judgment, and save the results for later.
>
> Start with the quickstart, then read the coverage matrix to see which criteria the available rules address. This is an alpha release. Feedback on reproducible findings, incomplete runs, and the manual review workflow is welcome.

Use the changelog for revision-specific changes. Include the exact version, relevant setup steps, and any known limitations of that release at the top of the announcement.

### Press and partner one-sheet

**Finding Relay**

**Find the issue. See the evidence.**

Local, open-source web accessibility auditing.

Finding Relay helps developers, QA teams, and accessibility practitioners inspect findings from browser-based checks and carry them into a review. It crawls a defined set of pages with Playwright and Chromium, maps findings to selected WCAG 2.2 success criteria, and records page and element context where available.

**What to show**

- A scoped scan with the audited pages visible.
- A form label finding with the page, criterion, and suggested change.
- A **Needs Manual Review** item and the checklist used to record the outcome.
- An HTML report for sharing and a JSON snapshot for later work.

**Scope of the evidence**

Findings reflect the pages, states, and available rules tested in the run. Further human evaluation is required for a conformance statement. An optional AI-assisted review offers suggestions using selected page artifacts sent to OpenRouter.

**Project facts** — Python command-line tool · Playwright/Chromium · MIT license · Alpha.

**Source, quickstart, and project contact** — Use the repository and its issue tracker for project questions and reproducible feedback. [GitHub repository](https://github.com/ryan258/wcag-auditor)

## Demo and presentation

Use the same fictional contact form across the landing page, still graphics, and demo. Use visible text for status and include the short category line on graphics shown away from the project. For an image whose copy is repeated in the surrounding post, treat the image as decorative. For an image that carries the finding, use alt text such as “Example accessibility finding on the contact page. The email input has no label and is flagged under WCAG 2.2 criterion 3.3.2.”

### 45-second demo

| Time | On screen | Voice or caption |
| --- | --- | --- |
| 0–6 s | Wordmark and headline | “Find the issue. See the evidence. Finding Relay runs browser-based accessibility checks from your terminal.” |
| 6–16 s | Type a scoped audit command for the demo site. Leave the entire command readable. | “Start with one URL and set how many pages to check.” |
| 16–28 s | Open the labeled example report and highlight the contact form finding. | “The report shows the page, the missing label, and a suggested change.” |
| 28–38 s | Show a distinct **Needs Manual Review** row and the checklist field for notes. | “Items that need human judgment stay visible. Record what you checked and what you found.” |
| 38–45 s | Show the repository link and action. | “Read the quickstart and run your first audit.” |

Use captions for the whole demo. Publish a short transcript with the command and explain any state that only appears visually.

### Five-slide walkthrough copy

1. **Find the issue. See the evidence.** Local, open-source web accessibility auditing.
2. **Choose which pages to check.** Start with one URL or set a crawl scope.
3. **Open a finding.** See where it appeared and what you can try next.
4. **Record what needs human review.** Export flagged items, add verdicts and notes, and merge the checklist.
5. **Run your first audit.** Read the quickstart and use the coverage matrix to plan further review.

## Optional 30-day rollout

Choose one public home for the quickstart and one channel where the intended readers already gather. This plan begins when the maintainer chooses to share a specific revision.

| Window | Work | What to look for |
| --- | --- | --- |
| Days 1–7 | Confirm revision, claims, public links, and license. Use a controlled fixture to capture a labeled example with scope, a finding, and a manual review item. Ask a reader from the intended audience to follow the quickstart. | Can they install it, identify the audited scope, and explain which work still needs human review? |
| Days 8–14 | Update the approved project listing and quickstart. Share one short demo and a link in one relevant channel. Ask for feedback on the first finding or the first point of friction. | Replies that describe a real attempted workflow and where it helped or stalled. |
| Days 15–21 | Review feedback and correct the most common obstacle. Share one example that addresses it, such as how to interpret an incomplete run. | One repeatable issue with a documented workaround, fix, or next action. |
| Days 22–30 | Record what was shared, what readers did, and what changed. Update the kit where claims or instructions drifted. | Evidence of where the workflow fits and where people still need help. |

### Measures

| Measure | How to collect it | How to use it |
| --- | --- | --- |
| First audit completed | Ask up to five opt-in readers to report “ran it,” “blocked,” or “haven't tried.” Track replies and denominators. | Investigate the first setup step that blocks more than one reader. |
| Evidence understood | Ask readers who opened the example to name the page checked and one manual follow-up. | Revise the example or labels when readers conflate findings and conformance. |
| Useful finding or report shared | Count voluntary replies or issues that describe a finding a reader could reproduce or hand off. | Identify the strongest workflow to demonstrate in future copy. |
| Feedback quality | Count reproducible issues with a command, a sanitized fixture or example, and the observed result. | Turn recurring problems into documentation or development work. |
| Interest | Record existing aggregate repository traffic where available and relevant community replies. | Use as a reach signal. Treat install and first-audit counts as unknown when they are unobserved. |

Use a single local note with the date, version, channel, and counts. The initial rollout can run on voluntary replies and existing repository metrics.

### Publication handoff

- Confirm name clearance and verify the public repository URL for the revision being shared.
- Match the public source revision to every command, feature, and report screenshot.
- Check each link where it will appear and review the public copy against the claims matrix.
- Use controlled or anonymized sample material. Review visible URLs, selectors, terminal output, and image metadata before sharing.
- Include legible text, captions or transcripts for motion, and suitable alt text. Verify that the final surface preserves links, headings, and focus behavior.
- Record the final revision and where the material was posted so the maintainer can update it later.
