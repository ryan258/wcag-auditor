# Asset production and usage

[Brand kit](index.html) · [Logo and glyph usage](identity.md) · [Launch copy](launch-kit.md)

## Select an asset

| Asset | Recommended placement | Source and exports |
| --- | --- | --- |
| Horizontal lockup | Product mastheads, documentation, report headers and partner attribution | [SVG masters and PNG exports](assets/logos/) |
| Stacked lockup | Portrait covers or placements with limited horizontal space | [Stacked SVG](assets/logos/stacked-standard.svg) · [Stacked PNG](assets/logos/stacked-standard.png) |
| Avatar | Square profile slot or repository organization image | [1024 × 1024 PNG](assets/logos/avatar.png) · [SVG](assets/logos/avatar.svg) |
| Favicon | Local HTML and web projects | [SVG](assets/logos/favicon.svg) · [ICO](assets/logos/favicon.ico) |
| Link preview | GitHub social preview and social link cards | [1200 × 630 PNG](assets/campaign/link-preview.png) |
| Square social card | Image-led posts | [1080 × 1080 PNG](assets/campaign/social-square.png) |
| Repository banner | Documentation header or GitHub README hero | [1280 × 420 PNG](assets/campaign/repository-banner.png) |
| Focus frame photo | Landing hero and editorial use | [1672 × 941 WebP](assets/imagery/focus-frame.webp) |
| One-sheet | Introductory media or collaborator handout | [US Letter PDF](collateral/one-sheet.pdf) · [Editable HTML](collateral/one-sheet.html) |
| Glyph set | Workflow labels, status chips and documentation | [Editable SVGs](assets/glyphs/) · [Sprite](assets/glyphs/sprite.svg) · [Labeled PNG sheet](assets/glyphs/glyph-sheet.png) |

The link preview has a wide crop. Keep the product name and headline in the left text area when editing it. The square card uses the same campaign with a separate crop to keep the entire focus frame legible. Use the repository banner where the product name needs to appear with the CLI descriptor.

## Adapt and export

The [campaign source](collateral/campaign-artwork.html) contains real text, the editable layout, and linked brand assets. Edit the headline in HTML or change the crop in [campaign.css](collateral/campaign.css). Review the export at its full size and as a small thumbnail. Keep essential text at least 60 px from the edge in the supplied export sizes, and check the target channel’s crop at posting time.

From the repository root, WeasyPrint and Poppler can reproduce the three PNGs at 96 dpi and the tagged one-sheet PDF. Export to a temporary directory first and inspect the result before replacing a master.

```sh
brand_dir=docs/brand
brand_output=$(mktemp -d)
weasyprint "$brand_dir/collateral/campaign-artwork.html" "$brand_output/campaign.pdf"
pdftoppm -r 96 -png -f 1 -l 1 -singlefile "$brand_output/campaign.pdf" "$brand_output/link-preview"
pdftoppm -r 96 -png -f 2 -l 2 -singlefile "$brand_output/campaign.pdf" "$brand_output/social-square"
pdftoppm -r 96 -png -f 3 -l 3 -singlefile "$brand_output/campaign.pdf" "$brand_output/repository-banner"
weasyprint --pdf-tags "$brand_dir/collateral/one-sheet.html" "$brand_output/one-sheet.pdf"
open "$brand_output"
```

Keep the SVGs as masters for marks and glyphs. Preserve the web color values for digital work. Request a printer-specific proof if producing physical collateral in quantity.

## Captions and imagery

- **Link preview and square card.** “Finding Relay. Find the issue. See the evidence. A local command-line tool for web accessibility auditing.”
- **Repository banner.** “Finding Relay. Local web accessibility checks with evidence you can review.”
- **Mood boards.** Use [Evidence in Focus](assets/imagery/evidence-in-focus.webp) as the primary creative direction and [Terminal Field Notes](assets/imagery/terminal-field-notes.webp) as an optional reference for developer tutorials. Both are visual references.
- **Campaign photo.** Use the original crop when composition permits. On the landing example it is decorative because the nearby text carries the product information. In an art direction document, describe it as a clear focus frame over teal evidence lines and a mint marker.

The [image briefs](assets/imagery/BRIEFS.md) record the generation prompts and origin. Use source-controlled copy for specific product claims and identify invented report examples as illustrations. Retain the font license notices when redistributing the font files. Review ownership and public asset terms alongside the name before distribution.
