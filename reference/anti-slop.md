# Anti-slop pass

A clean deck can still look machine-made. This page is the short version: the method lives in
`art-direction.md` (direction), `composition.md` (layouts, rhythm), `editorial-review.md` (copy, FR and
EN) and `quality-control.md` (scorecard). Where a rule here disagrees with style.md, style.md wins.

## Direction

Write the `direction` block in deck.json before the first slide (seven lines, see
`art-direction.md`), from the user's material only. Its core:

- **Subject**: what it is and who it is for, in one plain sentence.
- **World**: the place or material it belongs to. It guides colour (if the user has none) and images.
- **Moment**: the one or two slides that carry the richest image or chart. The rest stay quiet.

## Copy

- Titles say something only this project could say. If another project could use it, rewrite it.
- Use the user's own words and facts. No invented figures, quotes, names or claims.
- No hype: seamless, unlock, supercharge, revolutionary, game-changing, innovative.
- "Not X, but Y": state Y, unless someone really believes X.
- No groups of three out of habit. Use the number of points the material has.
- No emoji or exclamation marks. Em dashes rarely: a comma or a full stop usually does better.
- A change names its comparison: "+12% vs last month".
- A claim nobody can check gets confirmed with the user or cut.

## Images

- Each image shows something true about the subject: the product, the place, the people, the object.
- No blobs, orbs, nebulas, floating cubes, holograms, glowing brains or robots, unless the subject is one.
- No gradients, glows or decorative shapes.
- No text, fake logos or fake interface inside an image.
- One subject per image, one visual style for the whole deck.
- No suitable image: keep the placeholder and list it for the user.

## Charts and figures

- Pick the layout from the data: trend, comparison or a few key numbers.
- One highlighted bar. The others stay muted.
- A stat card holds a label and a number. Nothing added to fill it.

## Rhythm

- Vary layouts. Never use `cards` or `columns` three slides in a row.
- Fill the number of cards the content needs, not the number the layout allows.

## Check

`python scripts/tms_check.py deck.json` flags the mechanical signs (`check_deck.py` still works and
runs its copy rules). Flags are prompts for review, not automatic rewrites. The script cannot judge
whether a title is generic or an image is true, so read every slide as well.

---
Adapted from unslop. See CREDITS.md.
