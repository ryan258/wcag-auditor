# WCAG Auditor

A command-line tool that audits websites for WCAG 2.2 compliance and generates actionable fix reports.

## Features

- Crawls a website and checks pages for WCAG 2.2 violations using a real headless browser (Playwright)
- **40 active rules** spanning all four WCAG 2.2 POUR categories (Perceivable, Operable, Understandable, Robust)
- Emits a dedicated **Needs Manual Review** bucket for criteria that require human judgment before certification
- Offers an optional **Synthetic User Pass** that runs OpenRouter-backed reviewers on representative pages and proposes semantic/inclusive rewrite suggestions
- Generates detailed reports with specific fix recommendations
- Supports multiple output formats (JSON, HTML, Markdown, VPAT 2.5) with WCAG-EM sampling metadata
- Configurable depth and page limits
- Configurable user agent string
- Representative page sampling and SPA route hint discovery for site-level reporting

## Rule Coverage

| Category | Rules | WCAG Criteria |
|---|---|---|
| **Perceivable** | Alt text, captions, audio description review, landmarks, reading sequence, heading structure, viewport zoom, tables & fieldsets, contrast minimum, focus indicators, language-of-parts review | 1.1.1, 1.2.2, 1.2.5, 1.3.1, 1.3.2, 1.4.3, 1.4.4, 2.4.7, 3.1.2 |
| **Operable** | Keyboard accessibility, keyboard trap review, enough time controls, skip links & iframe titles, link purpose, focus not obscured, pointer gestures/cancellation, label in name, dragging alternatives, target size | 2.1.1, 2.1.2, 2.2.2, 2.4.1, 2.4.4, 2.4.11, 2.5.1, 2.5.2, 2.5.3, 2.5.7, 2.5.8 |
| **Understandable** | Predictable navigation, input error identification, labels/instructions, error suggestions, required indicators, redundant entry review, accessible authentication review, input purpose | 3.2.2, 3.3.1, 3.3.2, 3.3.3, 3.3.7, 3.3.8, 1.3.5 |
| **Robust** | Expanded ARIA validation, IDREF checks, aria-hidden focus traps, duplicate referenced IDs, status messages / live regions | 1.3.1, 4.1.2, 4.1.3 |
| **Core** | Missing labels, missing lang, empty links, empty buttons, missing title, autofocus | Various Level A |

> **Note:** The auditor now mixes hard failures with **Needs Manual Review** findings. Treat the output as audit evidence that requires human validation before conformance claims.

> **Synthetic User Pass:** The optional AI reviewer layer is best used as a prioritization pass for likely usability and content issues. It is not a replacement for disabled human participants, moderated research, or formal accessibility conformance review.

## Installation

```bash
uv sync
uv run playwright install chromium
```

If you want the shortest path for day-to-day use, run commands through the
included wrapper script:

```bash
./run.sh --help
```

## Usage

```bash
# Basic audit of a website
./run.sh audit https://example.com

# Audit with specific depth and output format
./run.sh audit https://example.com --depth 3 --format html --output report.html

# Run the optional synthetic user pass using OpenRouter models from .env
./run.sh audit https://example.com --user-pass

# Generate a VPAT 2.5 Accessibility Conformance Report
./run.sh audit https://example.com --format vpat --output vpat-report.md

# Generate a summary report
./run.sh summary https://example.com

# Check a single page (supports --format, --output, --fail-on, --storage-state)
./run.sh check https://example.com/page --format json --output page.json
```

If you prefer to skip the wrapper script, run the CLI directly with `uv`:

```bash
uv run wcag-auditor audit https://example.com
```

To enable `--user-pass`, copy the example environment file and fill in your API key:

```bash
cp .env.example .env
# Then edit .env with your OpenRouter API key and preferred models
```

The available variables (all documented in `.env.example`):

```dotenv
OPENROUTER_API_KEY=...
WCAG_USER_PASS_DEFAULT_MODEL=openrouter/your-default-model
WCAG_USER_PASS_SCREEN_READER_MODEL=openrouter/your-screen-reader-model
WCAG_USER_PASS_COGNITIVE_MODEL=openrouter/your-cognitive-model
WCAG_USER_PASS_COPYWRITER_MODEL=openrouter/your-copywriter-model
WCAG_USER_PASS_EXECUTIVE_MODEL=openrouter/your-executive-model
WCAG_USER_PASS_MAX_PAGES=8
```

The user-pass currently runs four agents:

- `screen_reader`: synthetic semantic/navigation reviewer
- `cognitive`: synthetic clarity/plain-language reviewer
- `copywriter`: semantic and inclusive SEO rewrite suggester
- `executive_writer`: executive compliance summary and prioritized action plan generator

## Development

```bash
# Sync the locked project environment
uv sync --extra dev

# Run tests
uv run pytest

# Run architecture boundary checks, linting, and type checks
uv run lint-imports
uv run flake8 wcag_auditor tests
uv run mypy wcag_auditor
```

## License

MIT

## Brand and marketing

The [brand and marketing kit](docs/brand/README.md) contains the identity standards,
visual assets, market analysis, and launch materials. Open the
[visual guide](docs/brand/index.html) from a local checkout to browse the examples.

## Evidence, CI, and saved reports

The CLI returns **2** for failed or partial execution, zero audited pages, rule crashes,
or truncated finding evidence. Reports are still saved by `audit` for diagnosis.
`baseline update` refuses to replace its output in these cases. Increase
`--max-findings-per-rule` when evidence is truncated, then rerun the audit.
A completed audit with an impact at or above `--fail-on` returns **1**; otherwise it
returns **0**. Exit 0 does not certify accessibility.

The finding cap applies separately to violations and manual reviews for each rule
and page. `rule_outcomes` and `total_detected_*` preserve uncapped observed counts;
`total_violations` and `total_manual_reviews` describe retained active findings.
Baselines suppress CI findings, while VPAT continues to distinguish known defects
from unresolved manual reviews.

Scope patterns are regular expressions by default. Use `glob:` explicitly for globs:

```bash
./run.sh audit https://example.com --exclude '/private/.*' --fail-on serious
./run.sh audit https://example.com/docs/ --include 'glob:https://example.com/docs/*'
./run.sh baseline update https://example.com --output baseline.json
./run.sh audit https://example.com --format json --output audit.json
./run.sh review export audit.json --format csv --output checklist.csv
# Fill in verdicts, reviewer, and notes before merging:
./run.sh review merge audit.json checklist.csv --output reviewed.json
./run.sh render reviewed.json --format html --output reviewed.html
```

Scope applies to the seed and discovered URLs. Redirect destinations are checked
before inspection; an out-of-scope redirect produces an incomplete audit rather
than findings attributed to the requested page. Hash-router URLs retain their hash
and document path.

Saved JSON is versioned and can be rendered again without losing execution metadata
or `n-a` adjudications. Legacy reports with colliding baseline fingerprints receive
separate review occurrence IDs on export. Re-export old ambiguous checklists;
merging ambiguous or mismatched IDs is rejected. Legacy automatic passes without
page URLs retain an explicitly unknown per-page count rather than a fabricated zero.

Manual checklists contain discovered review findings, not a complete assessment of
all uncovered criteria. Rule passes describe the checks performed, not full WCAG
criterion coverage. Keyboard-handler detection without interaction evidence remains
advisory, including handlers installed by frameworks or `addEventListener`.
