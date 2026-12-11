# Art direction

Load at step 2, before the narrative. The TMS system (one face, one weight, 44/40 margins, 15 px
corners, the background colour) makes every deck consistent. Art direction is what stops two decks
on two different subjects from looking like the same template with the words swapped.
It works inside the system: it chooses how the system is used, and never adds a second one.

## The direction block

Write it into `deck.json` as `"direction"`, before the slides. The renderers ignore it, so it never
reaches the audience. `tms_check.py` warns when it is missing or incomplete. One or two plain
sentences per line, taken from the brief and the source material, never from what is fashionable.

```json
"direction": {
  "audience":     "Who is in the room and what they already know",
  "purpose":      "What the deck must make them think, decide or do",
  "context":      "The subject's own culture and visual world: where it lives, what it looks like",
  "perspective":  "The editorial angle: the one thing this deck argues, in a sentence",
  "references":   "Project-specific references: the client's own images, the archive, the venue, the data source",
  "rhythm":       "The shape of the sequence: where it is dense, where it breathes, where the 1-3 moments fall",
  "relationship": "How image, type and information share the work (who leads on which slides)"
}
```

Optional: `"signature"`, one recurring device chosen from what TMS already has (see below).

### How to fill each line

- **Audience.** A jury, a client, a team, the public. Their level decides the density and the
  vocabulary. A jury reading a PDF later needs more on the slide than a room hearing you speak.
- **Purpose.** A verb: convince, inform, decide, report, pitch, teach. If the purpose is "present the
  project", ask what should change in the audience's mind by the last slide.
- **Context.** The world the subject belongs to, in concrete nouns. A music-listening meetup lives near
  vinyl sleeves, dim rooms, hand-written setlists. A logistics audit lives near floor plans, pallets,
  timestamps. This world decides which images matter, which colour the user's background evokes and
  which words are native to the subject.
- **Perspective.** The thesis. A deck without one becomes a list of slides. Write it as a sentence a
  person could disagree with.
- **References.** Only material from this project: the user's photos, the client's archive, the brand
  files, the survey, the site visit. Generic moodboard words ("editorial", "Swiss") do not count;
  TMS already is that.
- **Rhythm.** Plan the pace before choosing layouts: for example "dense evidence in the middle third,
  two full-image breaths, one statistic alone before the recommendation".
- **Relationship.** Per part of the deck, what leads. Image-led case studies let photographs carry
  the argument and keep text to captions. Research decks let figures lead and use images as rare
  pauses. Strategy decks let sentences lead, with figures as proof.

Words that fit every template are not a direction: clean, modern, sleek, minimal, premium, elegant,
professional (FR: épuré, moderne, élégant, premium, minimaliste). The checker flags them. Replace
them with what is specific to this subject.

## Moments, quiet chrome

Adapted from unslop: slop spreads effects over everything; craft keeps the frame quiet and puts the
richness into a few moments. In a TMS deck the frame is already quiet. The moments are:

- one photograph at full height (cover, split) that only this project could have;
- one figure set alone, large (a `statement` holding a number, or `stats` with a single card);
- one sentence alone on a slide (a `statement`), placed where the argument turns.

Plan 1-3 moments per deck (more in a long image-led case study). Everything else supports them.
If every slide tries to be a moment, none is.

## Signature

One small device, used the same way throughout, chosen from what TMS already offers. Examples of the
shape of an answer: captions that always name the source of the evidence; images always cropped to
the same subject distance; a chapter number carried in the caption; the single accent mark reserved
for "today" on every timeline. One device, not five. Never a new decorative element.

## Imagery policy

The user's policy stays in force:

- Images come from the user (files, a named folder) or the subject's own sources. Otherwise leave
  the grey placeholder and list it. No stock photography unless the user asks for it.
- Generated imagery only with the user's explicit permission. Show the prompt first. A generated
  image is an illustration, never evidence: do not use it to show a place, a person, a product or
  a result that exists. Say it is generated in the speaker notes or a credit when the context
  requires it.
- Logos: only official files supplied by the user or the organisation. Never redraw, recolour,
  approximate or guess a logo. If one is missing, leave a placeholder and list it.
- Each image must say something the text does not. Decorative filler (abstract textures, generic
  people at laptops, glowing shapes, mockups of nothing) goes, even if the slot stays empty.
- Rights: note where each image comes from. Images of unknown origin (downloads from Pinterest,
  Instagram, search) are fine in a moodboard or internal review, credited as references; flag them
  in the audit before anything is published.
- One treatment across the deck: the same crop logic, no filters, borders or shadows (TMS images are
  flat, 15 px corners). Matching subject distance and light matters more than matching colour.

## Template check

Before writing deck.json, and again at the audit: swap the subject's name for another subject's.
If the titles, the image choices and the sequence would still fit, the direction is not doing its
job. Push it in the copy (the subject's own nouns), the images (the project's own material) and
the rhythm (where this argument actually turns).

---

Art direction, moments, signature and template check adapted from
[unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky
([@heydamir](https://x.com/heydamir)), CC BY 4.0. Changed: rewritten for slide decks and the TMS
system; web-specific material (spacing tokens, icons, motion, hero scenes) removed.
