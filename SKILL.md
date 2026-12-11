---
name: tms-presentation
description: TMS_Presentation. Builds a presentation on any subject in the TMS case-study style (Swiss, typographic, image-led; one typeface and weight, 1920x1080, 44/40 margins, 15 px image corners) on any background colour the user picks (white, black, gray or any hex). Outputs Figma slides (via the Vibma plugin), PowerPoint (.pptx), or HTML/PDF from one deck.json, so the style is identical everywhere. Use when the user asks for a TMS presentation, a deck "in the case study style", or invokes /tms-presentation.
---

# TMS_Presentation

Make a deck about anything, in the TMS case-study style, on the colour the user chooses.
One content file (`deck.json`) -> one layout engine -> the same shapes in Figma, PowerPoint
or HTML/PDF. Never hand-place slides: write `deck.json`, run the engine, render.

Files in this skill (paths relative to this SKILL.md):
- `scripts/tms_theme.py` turns any colour into the theme (text, secondary, surfaces).
- `scripts/tms_layout.py` is the layout engine: 14 layouts, exact geometry.
- `scripts/render_figma.py`, `scripts/render_pptx.py`, `scripts/render_html.py` are the renderers.
- `reference/style.md` is the full style spec (for checking work, or rebuilding by hand in another tool).
- `reference/anti-slop.md` holds the rules against a template look, and `scripts/check_deck.py` flags them.
- `assets/example-deck.json` is a complete example using every common layout.

## Defaults (agreed with the user)

| Question | Default |
|---|---|
| Output | Figma, built through Vibma. Also offer .pptx or HTML/PDF if asked, or if Vibma is not connected. |
| Input | The user's own notes, brief or document. Lay them out; tighten wording only to fit, never invent facts or figures. |
| Colour | The chosen colour is the slide background. Text turns black or white automatically for contrast. |
| Font | Helvetica Neue LT Pro 65 Medium. Fallbacks: Helvetica Neue Medium, Helvetica, Arial (Inter Medium in Figma if no Helvetica). |
| Images | The user picks them or names a folder. Otherwise leave grey placeholders. Never use stock photos unless asked. |
| Language | The language of the user's notes. |
| Length | Decided by the content: one idea per slide. |

## Workflow

1. **Gather.** Get the subject material (notes, brief, file paths) and the colour. If the colour
   is missing, ask once (white, black, gray or a hex), else use white. If the user named an image folder,
   list it and note the file names; match images to slides by name and content, and say which went where.
2. **Plan the story.** Default arc: cover -> contents -> per chapter (divider -> 1-5 content slides) -> closing.
   Use the chapter names that fit the subject (the case study used Brief, Scope, Process, Concept, Results).
   Show the plan as a short numbered list (slide, layout, one-line point) only when the deck is longer than
   about 15 slides or the material is ambiguous; otherwise go straight on.
3. **Read `reference/anti-slop.md`**, then **write `deck.json`** in the working folder (schema below). Pick each slide's layout from the catalogue.
   Respect the writing rules below; they are what makes the style.
4. **Check the copy**: `python scripts/check_deck.py deck.json`, and fix what it flags unless it is
   the user's own quote or a proper name. Then **check the theme**: `python scripts/tms_theme.py "<colour>"`. Confirm the text colour is the one you expect.
