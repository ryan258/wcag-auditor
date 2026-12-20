# Visual identity and glyph standards

![Finding Relay horizontal lockup in deep teal and ink](assets/logos/horizontal-standard.svg)

## Name and visual direction

Use **Finding Relay** as two title-case words in prose and headings. Introduce it as **Finding Relay, the web accessibility audit CLI**. The current executable and package use `wcag-auditor`. In explanatory copy, expand the standard as Web Content Accessibility Guidelines (WCAG) 2.2 at first mention if the audience may be unfamiliar with it.

**Evidence in Focus** is the internal design direction. Four open corners frame a line and a separate dot, echoing how an auditor isolates evidence within a page. The corners extend into layouts as a framing device around code or report details. Reserve the complete mark for attribution. Use the report’s labeled status glyphs for findings, review steps and outcomes.

“Finding” names the unit of work. “Relay” describes how its evidence reaches the next reviewer. Pair the full name with the CLI descriptor and a repository link when introducing the tool. [Naming decision and conflict screen](naming-and-conflicts.md)

## Logo system

The standalone SVG masters use Inter letterforms converted to paths and render without font files. PNG variants provide transparent export for tools that need raster images. The avatar and favicon use an opaque deep-teal field.

| Format | Default use | Minimum displayed size | Production files |
| --- | --- | --- | --- |
| Horizontal lockup | Documentation, report masthead, product pages, media signature | 160 CSS px wide, 42 mm in print | [Standard horizontal lockup](assets/logos/horizontal-standard.svg), [Reverse horizontal lockup](assets/logos/horizontal-reverse.svg), [Ink horizontal lockup](assets/logos/horizontal-mono.svg), [White horizontal lockup](assets/logos/horizontal-mono-white.svg) |
| Stacked lockup | Portrait layouts, report covers, centered illustrations | 140 CSS px wide, 37 mm in print | [Standard stacked lockup](assets/logos/stacked-standard.svg), [Reverse stacked lockup](assets/logos/stacked-reverse.svg), [Ink stacked lockup](assets/logos/stacked-mono.svg), [White stacked lockup](assets/logos/stacked-mono-white.svg) |
| Standalone mark | Familiar contexts with a nearby brand name, compact graphics | 24 × 24 CSS px, 6 × 6 mm in print | [Standard mark](assets/logos/mark-standard.svg), [Reverse mark](assets/logos/mark-reverse.svg), [Ink mark](assets/logos/mark-mono.svg), [White mark](assets/logos/mark-mono-white.svg) |
| Avatar | Repository organization or social profile | Source 1024 × 1024 px, inspect at 32 px | [Avatar SVG](assets/logos/avatar.svg), [Avatar PNG](assets/logos/avatar.png) |
| Favicon | Browser tab, bookmark and launcher | Optical master for 16 × 16 px and larger | [Favicon SVG](assets/logos/favicon.svg), [32 px favicon PNG](assets/logos/favicon.png), [16, 32 and 48 px favicon ICO](assets/logos/favicon.ico) |

Use standard artwork on paper or white. Use reverse on ink or deep teal. Use the single-color files for constrained reproduction. Place the lockup on an opaque brand-colored field when the underlying art is variable. Use SVG in web or layout software and the companion 1024 px lockup PNGs or 256 px mark PNGs in raster-only workflows. Print exports use the source sRGB colors. Ask the printer for substrate-specific conversion and a proof for production printing.

Keep one bracket-stroke thickness of clear space around the outermost artwork. Aim for two thicknesses when it sits beside text or an adjacent brand. The files already include the minimum clear space in their artboards. Keep their aspect ratio and make the entire artboard available.

Use the lockup in full for first exposure. Use plain product text if the placement is too small for the lockup and the brand name must be legible. Keep the corners, evidence strokes and dot together. Avoid rotation, stretching, recoloring by status, outlining, drop shadows and decorative substitutions. Keep the mark away from checkmarks, shields, seals and W3C marks in compositions that could imply certification or affiliation.

