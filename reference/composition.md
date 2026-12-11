# Narrative, layouts and composition

Load at steps 3-4 (structure the story, pick layouts), and again when the contact sheet shows a
rhythm problem. Geometry is fixed by the engine; this file decides how it is used.

## Every slide has a job

Give each slide one editorial function before giving it a layout. Typical functions: set the scene,
show evidence, explain a mechanism, compare, turn the argument, prove, decide, close.
If you cannot name the function, cut the slide or merge it.

Do not generate by reflex:

- a **contents** slide in a short deck (under ~10 slides) or with fewer than three real chapters;
- **dividers** for chapters of one or two slides (let the caption carry the chapter name);
- an introduction slide that announces what the deck will say;
- a problem / solution / opportunity triad when the material is not shaped that way;
- a summary that repeats the previous slides;
- a closing "inspirational" statement. Close on the decision, the ask, the next step or contact.

Shape the sequence to the material: a case study can follow the work chronologically; research can
go finding by finding; a strategy deck can open with the recommendation and then prove it.

## Rhythm

Vary, on purpose, between neighbouring slides:

- **density**: a full slide of evidence, then one sentence or one figure alone;
- **scale**: H1 statement after a row of H6 cards; one large image after a grid;
- **function**: evidence, then interpretation, then consequence;
- **composition**: text-led, image-led, data-led.

Place the 1-3 moments from the direction where the argument turns. A single image, sentence,
question or figure on its own slide is the strongest emphasis TMS has; spend it rarely.

The checker reports layout runs (three identical layouts in a row), decks dominated by split slides,
cards or data slides, and decks whose slides all carry the same number of words.

## Choosing layouts

| layout | Justified when | Becomes generic when |
|---|---|---|
| `cover` | Always first. The image is the project's strongest real picture | The image is a placeholder you could swap for any subject; then consider a cover without an image only if the user agrees |
| `contents` | Long deck (10+ slides), 3+ chapters the audience needs to navigate | Short deck, or chapters that are just "Intro / Context / Conclusion" |
| `divider` | Chapters of 3+ slides; a pause the talk actually needs | Every chapter gets one by default; a divider followed by one slide |
| `cards` | 2-4 truly parallel items, each with its own real image | Three cards with placeholder images to fill a row; triads for their own sake |
| `columns` | 3-6 parallel text items of similar weight (profiles, principles) | Used to list what could be one sentence; items of unequal weight forced into equal boxes |
| `split` | One idea that needs one large image | Every slide is a split: the deck becomes one repeated composition |
| `image-right` | A question or claim with one supporting image | Used as a variant of split to fake variety |
| `timeline` | Real phases with real durations (the pills are justified by time) | Phases invented to fill the bar; pills used as decoration |
| `grid` | Calendars, sessions, steps with a done / upcoming state | A dashboard of equal boxes with no state to show |
| `stats` | 1-4 figures that each answer the title. One card can be enough | Four numbers because there are four slots; numbers without unit, source or base |
| `chart` | A comparison that the bars make obvious; one highlighted bar at most | Bars for two values that a sentence states better |
| `awards` | Real recognitions, references or partners with their dates | Padding a credibility slide |
| `statement` | The turn of the argument, a finding, a question, a figure alone | An inspirational closer; a sentence that restates the previous slide |
| `contact` | Closing with real contact lines | Preceded by a "Thank you" statement slide |

Equal cards side by side are the TMS equivalent of a bento grid. Prefer one strong element plus
supporting text over three equal ones when the content is not parallel.

## Composition signs to remove

TMS geometry already excludes gradients, glows, glass, borders, shadows, emoji and icons. What can
still go wrong is in how slides are filled:

- the same split composition three times in a row;
- equal-weight cards or stats where one item clearly matters more (make that one a statement);
- captions that say nothing ("Overview", "Introduction", "Key points") instead of naming the chapter
  or the source;
- a slide symmetrical because the layout is, not because the content is;
- text set small to fit (never: cut or split);
- empty space that is accidental (a header and nothing under it) rather than chosen (one sentence
  given the whole slide). Minimal is not the same as empty;
- placeholders left on a slide whose argument depends on the missing image.

## Typography in use

The face, weight, sizes and line heights are fixed (`style.md`). Check how they are used:

- **Line breaks.** Break titles and statements by sense, not by width: keep a noun with its article,
  a number with its unit, a name together. Use `\n` in deck.json. French: no line may start with
  `:`, `;`, `?`, `!`, `%` or `»`; the checker cannot see this, the contact sheet can.
- **Rag.** A left-aligned title should have a calm rag: avoid a very short last line under a long one,
  and a staircase of three lines getting shorter or longer by the same step.
- **Widows.** One word alone on the last line of a title or statement is a fault
  (`tms_check.py --measure` reports them from the real rendering). Rebalance with `\n`.
- **Density.** Card text 1-2 sentences, bullets 3-5, split paragraphs a few lines. Past that,
  edit the text or redistribute it across slides. Never reduce the type size.
- **Hierarchy.** Size and 50% opacity only. If a title and its body text say the same thing, the body
  goes.
- **Consistency.** One style of capitalisation (sentence case), one apostrophe, one percent format,
  one decimal separator (FR `3,5`, EN `3.5`), one thousands separator (FR `12 000`, EN `12,000`),
  one way of ending titles (with or without a full stop) across the deck.
- **Optical alignment.** Everything starts on the 44 px margin. Large numerals and quotation marks can
  look indented at H1; check them on the slide, not in the JSON.
- **Legibility.** Judge at presentation scale (full 1920 x 1080 PNG), and on dark or coloured
  backgrounds check that 50% captions still read.

## Revising an existing deck

Adapted from unslop's three modes. Audit first, then decide how much to change:

- **Many problems** across narrative, copy and composition: rebuild the sequence and rewrite.
- **A mostly good deck** with a few faults: polish mode. Fix only what the audit found, keep the
  user's sequence, voice and image choices. Larger ideas go in the report as suggestions.
- **No real problem**: say so, suggest two or three precise refinements at most, change nothing else.
  Never change a good deck to make it different.

---

The modes, the "one strong element" principle and the template signs are adapted from
[unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky
([@heydamir](https://x.com/heydamir)), CC BY 4.0. Changed: rewritten for slide sequences and the
fourteen TMS layouts.