5. **Render** (all three read the same deck.json):
   - Figma: see "Figma" below.
   - PowerPoint: `python scripts/render_pptx.py deck.json out.pptx` (needs `pip install python-pptx pillow`).
     The file names the font "Helvetica Neue LT Pro"; on a machine without it PowerPoint substitutes Arial.
     If the deck must look right on a machine without it, set `"font": "Helvetica"` (or "Arial") in deck.json.
   - HTML / PDF / PNG: `python scripts/render_html.py deck.json out.html [--pdf out.pdf] [--png-dir pngs]`
     (PDF/PNG use Playwright's Chromium).
6. **Look at it.** Render PNGs (`--png-dir`) or export the Figma frames, and check every slide against
   the QA list at the end. Fix deck.json and re-render rather than patching shapes by hand.

## deck.json

```json
{
  "title": "Project name",
  "author": "",                   // optional; written to the PowerPoint file properties
  "lang": "fr",
  "background": "white",          // white | black | gray | any hex, e.g. "#1E3A8A"
  "accent": null,                 // optional; default orange #E04700 on neutral backgrounds only
  "font": null,                   // optional override of the font family
  "footer": ["Client", "Project"],// bottom-left lines on cover, contents, dividers, contact
  "slides": [ { "layout": "cover", ... }, ... ]
}
```
Any slide may add `"background": "<colour>"` (e.g. gray chapter dividers in a white deck), `"name"`
and `"notes"` (speaker notes, PowerPoint only). Image paths may be relative to deck.json.

## Layout catalogue

Every content slide opens with a header: `caption` (small, 50%) and `title` (H2, at most 3 lines,
use `\n` to control breaks). Fields in brackets are optional.

| layout | Use for | Fields |
|---|---|---|
| `cover` | First slide | title, [subtitle], [image], [footer] |
| `contents` | Chapter list | items: [chapter names] (numbered 01, 02... automatically) |
| `divider` | Chapter opener | number ("01"), title, [subtitle] |
| `cards` | 2-4 points with images | caption, [title], cards: [{title, [subtitle], [text], [bullets], [image], [image_caption], [number]}] |
| `columns` | 3-6 points, text only | caption, title, items: [{title, text}] |
| `split` | One idea + one big image | caption, title, [text], [bullets], [image], [image_width] |
| `image-right` | Key question + supporting image | caption, title, [text], [image] |
| `timeline` | Phases over time | caption, title, phases: [{label, weight, done}], ticks: [labels], [today_label] |
| `grid` | Calendar / steps, up to 12 | caption, [title], cells: [{label, value, done, [tag]}] |
| `stats` | 2-4 key figures | caption, title, stats: [{label, value, [trend: up/down]}] |
| `chart` | A bar chart or a chart image | caption, title, bars: [{label, value, [display], [highlight]}] or image, [text] |
| `awards` | Up to 6 recognitions / references | caption, title, items: [{name, date, [image]}] |
| `statement` | One sentence that matters | [caption], text, [attribution], [size: H1/H2/H3] |
| `contact` | Closing | [caption], lines: [..], [footer] |

`today_label` defaults to "Today": set it to the deck language ("Aujourd'hui").

## Writing rules (the style lives here as much as in the geometry)

- One idea per slide. If it does not fit, split the slide; never shrink type.
- Titles are a sentence or a short question, at most 3 lines and about 60 characters per line, no final colon.
- Card text: 1-2 sentences (about 120 characters). Bullets: 3-5, a few words each, no full stops.
- Statements: under 90 characters for H1.
- Figures go in `stats` or `chart`, always with their unit and, for surveys, the base (N = ...).
- Never bold, italic, underline, all caps or emoji. Hierarchy is size + 50% opacity only.
- Numbers for chapters are two digits (01, 02). Captions repeat the chapter name.

## Colour

`tms_theme.py` derives everything from the background:
- text = black or white, whichever has more contrast; secondary text = same at 50%.
- strong surfaces (pills, stat, award and chart cards) = the text colour, with the background colour on them.
- image placeholder = background mixed 28% toward the text colour.
- accent #E04700 only on neutral backgrounds (white, gray, black), at most one mark per slide;
  on a coloured background the colour itself is the accent.
Presets: white #FFFFFF (Default), black #000000 (Dark), gray #CCCDD1 (Gray).

## Figma (Vibma)

1. Connect: `connection(method:"create", channel:"vibma")`, then `connection(method:"get")`.
   If it fails, the Vibma plugin is closed in Figma: ask the user to reopen it, carry on with the
   .pptx/HTML render meanwhile.
2. Font: `fonts(method:"list", query:"Helvetica Neue", includeStyles:true)`. Use
   `--family "Helvetica Neue LT Pro" --style "65 Medium"` if present, else `"Helvetica Neue" "Medium"`,
   else `"Inter" "Medium"`.
3. Make a new page for the deck (`document(method:"create")`, then `document(method:"set")`); never draw on
   existing pages unless asked.
4. `python scripts/render_figma.py deck.json <tmp>/figma --family "..." --style "..."` writes one
   `slide-NN.json` per slide. Read each file and send it unchanged as the single item of
   `frames(method:"create", type:"frame", items:[ <file content> ])`. One call per slide.
   Ignore Vibma's "manual font / hardcoded colour" warnings: the deck is deliberately file-independent.
5. Export a few slides (`frames(method:"export", format:"JPG", scale:0.4)`) and check them.
   Images are passed as local paths (`imageUrl`), so they must exist on the user's machine.
Known Vibma quirks: the slide frame must keep `layoutMode:"NONE"`; children of that frame cannot use
HUG/FILL sizing (the renderer already handles this); text line height cannot be changed after creation,
so fix deck.json and recreate the slide instead of editing text nodes.

## Elsewhere (Keynote, Google Slides, Canva, InDesign, by hand)

Render the PPTX (Keynote and Google Slides import it) or the PDF, or rebuild from `reference/style.md`,
which lists every measurement. Keep 16:9; on a 960 x 540 pt page divide every px value by 2.

## QA before handing over

- Every text is inside 44 px side margins and 40 px top/bottom margins; nothing overlaps.
- Titles <= 3 lines; no orphan word on a title's last line (add `\n` to rebalance).
- Text colour reads clearly on the background (check the theme JSON).
- Images fill their boxes (cropped, never stretched), radius 15.
- Placeholders that remain are listed for the user, slide by slide.
- Numbers and quotes match the user's source exactly.
- The anti-slop pass is done: no generic title, filler image or invented claim.
- Files carry no tool or assistant credit in text, speaker notes or properties.
Tell the user where the output is (Figma page name, or file paths) and what still needs an image.