Give a standalone informative logo `alt="Finding Relay"`. Use `alt=""` when adjacent visible text gives the same name. On a linked masthead logo, give the link a destination-aware name such as “Finding Relay home”. Retain an accessible name on the link even if the image is decorative.

## Color

| Token | sRGB | Use |
| --- | --- | --- |
| Ink | `#142523` | Primary text, dark panels, standard wordmark |
| Paper | `#F8F7F0` | Main canvas and print-inspired layouts |
| White | `#FFFFFF` | Evidence cards, reverse wordmark, type on deep teal |
| Deep teal | `#005C50` | Standard mark, links, primary actions |
| Mint | `#B8F0CE` | Reverse mark, dark-surface highlights and selected backgrounds with dark text |
| Muted ink | `#4D605A` | Supporting text, secondary metadata |
| Focus violet | `#5A36BE` | Visible focus indicators on light surfaces, incomplete status ink |

### Flat color pairings

| Foreground | Background | Contrast |
| --- | --- | ---: |
| Ink | Paper / white | 14.83 / 15.93 |
| Muted ink | Paper / white | 6.23 / 6.70 |
| Deep teal | Paper / white | 7.39 / 7.93 |
| Ink | Mint | 12.43 |
| Deep teal | Mint | 6.19 |
| White | Deep teal / ink | 7.93 / 15.93 |
| Mint | Deep teal / ink | 6.19 / 12.43 |
| Focus violet | Paper / white | 7.23 / 7.76 |

