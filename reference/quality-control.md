# Quality control

Load at step 8 and keep it open until delivery. The first successful render is a draft. A deck is
delivered only when it passes the scorecard below with evidence.

Two kinds of control, kept apart:

- **Deterministic** (`scripts/tms_check.py`): structure, fields, colours, missing or low-resolution
  images, text outside the safe area, collisions, title length, placeholders, residue, export files.
  An `ERROR` is a fact. Fix it.
- **Judgement** (you, looking at the slides): composition, rhythm, editorial quality, image meaning,
  art direction. The checker's `REVIEW` lines feed this, they do not replace it.

## 1. Render for inspection

```
python scripts/render_html.py deck.json out.html --pdf out.pdf --png-dir review/png
python scripts/contact_sheet.py review/png review/contact-sheet.png
python scripts/tms_check.py deck.json --measure --exports out.html out.pdf review/png
```

Add `out.pptx` (and the Figma payload folder) to `--exports` when those formats are delivered.
If PowerPoint is installed, export the .pptx to PNG too and compare a few slides with the HTML
renders (fonts, line breaks, crops). If a renderer is not available, say so in the audit; do not
score what you could not see.

## 2. Contact sheet: the deck as a sequence

Open `review/contact-sheet.png` and answer, in the audit:

- Does the sequence follow the perspective in `direction`? Where does the argument turn?
- Are the planned moments visible from the thumbnails? Is there more than one?
- Is there variation in density, scale and composition, or a row of identical slides?
- Does any slide repeat the composition of its neighbour without reason?
- Would the thumbnails fit a deck on another subject? (template check)
- Is the colour use consistent (slide backgrounds, accent at most once per slide)?

## 3. Every slide at full resolution

Open each `review/png/slide-NN.png` at 1920 x 1080 (not only the thumbnails). For each slide note:

- its function, and whether the title states the takeaway;
- text: line breaks, widows, rag, density, legibility of 50% text on this background;
- alignment to the 44 px margin and to the other blocks; accidental empty areas;
- images: relevance, crop (faces and subjects intact), sharpness, aspect never stretched,
  consistent treatment, credit needed;
- data: unit, base (N =), source, the highlighted bar is the one the title talks about;
- leftovers: placeholders, odd names, notes, anything not meant for the audience.

"Every slide visually inspected" means each slide has a line in the audit.

## 4. Audits

- **Factual.** Every number, date, name and quotation traced to the user's source. Mark each as
  checked or unverified. Generated images are never presented as documentary evidence.
- **Visual.** Steps 2-3 above.
- **Technical.** `tms_check.py` with `--measure` and `--exports`: zero `ERROR`. Each `WARN` fixed or
  justified in one line.

## 5. Scorecard

Score each criterion 0, 1 or 2. Each score cites evidence (slide numbers, checker output, what you
saw). A criterion that could not be inspected is **unverified**, not 2.

| # | Criterion | 2 = meets it, with evidence | 1 = needs work | 0 = fails |
|---|---|---|---|---|
| 1 | Brief fidelity and factual accuracy | Every figure traced; the deck does what the brief asks | Minor gaps, unverified items listed | Invented or wrong facts; off-brief |
| 2 | Editorial quality | Specific titles, no autopilot patterns left without reason, author's voice intact | A few generic lines | Generic, padded or homogenised |
| 3 | Composition and visual rhythm | Each slide has one job; deliberate changes of pace; moments land | Some repetition or dead slides | Same composition throughout, or cluttered |
| 4 | Typography and legibility | No widows in titles, calm rag, consistent punctuation and numbers, readable at scale | Isolated faults | Overflow, shrunk text, unreadable |
| 5 | Colour and visual restraint | Background as chosen, accent used once at most, nothing decorative added | Accent or surfaces overused | New colours, decoration, effects |
| 6 | Image and data quality | Images meaningful, sharp, well cropped, credited; charts honest with units and base | Weak crops, missing credits, placeholders on minor slides | Wrong logo, broken or misleading images or data |
| 7 | Distinctive art direction | Direction written and visible; passes the template check | Correct but could be another subject | No direction; template look |
| 8 | Technical cleanliness | Checker clean, exports verified, no residue, sensible names | Warnings left with reasons | Errors, broken exports, residue |

**Accept** only when: total >= 14 / 16, no criterion at 0, no critical error, every slide inspected.

**Critical errors** (block delivery whatever the score): incorrect or altered logo, fabricated fact,
broken or missing asset, unreadable content, missing required attribution or credit, text overflow,
significant deviation from the brief.

## 6. Correct, re-render, reassess

For each criterion below 2 and each critical error: list the slides, the problem and the exact
correction. Make it in deck.json (or the source images), never by patching a rendered file. Then
render again, rebuild the contact sheet, re-run the checker and score again. Record each round in
the audit. Stop at acceptance; if three rounds do not get there, deliver the best version with the
open issues stated plainly.

## 7. Technical cleanliness before delivery

The audience receives only the deck files. Remove from them, or keep out of them:

- prompt fragments, agent commentary, implementation notes, TODOs, debugging artefacts;
- unintended placeholders, dummy data, template copy;
- broken image references, unused elements, layer or slide names like "Copy of", "Frame 12";
- the review folder, contact sheet and `audit.md` (they stay with the source, not with the deck).

Keep: source credits, licences, provenance of data and images, meaningful speaker notes, required
disclosures (for example that an image is generated). Do not hide AI assistance or claim that the
work is undetectable: the aim is editorial and visual quality, not detector evasion.

## audit.md template

Keep it next to deck.json, outside the deliverables.

```markdown
# Audit: <deck title>

Direction: <perspective, one line>  ·  Renderers inspected: HTML/PNG, PDF, PPTX, Figma (or: not available)

## Round 1
Checker: <n> errors, <n> warnings, <n> review (key lines)
Sequence (contact sheet): <observations>
Slides:
- 01 <function>: <observations>
- 02 …
Facts: <checked / unverified items>

| Criterion | Score | Evidence |
|---|---|---|
| 1 Brief and facts | 2 | … |
…
Total: <n>/16. Critical errors: <none | list>
Corrections: <slide: problem -> change>

## Round 2
…
Accepted: yes/no. Open items for the user: …
```
