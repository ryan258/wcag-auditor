# Digital design and report standards

[Visual guide](index.html) · [Visual identity](identity.md) · [Landing page concept](collateral/landing.html) · [Illustrative report](collateral/report-specimen.html)

## Foundations

Build on an ink-and-paper reading surface. Use white for evidence details, deep teal for actions, mint for emphasis on dark surfaces, and violet for keyboard focus on light surfaces. Use neutral rules to group content. Where a border alone identifies a control or meaningful graphic, choose a stronger contrast-tested color. See the [identity contrast matrix](identity.md#flat-color-pairings) for allowed pairings.

| Element | Specification | Use |
| --- | --- | --- |
| Body text | Atkinson Hyperlegible Next, 18 px, line height 1.55 | Explanations, finding details, controls and labels |
| Technical text | IBM Plex Mono, 15–16 px, line height 1.5–1.65 | Commands, rule IDs, selectors and short metadata |
| Report title | Inter, 36–56 px on wider layouts, line height 1.1–1.2 | Name the audited subject or report type |
| Report section | Inter, 24–34 px, line height 1.2–1.3 | Scope, findings, review and appendices |
| Campaign headline | Inter, 40–86 px depending on layout, line height 1.03–1.1 | Main page headline and large artwork |
| Spacing | 4, 8, 12, 16, 24, 32, 48 and 64 px at the default root size | Use larger gaps between sections than inside cards |
| Text measure | About 66 characters | Body copy and instructions |
| Controls | 44 × 44 CSS px target where practical | Standard links and buttons outside running text |
| Corners | 8 px for cards and controls | Favor simple shapes and an unmistakable focus ring |

Use [tokens.css](assets/tokens.css) for web implementations and [tokens.json](assets/tokens.json) to map the same values into other tools. [Brand CSS](assets/brand.css) implements the examples. The bundled fonts work without an external font service. Their [SIL OFL notices](assets/fonts/) accompany the sources. The supplied Inter and Atkinson variable fonts are Latin builds. For other scripts, verify coverage and provide a language-appropriate fallback.

## Layout and composition

- Set reading pages on paper with a left-aligned content column and useful headings. Keep audit details and code easy to select, copy, and read aloud.
- Use a split layout when campaign copy and imagery have distinct roles. Stack copy before the image at narrow widths. Make room for longer headings and translations.
- Bring evidence to the front of the report. Put run scope and limitations first, then findings and review. Keep audit configuration, technical details, and supplemental formats available further down.
- Keep text off detailed photography. Separate the two with a solid field or an explicit content panel. Use the focus corners to frame one focal detail per composition.
- Keep row and card ordering consistent with reading order. When a report truly needs a data table, label it and give each header the correct scope. Put horizontal overflow inside the table region.

## Components

| Component | Content and behavior |
| --- | --- |
| Masthead | Use the horizontal lockup linked to its destination. Give navigation a name where needed. Preserve a clear skip link on the first Tab. |
| Primary action | Use a short verb phrase such as “View installation instructions.” Use an anchor for navigation and a button for an in-page action. Limit emphasis to the main task in each section. |
| Command block | Provide real selectable text and show commands that match the published revision. Let arguments wrap at narrow widths. Any future copy control needs a keyboard-operable button and a short confirmation. |
| Finding card | Show the status, plain-language issue, page, criterion, supporting evidence, and a next action. Give selectors and HTML snippets their own labeled code or text element. |
| Review card | Use “Needs Manual Review.” Describe the specific judgment to make, how to reproduce it, and where to record the decision. Keep AI-generated suggestions identified as such. |
| Run summary | Lead with run status, seed and scope, pages audited, applicable review limits, and evidence completeness. Report observed outcomes within the run. Keep severity distinct from review and execution state. |
| Warning | Give the state a short title and identify the consequence and next step. For incomplete evidence, put the reason near the affected counts. Announce dynamic changes if the interface adds live updates. |
| Report handoff | Name the type and purpose in the link, for example “Download manual-review CSV.” Preserve metadata and evidence when a saved report is rendered again. |

Use **Violation** when naming the current report bucket. Use **issue** in explanatory copy and for the shared warning glyph.

## Accessible delivery checks

- Use headings and landmarks in reading order. Include visible links and labels with clear accessible names. Use symbols as redundant cues where the text already carries meaning.
- Keep the main reading flow usable at 320 CSS px and with user text-spacing overrides. Use a visible 3 px focus outline with 4 px offset in the sample CSS. Check each interaction with keyboard and assistive technology when applying the system to a release.
- Verify the specific color pairs used in the implementation, including links, essential icons, visible focus and forced-colors behavior. Retain status labels in print and monochrome output.
- Give informational images a meaningful text alternative. Decorative photos can use empty alt when adjacent text carries the message. For social images with embedded text, repeat the headline or its meaning in the caption or image description.
- Proof print at intended size, then check text extraction, reading order, link targets, and the output’s use with assistive technology before making an accessibility claim about the file. Provide the HTML one-sheet as a reading alternative.

The landing and report files illustrate the proposed appearance. The report uses invented data, and the current CLI’s report template has its own implementation. [Coverage matrix](../coverage.md) · [Current reporter](../../wcag_auditor/reporter.py)
