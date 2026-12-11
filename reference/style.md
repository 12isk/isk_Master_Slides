# TMS style spec

Measured from the Case Study template (Figma file "Witness (IA)", page "Case Study").
All values are px on a 1920 x 1080 slide. For a 960 x 540 pt page (PowerPoint, Keynote) divide by 2.

This file fixes the geometry. How to use it (which layout when, rhythm, line breaks, review) is in
`composition.md`, `editorial-review.md` and `quality-control.md`; nothing there changes a measurement.

## Canvas

| Item | Value |
|---|---|
| Slide | 1920 x 1080 (16:9) |
| Margins | 44 left/right, 40 top/bottom. Safe area 1832 x 1000 |
| Columns | 3 cards: 589.3 wide, 32 gap. 2 cards: 900 wide, 32 gap. 4 cards: 434 wide |
| Split slide | text column 810, gutter 24, image fills the rest (998) on covers; 848 wide on content splits |
| Image radius | 15 (award thumbnails 10) |
| Pill / badge radius | 99 (fully round) |

## Type

One family, one weight: **Helvetica Neue LT Pro 65 Medium**. No bold, italic, caps or underline.

| Style | Size / line / tracking | Role |
|---|---|---|
| H1 | 100 / 112 / -3% | cover title + subtitle (50%), contents list, chapter dividers, short statements |
| H2 | 60 / 68 / -3% | slide title (max 3 lines), contact lines |
| H3 | 48 / 56 / 0 | stat values, long statements |
| H4 | 34 / 42 / -1% | sub-heads, large figures |
| H5 | 28 / 32 / 0 | large card titles (rare) |
| H6 | 24 / 30 / 0 | card title (100%) and card text (50%), body copy |
| XL | 20 / 26 / 0 | caption (50%), footer, paragraph next to a big image, bullets, award names |
| LG | 18 / 22 / 0 | pill labels |
| MD | 16 / 20 / 0 | image captions, stat labels |
| SM | 14 / 18 / 0 | timeline ticks, chart labels, dates, "Today" |
| XS | 12 / 16 / 0 | number badges on images |

Text colours: primary 100%, secondary 50% of the same colour. Nothing else.

## Vertical rhythm

| Gap | Value |
|---|---|
| caption -> title | 6 |
| header -> content | 60 (default), 40 (compact list, split paragraph), 140 (airy, few items) |
| image -> its text | 28 |
| card title -> card text | 36 |
| card <-> card | 32 |
| footer | sits on the bottom margin (last line ends at y = 1040) |

## Slide anatomy

1. Caption at (44, 40), XL, 50%. It names the chapter.
2. Title at (44, 72), H2, 100%, max width ~1010.
3. Content below, aligned to the 44 px margin and the column grid.
4. Optional footer bottom-left (client, project), XL, 100%.
5. Images are flat (no border, no shadow), cropped to fill.

## Layout geometry (from the engine)

- **cover**: title + subtitle H1 in the 810 column from the top; footer bottom-left; image x 878, y 40, 998 x 1000.
- **contents**: "01 Brief" lines, H1, number 50%, 112 px apart from y 40.
- **divider**: one "NN Chapter" line in H1 at (44, 40), footer bottom-left. Nothing else.
- **cards**: header, then images (3 cards: 589 x 520) at header + 60, title 28 below, text 36 below.
  Without a title (scope style): images 515 high, card titles in XL, bullets "> item" in XL.
- **columns**: header, +140, rows of 3 text blocks (H6 title + H6 50% text).
- **split**: header + paragraph (XL) in the left column; image 848 x 1000 on the right, full height.
- **image-right**: header top-left; one image in the third column from y 275 to the bottom margin.
- **timeline**: pills 72 high, radius 99, at y 540, widths by duration, 4 px apart; done = strong colour,
  upcoming = strong at 50%; month ticks (SM, 50%) 30 above; "Today" (SM) 12 below the first upcoming pill.
- **grid**: 3 columns of cells up to 180 high, 32 gaps; label SM + value XL centred; done/upcoming as timeline.
- **stats**: cards 395 high on the bottom margin, label MD top-left (24, 20), value H3 centred, optional triangle at 50%.
- **chart**: card spans columns 1-2 from header + 60 to the bottom; bars on the card, highest bar full colour,
  others 50%; comment XL 50% at the bottom of column 3.
- **awards**: cards 180 high in columns 2-3, bottom aligned, 36 apart; date SM 50%, name XL, thumbnail 148 square.
- **statement**: caption, then the sentence in H1 (or H2 if long), width 1500.
- **contact**: caption "Contact", lines in H2, footer bottom-left.

## Themes

| Theme | Background | Text | Strong surfaces |
|---|---|---|---|
| Default | #FFFFFF | #000000 | black, white text |
| Gray | #CCCDD1 | #000000 | black, gray text |
| Dark | #000000 | #FFFFFF | white, black text |
| Any colour | the colour | black or white by contrast | the text colour, with the background colour on it |

Accent #E04700: neutral backgrounds only, one mark per slide at most (a "Today" marker, one highlighted bar).
