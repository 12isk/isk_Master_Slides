# Editorial review

Load at step 6, after deck.json is written and before the first render. Run
`python scripts/tms_check.py deck.json` first: its `lang.*`, `copy.*` and `type.*` lines point at
text to re-read. They are prompts, not verdicts. Decide each one in context, then edit deck.json by
hand. Never run a blanket find-and-replace on flagged words.

## What the review protects

1. **The facts.** Every figure, date, name, quotation and source matches the user's material
   exactly. Never invent statistics, references, testimonials, history or research findings, and do
   not round or "improve" numbers. A claim with no source is either sourced, softened to what the
   material supports, or cut. List anything you could not verify.
2. **The author's voice and terminology.** Keep the user's words for their own concepts, their level
   of formality, their tutoiement or vouvoiement, their inclusive writing (`répondant·es`) if they use
   it. Editing removes noise; it does not impose a house voice. Two decks by two authors should still
   sound like two people.
3. **The meaning.** Tighten wording, never change what is claimed.

## Read every slide for these patterns

Each pattern below can be legitimate. The test is whether it carries information here.

| Pattern | EN examples | FR examples | Usually better |
|---|---|---|---|
| Empty opener | "In today's fast-paced world", "In a world where" | « Dans un monde en constante évolution », « À l'heure du numérique » | Start with the fact itself |
| Inflated contrast | "It's not just X, it's Y", "More than just a…", "X, not Y" | « Ce n'est pas seulement X, c'est Y », « Plus qu'un… », « X, pas Y » | State Y. Keep the contrast only if someone actually believes X |
| Crossroads cliché | "At the intersection of design and tech" | « Au carrefour de… », « À la croisée de… » | Name the two things and what joins them |
| Transformation claim | "Redefining the future of…", "Reimagining…" | « Réinventer… », « Révolutionner… » | Say what changes, for whom, by how much |
| Hype and superlatives | seamless, unlock, empower, cutting-edge, world-class | expérience fluide, innovant, incontournable, de pointe | The concrete property, or nothing |
| Abstract nouns | innovation, impact, journey, ecosystem, synergy | innovation, écosystème, levier, valeur ajoutée, enjeux | The thing, the number, the person |
| Slogan triad | "Innovation. Impact. Transformation." | « Écouter. Partager. Vibrer. » | One sentence with a verb and a subject |
| Rule of three | Every list has exactly three items | Idem | As many items as the material has |
| Restating the title | Body text repeats the headline | Idem | Body adds the evidence, the reason or the consequence |
| Explanatory heading | "Our solution", "Key takeaways" | « Notre solution », « Ce qu'il faut retenir » | A title that says the takeaway |
| Throat-clearing | "It is important to note that" | « Il est important de souligner que » | Delete it |
| Unattributed authority | "Studies show…", "Experts agree…" | « Les études montrent… » | Name the study, year and base, or cut |
| Enthusiasm | exciting, amazing, passionate, incredible | passionnant, incroyable, véritable | Let the facts carry the energy |
| Generic CTA | "Let's build the future together", "Join us" | « Ensemble, construisons… », « Rejoignez-nous » | The specific ask: a decision, a date, a budget, a contact |
| Formulaic close | "In conclusion…", "To sum up…" | « En conclusion… », « Pour conclure… » | End on the decision or next step |
| Punctuation tics | em dashes in every sentence, "Label: statement" titles, ellipses | idem, plus « : » en cascade | Full stops and plain sentences |

Signs that the deck as a whole was written on autopilot: every title is a noun phrase; titles share
the same opening word; the same three adjectives recur; every slide ends on a short punchy sentence;
paragraphs all have the same length. The checker reports some of these as `lang.repetition` and
`rhythm.flat`.

## Specificity test

For each title, ask: could this sentence appear in a deck about another subject? If yes, rewrite it
with this subject's nouns, numbers or names. "Un besoin réel" is any deck; « 52 % veulent voir plus
souvent les personnes qu'ils connaissent déjà » is this one.

## Language conventions

**French**

- Espace insécable avant `:` `;` `?` `!` et à l'intérieur des guillemets « », or none at all if the
  user's source has none: be consistent across the deck.
- Guillemets français « » for quotations; apostrophe typographique ’ preferred, but one kind only.
- Nombres : `12 000`, `3,5 %`, `1er`, `XXe siècle`; dates `11 décembre 2026`.
- Majuscule au premier mot seulement dans les titres (pas de Title Case à l'anglaise).
- Tiret demi-cadratin « – » pour les intervalles (`2024–2026`), pas de tiret simple entouré d'espaces.

**English**

- Sentence case for titles; no Title Case Unless The User's Brand Uses It.
- `12,000`, `3.5%` (or `3.5 %` if the user writes it that way: consistency first).
- Curly quotes and apostrophes, one kind only. En dash for ranges (`2024–2026`).
- Oxford comma or not, but the same everywhere.

**Both**

- Units always with figures; survey figures always with their base (`N = 28`) and question type.
- Titles: no final colon; a full stop either on all titles or on none.
- Short labels, bullets and captions end without a full stop.
- No exclamation marks, emoji, capitals for emphasis, bold or italic (TMS rule).

## Speaker notes

Notes are for the speaker, not for production. Keep sources, timings and what to say. Remove agent
commentary, instructions, TODOs and anything describing how the deck was generated.

## Output of this step

A corrected deck.json, and in `audit.md` a short list of what was changed and what still needs the
user (unverified figures, missing sources, wording only they can decide).

---

The copy rules (no hype, no unverifiable claims, specific headlines, plain labels) extend the copy
pass of [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky
([@heydamir](https://x.com/heydamir)), CC BY 4.0. Changed: adapted to presentation writing and
extended to French.
