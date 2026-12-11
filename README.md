# isk_Master_Slides

TMS_Presentation is a skill that turns notes on any subject into a presentation in the
TMS case-study style: Swiss and typographic, one typeface and weight, 1920 x 1080, 44/40 px margins,
15 px image corners, on any background colour (white, black, gray or any hex).

One content file (`deck.json`) goes through one layout engine, then out to:

- **Figma**, through the Vibma plugin (`scripts/render_figma.py`)
- **PowerPoint** (`scripts/render_pptx.py`)
- **HTML, PDF or PNG** (`scripts/render_html.py`)

so the slides look the same in every format.

The design system keeps every deck consistent. On top of it, every deck goes through an art
direction, an editorial review (French and English) and a scored audit, so that each presentation
reads as designed for its subject rather than as a template filled with new words.

## Install

Put the folder in your assistant's skills directory as `tms-presentation/`, or upload
`dist/tms-presentation.zip` where skills are uploaded (SKILL.md is at the root of that zip).

Python 3.10+ with `pip install python-pptx pillow`. Playwright with Chromium for PDF/PNG and for
the measured checks (`pip install playwright` then `playwright install chromium`).
Fonts: Helvetica Neue LT Pro 65 Medium if you have it; the renderers fall back to Helvetica Neue,
Helvetica, then Arial.

## Use

Ask for "a TMS presentation about …" or run `/tms-presentation`, then give your notes,
a colour and, optionally, an image folder. The skill follows the pipeline in `SKILL.md`:

1. brief and sources, 2. art direction, 3. narrative, 4. layouts, 5. deck.json,
6. editorial audit, 7. render, 8. contact sheet, 9. every slide at full size,
10. visual, factual and technical audits, 11-14. fix the sources, re-render, reassess,
15. deliver once the deck scores at least 14/16 with no critical error.

The audit (`audit.md`, contact sheet, review PNGs) stays next to deck.json and is never part of
the delivered deck.

```
python scripts/tms_theme.py "#1E3A8A"                                   # theme for a colour
python scripts/tms_check.py deck.json                                   # validate + editorial flags
python scripts/render_html.py deck.json out.html --pdf out.pdf --png-dir review/png
python scripts/contact_sheet.py review/png review/contact-sheet.png     # the deck on one image
python scripts/tms_check.py deck.json --measure --exports out.html out.pdf review/png
python scripts/render_pptx.py deck.json out.pptx
python scripts/render_figma.py deck.json figma-payloads
```

## What is where

| Path | Content |
|---|---|
| `SKILL.md` | Workflow, non-negotiable rules, schema, layout catalogue, renderers |
| `reference/style.md` | Every measurement of the design system |
| `reference/art-direction.md` | The direction block, moments, signature, image policy, template check |
| `reference/composition.md` | Slide functions, rhythm, when each layout is justified, typography in use |
| `reference/editorial-review.md` | Writing patterns to question in FR and EN, conventions, fact integrity |
| `reference/quality-control.md` | Inspection procedure, scorecard, critical errors, audit template |
| `reference/anti-slop.md` | One-page summary of the anti-slop rules, linking to the files above |
| `scripts/tms_check.py` | Deterministic checks and review flags (see below) |
| `scripts/contact_sheet.py` | All slides on one image |
| `scripts/check_deck.py` | Earlier copy check, kept for compatibility: now runs the copy rules of `tms_check.py` |
| `assets/example-deck.json` | Example using the common layouts |
| `tests/` | Coverage deck (all 14 layouts), checker regression deck, `run_tests.py` |

## Checks

`tms_check.py` separates facts from judgement:

- **ERROR** (exit code 1): invalid JSON or colours, unknown layouts, missing required fields, items
  that the engine would silently drop, missing or unreadable images, images upscaled more than 2x,
  text outside the 44/40 safe area, colliding text, titles over three lines, placeholders
  (lorem, TODO, `[...]`, `{{ }}`), emoji, empty slides, broken or incomplete exports.
- **WARN**: unknown fields, unexpected fonts, low contrast of 50% text, soft images, overlong copy,
  exclamation marks, survey figures without N, production wording in slides or notes, leftover
  slide names, a missing art direction.
- **REVIEW**: patterns to judge in context (FR and EN: "more than just", « ce n'est pas seulement »,
  hype words, slogan triads, unattributed claims, generic calls to action, em dashes, title
  restating, repetitive openings), widows in titles, mixed number and punctuation formats, layout
  runs, decks dominated by splits, cards or data, flat density, contents and dividers that may not
  be needed. The checker never rewrites text.

`--measure` renders the deck in Chromium and measures the real text (overflow, collisions, line
count, widows). `--exports` checks the delivered files (slide counts, fonts, 16:9 PNGs, Figma
image paths).

Run the tests with `python tests/run_tests.py`.

## Build the zip

The zip is built from the committed files, with `dist/`, `tests/` and the git files left out
(see `.gitattributes`):

```
git archive --format=zip -o dist/tms-presentation.zip HEAD
```

Commit first, then rebuild, so the zip matches the commit.

## Credits

Art direction, the review passes and the anti-slop checks adapt principles from
[unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky
([@heydamir](https://x.com/heydamir)), licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The adapted material was rewritten for
presentation design; web-specific parts (spacing tokens, icons, motion, hero scenes, story videos)
were not carried over. Each adapted reference file names what was changed; see also `CREDITS.md`.
