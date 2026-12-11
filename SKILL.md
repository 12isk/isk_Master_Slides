---
name: tms-presentation
description: TMS_Presentation. Builds a presentation on any subject in the TMS case-study style (Swiss, typographic, image-led; one typeface and weight, 1920x1080, 44/40 margins, 15 px image corners) on any background colour the user picks (white, black, gray or any hex). Outputs Figma slides (via the Vibma plugin), PowerPoint (.pptx), or HTML/PDF from one deck.json, so the style is identical everywhere. Every deck gets an art direction, an editorial review in French or English and a scored visual and technical audit before delivery. Use when the user asks for a TMS presentation, a deck "in the case study style", or invokes /tms-presentation.
---

# TMS_Presentation

Make a deck about anything, in the TMS case-study style, on the colour the user chooses.
One content file (`deck.json`) -> one layout engine -> the same shapes in Figma, PowerPoint
or HTML/PDF. Never hand-place slides: write `deck.json`, run the engine, render.

The TMS system gives every deck the same discipline. Art direction and the review loop below make
each deck belong to its own subject, read like an editor wrote it, and leave nothing unfinished.

## Files, and when to load them

| File | Load |
|---|---|
| `reference/art-direction.md` | Step 2, before any slide is planned |
| `reference/composition.md` | Steps 3-4 (story, layouts, typography in use), and when the contact sheet shows a rhythm problem |
| `reference/editorial-review.md` | Step 6, before the first render |
| `reference/quality-control.md` | Steps 8-14, until delivery (inspection, scorecard, audit.md template) |
| `reference/anti-slop.md` | A one-page reminder; the files above hold the method |
| `reference/style.md` | When checking geometry or rebuilding by hand in another tool |
| `assets/example-deck.json` | To see the schema. Its sequence is not a template |

Scripts: `tms_theme.py` (colour -> theme), `tms_layout.py` (engine, 14 layouts), `render_figma.py`,
`render_pptx.py`, `render_html.py` (renderers), `tms_check.py` (validation and review flags),
`contact_sheet.py` (whole deck on one image).

## Non-negotiable

- The design system is fixed: Helvetica Neue LT Pro 65 Medium (fallbacks below), one weight, no bold,
  italic, caps, underline or emoji; 1920 x 1080; 44/40 margins; 15 px image corners; the user's
  background colour; the 14 layouts. No second design system, no added decoration.
- Never invent facts, figures, sources, quotes, testimonials or logos. Tighten wording only.
- One idea per slide. Too much text: edit or split, never shrink type.
- Images: the user's, or grey placeholders. No stock or generated images without permission;
  a generated image is never evidence.
- Fix problems in deck.json or the source images and re-render. Do not patch rendered files.
- Review files (`audit.md`, contact sheet, PNGs for review) never go into the deliverables.

## Defaults (agreed with the user)

| Question | Default |
|---|---|
| Output | Figma, built through Vibma. Also offer .pptx or HTML/PDF if asked, or if Vibma is not connected. |
| Input | The user's own notes, brief or document. Lay them out; tighten wording only to fit, never invent facts or figures. |
| Colour | The chosen colour is the slide background. Text turns black or white automatically for contrast. |
| Font | Helvetica Neue LT Pro 65 Medium. Fallbacks: Helvetica Neue Medium, Helvetica, Arial (Inter Medium in Figma if no Helvetica). |
| Images | The user picks them or names a folder. Otherwise leave grey placeholders. Never use stock photos unless asked. |
| Language | The language of the user's notes (French and English are fully supported by the review). |
| Length | Decided by the content: one idea per slide. |

## Pipeline (every deck, in this order)

1. **Brief and sources.** Read the notes, data files and image folder completely. Get the colour (ask once,
   else white). List the images by name and content. Note every figure with its source.
2. **Art direction.** Read `reference/art-direction.md`. Write the `direction` block in deck.json:
   audience, purpose, context, perspective, references, rhythm, relationship (image / type / information).
   Show it to the user in a few lines; wait for an answer only if the brief is ambiguous or they asked
   to review it first.
3. **Narrative.** Read `reference/composition.md`. Give every slide one editorial function. No contents
   page, dividers, intro, summary or inspirational closer unless the material needs them.
