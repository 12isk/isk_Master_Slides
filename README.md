# isk_Master_Slides

A Claude skill (TMS_Presentation) that turns notes on any subject into a presentation in the
TMS case-study style: Swiss and typographic, one typeface and weight, 1920 x 1080, 44/40 px margins,
15 px image corners, on any background colour (white, black, gray or any hex).

One content file (`deck.json`) goes through one layout engine, then out to:

- **Figma**, through the Vibma plugin (`scripts/render_figma.py`)
- **PowerPoint** (`scripts/render_pptx.py`)
- **HTML, PDF or PNG** (`scripts/render_html.py`)

so the slides look the same in every format.

## Install

Copy this folder into your Claude skills folder:

- Claude Code: `~/.claude/skills/tms-presentation/`
- claude.ai: upload `dist/tms-presentation.zip` under Settings > Capabilities > Skills
  (SKILL.md is at the root of that zip). Rebuild it after changes with
  `git archive --format=zip -o dist/tms-presentation.zip HEAD`.

Python 3.10+ with `pip install python-pptx pillow` (and Playwright for PDF/PNG).

## Use

Ask Claude for "a TMS presentation about …" or run `/tms-presentation`, then give your notes,
a colour and, optionally, an image folder. See `SKILL.md` for the workflow, `reference/style.md`
for every measurement and `assets/example-deck.json` for a full example.

```
python scripts/tms_theme.py "#1E3A8A"                       # theme for a colour
python scripts/render_html.py assets/example-deck.json out.html --pdf out.pdf
python scripts/render_pptx.py assets/example-deck.json out.pptx
python scripts/render_figma.py assets/example-deck.json figma-payloads
```