Ratios use the WCAG relative luminance formula on flat, opaque sRGB values. For additional digital pairings, check at least 4.5:1 for normal text and 3:1 for large text and essential non-text indicators where the criteria apply. Underline links in running text. Use a 3 px visible focus outline with an offset on light surfaces, and mint on ink or teal. Check the ring against adjacent colors and control backgrounds, including forced-color and dark-surface treatments. Keep mint accents on dark fills or use them as light fills with dark foregrounds. [WCAG 2.2 contrast, color and focus criteria](https://www.w3.org/TR/WCAG22/)

### Audit status colors

Pair color with a text label and a shape. Keep severity words such as “Serious” separate from review or execution status.

| Visible status | Glyph | Foreground | Surface | Contrast |
| --- | --- | --- | --- | ---: |
| Issue | Warning triangle | `#A12631` | `#FCE9E7` | 6.33 |
| Needs Manual Review | Magnifier | `#804600` | `#FFF0D5` | 6.68 |
| Rule check passed | Circle with check | `#005C50` | `#E0F4E7` | 6.90 |
| Incomplete | Broken clock | `#5A36BE` | `#F0EAFF` | 6.62 |
| Unverified | Circle with question mark | `#4D605A` | `#EEF1EB` | 5.87 |

A passed check describes the specific rule and page checked. Place scope details next to the result. Use a text-led summary when an audit is incomplete and show the reason beside the affected counts. In dark layouts, keep the complete light status chip as a single object or use white text with the labeled glyph and a tested border. In monochrome output, retain the status text and glyph geometry.

## Typography

| Role | Family and weight | Fallbacks | Defaults |
| --- | --- | --- | --- |
| Display and section headings | Inter 650–750 | system UI, Segoe UI, sans serif | H1 36–56 px, line height 1.1–1.2. Section headings 24–34 px, line height 1.2–1.3 |
| Body, labels and report text | Atkinson Hyperlegible Next 400 / 650–700 | system UI, Arial, sans serif | Body 17–18 px, line height 1.55. Labels and captions 15–16 px minimum, line height 1.4 |
| Commands, selectors and evidence snippets | IBM Plex Mono 400 | ui-monospace, SFMono-Regular, Consolas, monospace | 15–16 px, line height 1.5 |

Use sentence case and left alignment for extended reading. Limit most paragraphs to roughly 60–70 characters per line. Use weight and whitespace for hierarchy. Allow URLs and long selectors to wrap or scroll inside their own named evidence region. Keep terminal commands available as selectable text. On report screens, preserve text zoom, line-height overrides and natural wrapping. In marketing graphics with rasterized type, include the headline and call to action in the surrounding caption or page copy. [Font assets and license texts](assets/fonts/)

## Glyph set

![Eighteen labeled Finding Relay workflow, principle, status and utility glyphs](assets/glyphs/glyph-sheet.png)

[Editable reference sheet](assets/glyphs/glyph-sheet.svg) · [PNG reference sheet](assets/glyphs/glyph-sheet.png) · [SVG sprite](assets/glyphs/sprite.svg)

The set uses a 24 × 24 unit grid, 1.75-unit stroke, rounded joins and rounded caps. Center the drawing optically in the artboard and keep roughly 2–3 units of exterior padding. Display glyphs at 24 px by default or 20 px beside compact labels. The art size is separate from the clickable target. Use a 44 × 44 CSS px target where possible for controls and preserve keyboard focus visibility. Use the 16 px size only for familiar, secondary glyphs alongside text and check the rendered detail.

| Group | Glyph | Recommended usage |
| --- | --- | --- |
| Workflow | [Crawl](assets/glyphs/crawl.svg) | Site crawl, page collection, scan scope |
| Workflow | [Evidence](assets/glyphs/evidence.svg) | Code, selector or observation attached to a finding |
| Workflow | [Report](assets/glyphs/report.svg) | Saved audit or report format |
| Workflow / status | [Manual review](assets/glyphs/manual-review.svg) | Human review workflow or “Needs Manual Review” status |
| Workflow | [Remediation](assets/glyphs/remediation.svg) | Suggested fixes and next steps |
| WCAG principle | [Perceivable](assets/glyphs/perceivable.svg) | “Perceivable” heading or filter. The label communicates the full multisensory principle |
| WCAG principle | [Operable](assets/glyphs/operable.svg) | “Operable” heading or filter. The label includes input beyond keyboards |
| WCAG principle | [Understandable](assets/glyphs/understandable.svg) | “Understandable” heading or filter |
| WCAG principle | [Robust](assets/glyphs/robust.svg) | “Robust” heading or filter |
| Status | [Issue](assets/glyphs/issue.svg) | Detected finding, paired with its impact or status text |
| Status | [Rule check passed](assets/glyphs/check-complete.svg) | Observed success of a named rule check |
| Status | [Unverified](assets/glyphs/unverified.svg) | Outcome without sufficient evidence or review |
| Status | [Incomplete](assets/glyphs/incomplete.svg) | Partial or failed audit execution |
| Utility | [External link](assets/glyphs/external-link.svg) | Link to another site or specification |
| Utility | [Download](assets/glyphs/download.svg) | Download a file. Include the file’s purpose or type in the action name |
| Utility | [Terminal](assets/glyphs/terminal.svg) | CLI example, terminal instructions or executable reference |
| Utility | [Filter](assets/glyphs/filter.svg) | Filter control |
| Utility | [Compare](assets/glyphs/compare.svg) | Comparison of evidence snapshots or examples. Use for a control only when the surface implements the action |

Keep names visible on workflow, status and principle glyphs. Use specific text such as “Download HTML report” or “Filter findings”. Hide adjacent decorative glyphs from assistive technology. If space requires an icon-only utility, label the control directly, preserve a visible focus indicator and provide the same action in the surrounding flow where practical. Use visible, keyboard-accessible tooltips for supplemental explanations.

The SVGs use `currentColor`. Set the color on the parent of an inline SVG or a same-origin sprite use. A separately loaded `img` resolves color within its own SVG. For a self-contained saved HTML report, inline the necessary symbols or paths so the artwork travels with the file. When using the sprite, reference IDs as `glyph-{filename-without-extension}`.

```html
<button type="button">
  <svg width="24" height="24" aria-hidden="true" focusable="false">
    <use href="assets/glyphs/sprite.svg#glyph-download"></use>
  </svg>
  Download HTML report
</button>
```

Use native button and link elements. Keep the icon and label together through reflow. An icon-only control still needs an accessible name. For glyph-only illustrations with a meaningful role, supply a short text alternative or a nearby equivalent. Prefer static glyphs, including incomplete and loading states. Respect reduced-motion preferences if a surface introduces transitions.