4. **Layouts.** Choose each layout for its content (catalogue below, "justified when" in composition.md),
   never by cycling through them. Plan the 1-3 moments.
5. **Write deck.json** (schema below) following the writing rules.
6. **Editorial audit.** Read `reference/editorial-review.md`. Run `python scripts/tms_check.py deck.json`,
   fix every ERROR, decide each WARN and REVIEW in context, re-read every slide in the deck's language.
7. **Render** (see "Render" below) to the requested format, plus PNGs for review.
8. **Contact sheet.** `python scripts/contact_sheet.py review/png review/contact-sheet.png`; judge the sequence.
9. **Every slide** at 1920 x 1080, one line each in `audit.md`.
10. **Visual, factual and technical audits**: `tms_check.py deck.json --measure --exports <files>`, then
    the scorecard in `reference/quality-control.md`.
11. **List concrete problems** per slide, with the correction.
12. **Correct the sources** (deck.json, images).
13. **Render again.**
14. **Reassess**: contact sheet, checker, scorecard. Repeat 11-14 until accepted (max three rounds,
    then deliver with open issues stated).
15. **Deliver** only the validated deck. Accepted means: score >= 14/16, no criterion at 0, no critical
    error, every slide inspected. Tell the user the output path or Figma page, the score, what still
    needs an image or a fact check. `audit.md` stays beside deck.json.

For a deck the user already has, audit it first and choose the mode in composition.md
("Revising an existing deck"): rebuild, polish, or leave alone.

## deck.json

```json
{
  "title": "Project name",
  "author": "",                   // optional; written to the PowerPoint file properties
  "lang": "fr",
  "direction": { "audience": "...", "purpose": "...", "context": "...", "perspective": "...",
                 "references": "...", "rhythm": "...", "relationship": "..." },  // ignored by renderers
  "background": "white",          // white | black | gray | any hex, e.g. "#1E3A8A"
  "accent": null,                 // optional; default orange #E04700 on neutral backgrounds only
  "font": null,                   // optional override of the font family
  "footer": ["Client", "Project"],// bottom-left lines on cover, contents, dividers, contact
  "slides": [ { "layout": "cover", ... }, ... ]
}
```
`direction` is the art direction (step 2); renderers ignore it, the checker reads it.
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
| `stats` | 1-4 key figures | caption, title, stats: [{label, value, [trend: up/down]}] |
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
- Numbers for chapters are two digits (01, 02). Captions repeat the chapter name or name the source.
- Titles state the takeaway in this subject's own words. A title that would fit another deck is rewritten.
- One format per deck for numbers, percentages, apostrophes and title endings.
- Break titles and statements by sense with `\n`; no single word alone on a last line.
The full review (FR and EN patterns, conventions) is `reference/editorial-review.md`.

## Render

All renderers read the same deck.json.
- Figma: see "Figma" below.
- PowerPoint: `python scripts/render_pptx.py deck.json out.pptx` (needs `pip install python-pptx pillow`).
  The file names the font "Helvetica Neue LT Pro"; on a machine without it PowerPoint substitutes Arial.
  If the deck must look right on a machine without it, set `"font": "Helvetica"` (or "Arial") in deck.json.
- HTML / PDF / PNG: `python scripts/render_html.py deck.json out.html [--pdf out.pdf] [--png-dir review/png]`
  (PDF/PNG use Playwright's Chromium).
- Theme check: `python scripts/tms_theme.py "<colour>"` prints the text colour and surfaces.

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

The full procedure, scorecard and audit template are in `reference/quality-control.md`. At minimum:
- `tms_check.py --measure --exports ...` reports no ERROR; every WARN is fixed or justified.
- Every slide was looked at full size; the contact sheet was judged as a sequence.
- Numbers and quotes match the user's source exactly; unverified items are listed.
- Images fill their boxes (cropped, never stretched), radius 15; placeholders are listed slide by slide.
- Score >= 14/16, no criterion at 0, no critical error.
- Files carry no generation commentary in text, notes or properties; keep real credits and required disclosures.
Tell the user where the output is (Figma page name, or file paths), the score, and what still needs an image.

## Credits

Art direction, the review passes and the anti-slop checks adapt principles from
[unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)),
CC BY 4.0, rewritten for presentations (see `CREDITS.md`). Keep this credit in copies of the skill.
