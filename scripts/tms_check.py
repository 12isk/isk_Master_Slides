"""TMS_Presentation checker: deterministic validation plus flags for editorial review.

    python tms_check.py deck.json                    # structure, content, language flags
    python tms_check.py deck.json --measure          # + real text measurement in Chromium (Playwright)
    python tms_check.py deck.json --exports out.pptx out.pdf pngs/ figma/   # + check rendered files
    python tms_check.py deck.json --json report.json # also write the findings as JSON

Levels
    ERROR   deterministic failure: must be fixed before delivery (exit code 1)
    WARN    probable problem: fix, or justify in the audit
    REVIEW  needs a human/agent judgement in context (editorial flags). Never auto-rewrite.
    INFO    facts worth knowing (placeholders left, fonts substituted, ...)

The checker never edits deck.json. Language flags point at text to re-read with
reference/editorial-review.md; many are fine in context.
"""
import json
import os
import re
import sys
import tempfile
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tms_layout import CW, H, LAYOUTS, MX, MY, STYLES, W, build_deck, lines_of  # noqa: E402
from tms_theme import PRESETS, _contrast, _hex, _mix, _rgb  # noqa: E402

FONTS_OK = {None, "", "Helvetica Neue LT Pro", "Helvetica Neue", "Helvetica", "Arial", "Inter"}
COMMON = {"name", "notes", "background", "layout", "footer"}
FIELDS = {
    "cover": {"title", "subtitle", "image"},
    "contents": {"items"},
    "divider": {"number", "title", "subtitle"},
    "cards": {"caption", "title", "cards"},
    "columns": {"caption", "title", "items"},
    "split": {"caption", "title", "text", "bullets", "image", "image_width", "image_caption"},
    "image-right": {"caption", "title", "text", "image", "image_caption"},
    "timeline": {"caption", "title", "phases", "ticks", "today_label", "today"},
    "grid": {"caption", "title", "cells"},
    "stats": {"caption", "title", "stats"},
    "chart": {"caption", "title", "bars", "image", "text"},
    "awards": {"caption", "title", "items"},
    "statement": {"caption", "text", "attribution", "size"},
    "contact": {"caption", "lines"},
}
REQUIRED = {"cover": ["title"], "divider": ["title"], "statement": ["text"], "contents": ["items"],
            "cards": ["cards"], "columns": ["items"], "timeline": ["phases"], "grid": ["cells"],
            "stats": ["stats"], "awards": ["items"], "contact": ["lines"]}
MAX_ITEMS = {"cards": ("cards", 4), "stats": ("stats", 4), "grid": ("cells", 12), "awards": ("items", 6)}
DIRECTION_KEYS = ["audience", "purpose", "context", "perspective", "references", "rhythm", "relationship"]
GENERIC_CHARACTER = r"\b(clean|modern|sleek|minimal(ist)?|premium|elegant|professional|épuré|moderne|élégant|minimaliste|professionnel|haut de gamme)\b"

# ---------------------------------------------------------------------------- language flags
# (pattern, label). Matched case-insensitively. They are prompts for review, not bans.
FLAGS = {
    "en": [
        (r"\bmore than (just )?an?\b", "'More than just...' framing"),
        (r"\b(it'?s|it is|this is) not (just|only|merely|simply|about)\b", "'It's not just X, it's Y' contrast"),
        (r"\bnot (just|only|merely) [^.,;]{1,50}, but\b", "'Not just X, but Y' contrast"),
        (r",\s+(and\s+)?not\s+(a|an|the|just)\b", "'X, not Y' contrast: useful or reflex?"),
        (r"\bin today'?s (fast[- ]paced|digital|modern|ever[- ]changing|world)\b", "Empty scene-setting opener"),
        (r"\bin a world where\b", "Empty scene-setting opener"),
        (r"\bat the (intersection|crossroads) of\b", "'At the intersection of' cliché"),
        (r"\b(redefin|reimagin|revolutioni[sz]|transform)\w* (the|how|what|our|your)\b", "Generic transformation claim"),
        (r"\b(seamless(ly)?|unlock\w*|supercharg\w*|empower\w*|leverag\w*|unleash\w*|harness\w*|elevat\w*)\b", "Hype verb or adjective"),
        (r"\b(cutting[- ]edge|state[- ]of[- ]the[- ]art|next[- ]level|world[- ]class|game[- ]chang\w*|best[- ]in[- ]class)\b", "Unsubstantiated superlative"),
        (r"\b(innovative|innovation|transformative|holistic|synerg\w*|robust|ecosystem|journey|landscape|tapestry|delve|paradigm)\b", "Abstract buzzword: say the concrete thing"),
        (r"^(in this presentation|this presentation (will|aims)|let'?s (take a look|dive|explore)|welcome( to)?)\b", "Empty introduction"),
        (r"\b(it is|it's) (important|worth noting|crucial|essential) (to note )?that\b", "Throat-clearing phrase"),
        (r"^(in conclusion|to sum up|in summary|ultimately|all in all)\b", "Formulaic conclusion"),
        (r"\b(studies|experts|research|data) (show|shows|suggest|suggests|prove|proves)\b", "Unattributed claim: name the source"),
        (r"\b(let'?s (build|shape|create|make)|join (us|the movement)|get started|the future is (now|here)|together,? we (can|will))\b", "Generic call to action"),
        (r"\b(passionate|exciting|amazing|incredible|unparalleled|unique)\b", "Enthusiasm word: is it earned?"),
    ],
    "fr": [
        (r"\bplus qu['’]une? (simple )?", "Tournure 'Plus qu'un...'"),
        (r"\bce n['’]est pas (seulement|juste|simplement|qu['’]une?)\b", "Contraste 'Ce n'est pas X, c'est Y'"),
        (r"\b(pas|non) (seulement|juste|simplement) [^.,;]{1,50}, mais\b", "Contraste 'Pas seulement X, mais Y'"),
        (r"\bnon seulement\b", "Contraste 'Non seulement... mais'"),
        (r",\s+(et\s+)?pas\s+(un|une|des|le|la|les|du|de|d['’]un|d['’]une)\b", "Contraste 'X, pas Y' : utile ou réflexe ?"),
        (r"\b(dans un monde (en (constante|perpétuelle) (évolution|mutation)|où)|à l['’](heure|ère) (du|de la|des) (numérique|digital)|dans le contexte actuel|aujourd['’]hui plus que jamais)\b", "Ouverture de remplissage"),
        (r"\b(au carrefour|à la croisée) (de|du|des)\b", "Cliché 'au carrefour de'"),
        (r"\b(redéfini\w*|réinvent\w*|révolutionn\w*|transform\w*) (le|la|les|l['’]|notre|votre|nos|vos)\b", "Promesse de transformation générique"),
        (r"\b(expérience (fluide|unique|immersive|inoubliable|sans couture)|sans couture|fluidifier)\b", "'Expérience fluide' et assimilés"),
        (r"\b(innovant\w*|innovation|disrupt\w*|incontournable\w*|de pointe|holistique|synergie\w*|écosystème|valeur ajoutée|levier\w*|pépite\w*|boost\w*)\b", "Mot-valise abstrait : dire la chose concrète"),
        (r"^(dans cette présentation|cette présentation (vise|a pour but|va)|bienvenue|nous allons (voir|découvrir|présenter))\b", "Introduction vide"),
        (r"\bil est (important|essentiel|crucial|intéressant) de (noter|souligner|rappeler)\b", "Formule de remplissage"),
        (r"^(en conclusion|pour conclure|en résumé|en somme|au final)\b", "Conclusion formulaire"),
        (r"\b(les études|des études|les experts|la recherche|les données) (montrent|montre|prouvent|prouve|suggèrent)\b", "Affirmation sans source : nommer la source"),
        (r"\b(ensemble,? (construisons|créons|inventons|changeons|bâtissons)|rejoignez[- ]nous|l['’]avenir (commence|est) (maintenant|ici|aujourd['’]hui)|passez à l['’]action)\b", "Appel à l'action générique"),
        (r"\b(passionnant\w*|incroyable\w*|exceptionnel\w*|unique en son genre|véritable\w*|formidable\w*)\b", "Enthousiasme : est-il justifié ?"),
    ],
}
PLACEHOLDER = re.compile(r"(lorem|ipsum|\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX+\b|\{\{|\}\}|\[[^\]]{0,40}\]|<[^>]{1,40}>|"
                         r"\bplaceholder\b|à compléter|à définir|\btitre ici\b|your (text|title) here|"
                         r"\bsample text\b|example\.com|\?\?\?|N\s*=\s*\?)", re.I)
RESIDUE = re.compile(r"(\bas an ai\b|en tant qu['’]ia|\bclaude\b|\bchatgpt\b|\bgpt-\d|\bprompt\b|\bLLM\b|"
                     r"\bdebug\b|\bdeck\.json\b|\btms_\w+\.py\b|\bthe user\b|\bl['’]utilisateur\b)", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⭕←-⇿✅✨]")
STOP = set("""the a an and or of to in on for with is are be this that from by as at it its our your their we you they
le la les un une des du de et ou à au aux en dans pour par sur avec est sont ce cette ces qui que quoi il elle on nous vous ils
leur leurs son sa ses plus pas ne se sans entre mais aussi comme tout tous très bien fait faire être avoir""".split())


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, code, slide, msg, field=None):
        self.items.append({"level": level, "code": code, "slide": slide, "field": field, "message": msg})

    def count(self, level):
        return sum(1 for i in self.items if i["level"] == level)


def valid_colour(v):
    if not isinstance(v, str):
        return False
    if v.strip().lower() in PRESETS:
        return True
    return bool(re.fullmatch(r"#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", v.strip()))


def texts_of(d):
    """(field path, text, role) for every audience-facing string of a slide."""
    out = []

    def add(path, v, role):
        if isinstance(v, str) and v.strip():
            out.append((path, v, role))
    for k in ("title", "subtitle", "caption", "text", "attribution", "today_label", "image_caption"):
        add(k, d.get(k), "title" if k == "title" else ("label" if k in ("caption", "today_label") else "body"))
    for i, b in enumerate(d.get("bullets") or []):
        add(f"bullets[{i}]", b, "label")
    for i, ln in enumerate(d.get("lines") or []):
        add(f"lines[{i}]", ln, "label")
    for i, t in enumerate(d.get("ticks") or []):
        add(f"ticks[{i}]", t, "label")
    for grp in ("cards", "items", "stats", "bars", "phases", "cells"):
        for i, c in enumerate(d.get(grp) or []):
            if isinstance(c, str):
                add(f"{grp}[{i}]", c, "label")
                continue
            if not isinstance(c, dict):
                continue
            for k, v in c.items():
                if k in ("image", "done", "weight", "highlight", "trend", "number") or not isinstance(v, str):
                    if k == "bullets" and isinstance(v, list):
                        for j, b in enumerate(v):
                            add(f"{grp}[{i}].bullets[{j}]", b, "label")
                    continue
                add(f"{grp}[{i}].{k}", v, "body" if k == "text" else "label")
    return out


def words(t):
    return [w for w in re.findall(r"[\wÀ-ÿ’']+", t.lower()) if len(w) > 3 and w not in STOP]


# ---------------------------------------------------------------------------- deck checks
def check_structure(deck, rep, base):
    if not isinstance(deck.get("slides"), list) or not deck["slides"]:
        rep.add("ERROR", "deck.no_slides", 0, "deck.json has no 'slides' list")
        return False
    for k in ("background", "accent"):
        if deck.get(k) not in (None, "") and not valid_colour(deck[k]):
            rep.add("ERROR", "colour.invalid", 0, f"'{k}' is not a preset or hex colour: {deck[k]!r}", k)
    if deck.get("font") not in FONTS_OK:
        rep.add("WARN", "type.unexpected_font", 0,
                f"font {deck['font']!r} is outside the TMS family and its fallbacks", "font")
    if deck.get("lang") not in ("fr", "en"):
        rep.add("INFO", "deck.lang", 0, f"lang is {deck.get('lang')!r}; language flags cover fr and en only")
    for i, d in enumerate(deck["slides"], 1):
        if not isinstance(d, dict):
            rep.add("ERROR", "slide.invalid", i, "slide is not an object")
            continue
        lay = d.get("layout")
        if lay not in LAYOUTS:
            rep.add("ERROR", "layout.unknown", i, f"unknown layout {lay!r}; use one of {sorted(LAYOUTS)}", "layout")
            continue
        extra = set(d) - FIELDS[lay] - COMMON
        if extra:
            rep.add("WARN", "field.unknown", i, f"{lay}: fields not used by this layout: {sorted(extra)}")
        for f in REQUIRED.get(lay, []):
            if not d.get(f):
                rep.add("ERROR", "field.missing", i, f"{lay} needs '{f}'", f)
        if lay in MAX_ITEMS:
            f, n = MAX_ITEMS[lay]
            if len(d.get(f) or []) > n:
                rep.add("ERROR", "field.truncated", i,
                        f"{lay} shows at most {n} {f}; {len(d[f])} given, the rest would be silently dropped", f)
        if lay == "columns" and len(d.get("items") or []) > 6:
            rep.add("WARN", "field.too_many", i, "columns holds 3-6 items; split the slide", "items")
        if d.get("background") and not valid_colour(d["background"]):
            rep.add("ERROR", "colour.invalid", i, f"slide background is not a colour: {d['background']!r}", "background")
        if lay == "chart":
            bars = d.get("bars") or []
            if not bars and not d.get("image"):
                rep.add("ERROR", "field.missing", i, "chart needs 'bars' or 'image'")
            for j, b in enumerate(bars):
                if not isinstance(b.get("value"), (int, float)):
                    rep.add("ERROR", "chart.value", i, f"bar {j + 1} has no numeric value", f"bars[{j}]")
            if sum(1 for b in bars if b.get("highlight")) > 1:
                rep.add("WARN", "colour.accent", i, "more than one highlighted bar: one emphasis per chart")
        if not texts_of(d) and lay not in ("cover",):
            rep.add("ERROR", "slide.empty", i, "slide has no text content")
        # images
        for path, src in images_of(d):
            full = src if os.path.isabs(src) else os.path.join(base, src)
            if not os.path.exists(full):
                rep.add("ERROR", "image.missing", i, f"image not found: {src}", path)
    return True


def images_of(d):
    out = []
    if isinstance(d.get("image"), str) and d["image"]:
        out.append(("image", d["image"]))
    for grp in ("cards", "items"):
        for j, c in enumerate(d.get(grp) or []):
            if isinstance(c, dict) and isinstance(c.get("image"), str) and c["image"]:
                out.append((f"{grp}[{j}].image", c["image"]))
    return out


def check_direction(deck, rep):
    dr = deck.get("direction")
    if not isinstance(dr, dict):
        rep.add("WARN", "direction.missing", 0,
                "no 'direction' block: write the art direction before the slides (reference/art-direction.md)")
        return
    missing = [k for k in DIRECTION_KEYS if not str(dr.get(k) or "").strip()]
    if missing:
        rep.add("WARN", "direction.incomplete", 0, f"direction is missing: {', '.join(missing)}")
    blob = " ".join(str(v) for v in dr.values())
    m = re.search(GENERIC_CHARACTER, blob, re.I)
    if m:
        rep.add("REVIEW", "direction.generic", 0,
                f"direction uses '{m.group(0)}', a word that fits every template: name what is specific")


def check_built(deck, rep, base):
    """Geometry from the layout engine (estimated text metrics)."""
    try:
        built = build_deck(json.loads(json.dumps(deck)), base)
    except Exception as e:  # noqa: BLE001
        rep.add("ERROR", "engine.failed", 0, f"layout engine failed: {e}")
        return None
    for sl in built["slides"]:
        i = sl["index"]
        for s in sl["shapes"]:
            name = s.get("name") or s["type"]
            if s["type"] == "text" and name in ("Image caption", "Badge number"):
                continue
            x2, y2 = s["x"] + s["w"], s["y"] + s["h"]
            if s["x"] < MX - 0.5 or s["y"] < MY - 0.5 or x2 > W - MX + 0.5 or y2 > H - MY + 0.5:
                lvl = "ERROR" if s["type"] == "text" else "WARN"
                rep.add(lvl, "bounds.outside", i,
                        f"'{name}' leaves the 44/40 safe area (x {s['x']:.0f}-{x2:.0f}, y {s['y']:.0f}-{y2:.0f})")
            if s["type"] == "text" and s["style"] == "H2" and name == "Title":
                n = lines_of(s.get("text", ""), "H2", s["w"])
                if n > 3:
                    rep.add("ERROR", "type.title_lines", i, f"title runs to about {n} lines (max 3): edit it")
        # text-on-text collisions (estimated)
        ts = [s for s in sl["shapes"] if s["type"] == "text"]
        for a in range(len(ts)):
            for b in range(a + 1, len(ts)):
                if overlap(ts[a], ts[b]) > 40:
                    rep.add("ERROR", "layout.overlap", i,
                            f"'{ts[a].get('name')}' and '{ts[b].get('name')}' overlap (estimated): cut text or split")
    return built


def overlap(a, b):
    dx = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    dy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return dx * dy if dx > 0 and dy > 0 else 0


def check_images(deck, rep, base, built):
    try:
        from PIL import Image
    except ImportError:
        rep.add("INFO", "image.unchecked", 0, "Pillow missing: image resolution not checked")
        return
    if not built:
        return
    placeholders = []
    for sl in built["slides"]:
        for s in sl["shapes"]:
            if s["type"] != "image":
                continue
            if not s.get("src"):
                placeholders.append(f"{sl['index']} ({s.get('name')})")
                continue
            if not os.path.exists(s["src"]):
                continue
            try:
                with Image.open(s["src"]) as im:
                    iw, ih = im.size
            except Exception:  # noqa: BLE001
                rep.add("ERROR", "image.unreadable", sl["index"], f"cannot open image {s['src']}")
                continue
            box, img = s["w"] / s["h"], iw / ih
            scale = max(s["w"] / iw, s["h"] / ih)  # cover scaling
            if scale > 2:
                rep.add("ERROR", "image.low_res", sl["index"],
                        f"{os.path.basename(s['src'])} is {iw}x{ih}, upscaled x{scale:.1f} in a {s['w']:.0f}x{s['h']:.0f} box")
            elif scale > 1.15:
                rep.add("WARN", "image.low_res", sl["index"],
                        f"{os.path.basename(s['src'])} is {iw}x{ih}, upscaled x{scale:.1f} (soft at full screen)")
            kept = min(box, img) / max(box, img)
            if kept < 0.6:
                rep.add("REVIEW", "image.crop", sl["index"],
                        f"{os.path.basename(s['src'])}: only {kept:.0%} of the image survives the crop; check the subject")
    if placeholders:
        rep.add("INFO", "image.placeholder", 0, "grey placeholders remain on slides: " + ", ".join(placeholders))


def check_theme(deck, rep):
    seen = {deck.get("background", "white")} | {d.get("background") for d in deck["slides"] if isinstance(d, dict) and d.get("background")}
    for bg in seen:
        if not valid_colour(bg):
            continue
        b = _rgb(_hex(bg))
        fg = (0, 0, 0) if _contrast(b, (0, 0, 0)) >= _contrast(b, (1, 1, 1)) else (1, 1, 1)
        c1, c2 = _contrast(b, fg), _contrast(b, _mix(b, fg, 0.5))
        if c1 < 4.5:
            rep.add("WARN", "colour.contrast", 0, f"{_hex(bg)}: primary text contrast {c1:.1f}:1 (< 4.5)")
        if c2 < 3:
            rep.add("WARN", "colour.contrast", 0,
                    f"{_hex(bg)}: 50% secondary text contrast {c2:.1f}:1 (< 3). Captions may be hard to read projected")


def check_content(deck, rep):
    lang = deck.get("lang") if deck.get("lang") in FLAGS else "en"
    flags = [(re.compile(p, re.I | re.M), lab) for p, lab in FLAGS[lang]]
    slides = deck["slides"]
    all_titles, title_end, em_total, apos, pct, sent_seen = [], Counter(), 0, Counter(), Counter(), {}
    triads = []
    for i, d in enumerate(slides, 1):
        if not isinstance(d, dict):
            continue
        tx = texts_of(d)
        lay = d.get("layout")
        for path, t, role in tx:
            if PLACEHOLDER.search(t):
                rep.add("ERROR", "residue.placeholder", i, f"placeholder-like text: {t[:60]!r}", path)
            if RESIDUE.search(t):
                rep.add("WARN", "residue.production", i, f"production or agent wording in audience text: {t[:60]!r}", path)
            if EMOJI.search(t) and not (path.startswith("stats") or "▲" in t or "▼" in t):
                rep.add("ERROR", "type.emoji", i, f"emoji or pictograph in text: {t[:40]!r}", path)
            if "!" in t:
                rep.add("WARN", "copy.exclamation", i, f"exclamation mark: {t[:60]!r}", path)
            if "  " in t:
                rep.add("WARN", "type.double_space", i, "double space", path)
            if re.search(r"\b[A-ZÀ-Ý]{5,}\b", t) and not re.fullmatch(r"[A-Z0-9 .&-]{1,12}", t.strip()):
                rep.add("REVIEW", "type.caps", i, f"word in capitals ({re.search(r'[A-ZÀ-Ý]{5,}', t).group(0)}): acronym or shouting?", path)
            if re.search(r"(\.\.\.|…)", t):
                rep.add("REVIEW", "copy.ellipsis", i, f"ellipsis: {t[:60]!r}", path)
            em = t.count("—")
            em_total += em
            if em > 1:
                rep.add("REVIEW", "copy.em_dash", i, f"{em} em dashes in one text", path)
            if " - " in t:
                rep.add("REVIEW", "type.hyphen_dash", i, "hyphen used as a dash ( - ): use an en dash, a comma or a full stop", path)
            apos.update({"straight": t.count("'"), "curly": t.count("’")})
            pct.update({"spaced": len(re.findall(r"\d[   ]%", t)), "tight": len(re.findall(r"\d%", t))})
            for rx, lab in flags:
                m = rx.search(t)
                if m:
                    rep.add("REVIEW", "lang.pattern", i, f"{lab}: “{m.group(0).strip()}” in {t[:70]!r}", path)
            if re.fullmatch(r"\s*[\wÀ-ÿ’'-]+\.\s+[\wÀ-ÿ’'-]+\.\s+[\wÀ-ÿ’'-]+\.?\s*", t):
                rep.add("REVIEW", "lang.triad", i, f"three one-word sentences: {t!r}", path)
            if re.fullmatch(r"[^,\n]+, [^,\n]+,? (and|et) [^,\n]+", t.strip().rstrip(".")) and role != "label":
                triads.append(i)
            for sentence in re.split(r"(?<=[.?!])\s+", t):
                key = sentence.strip().lower()
                if len(key) > 25:
                    if key in sent_seen and sent_seen[key] != i:
                        rep.add("WARN", "copy.repeated_sentence", i, f"sentence already used on slide {sent_seen[key]}: {sentence[:60]!r}", path)
                    sent_seen.setdefault(key, i)
            if role == "label" and len(t) > 18 and t.rstrip().endswith(".") and not path.startswith("lines"):
                rep.add("REVIEW", "type.label_period", i, "short label or bullet ends with a full stop", path)
        title = d.get("title") if lay not in ("cover", "divider") else None
        if isinstance(title, str) and title.strip():
            all_titles.append((i, title))
            t = title.strip()
            title_end["period" if t.endswith(".") else ("question" if t.endswith("?") else "none")] += 1
            if t.endswith(":"):
                rep.add("WARN", "copy.title_colon", i, "title ends with a colon", "title")
            elif ":" in t:
                rep.add("REVIEW", "copy.title_colon", i, "'Label: statement' title. Would the statement alone be stronger?", "title")
            body = " ".join(x[1] for x in tx if x[2] == "body" and x[0] != "title")
            tw, bw = set(words(t)), set(words(body))
            if len(tw) >= 3 and len(tw & bw) / len(tw) >= 0.6:
                rep.add("REVIEW", "copy.restates_title", i, "body text repeats most of the title's words: say something new", "text")
        # length rules
        for c in d.get("cards") or []:
            if isinstance(c, dict) and len(c.get("text") or "") > 140:
                rep.add("WARN", "copy.card_long", i, f"card text {len(c['text'])} chars (aim <= 120): edit, don't shrink", "cards")
            if isinstance(c, dict) and len(c.get("bullets") or []) > 5:
                rep.add("WARN", "copy.bullets", i, "more than 5 bullets in a card", "cards")
        if len(d.get("bullets") or []) > 5:
            rep.add("WARN", "copy.bullets", i, "more than 5 bullets", "bullets")
        if lay == "statement" and len(d.get("text") or "") > 140:
            rep.add("WARN", "copy.statement_long", i, "statement over 140 chars: it no longer reads as one idea", "text")
        if lay in ("split", "image-right") and len(d.get("text") or "") > 420:
            rep.add("WARN", "copy.dense", i, f"paragraph of {len(d['text'])} chars next to an image: split or cut", "text")
        nwords = sum(len(x[1].split()) for x in tx)
        if nwords > 90:
            rep.add("WARN", "copy.dense", i, f"{nwords} words on one slide: one idea per slide")
        if lay in ("stats", "chart"):
            blob = " ".join(x[1] for x in tx)
            if re.search(r"(enquête|survey|sondage|répondant|respondent|questionnaire)", blob, re.I) and not re.search(r"\bN\s*=", blob):
                rep.add("WARN", "data.base", i, "survey figures without their base (N = ...)")
    # deck-level language
    if em_total > 3:
        rep.add("REVIEW", "copy.em_dash", 0, f"{em_total} em dashes in the deck: prefer commas, full stops or colons sparingly")
    if apos["straight"] and apos["curly"]:
        rep.add("REVIEW", "type.apostrophes", 0, f"mixed apostrophes (' x{apos['straight']}, ’ x{apos['curly']}): pick one")
    if pct["spaced"] and pct["tight"]:
        rep.add("REVIEW", "type.percent", 0, "mixed '82%' and '82 %' formats: pick one")
    if len([e for e in title_end.values() if e]) > 1 and title_end["period"] and title_end["none"]:
        rep.add("REVIEW", "type.title_punct", 0,
                f"titles mix final full stops ({title_end['period']}) and none ({title_end['none']}): pick one")
    if len(triads) >= 3:
        rep.add("REVIEW", "lang.rule_of_three", 0, f"'X, Y and Z' lists on slides {triads}: is three always the right number?")
    opens = Counter(" ".join(words(t)[:1]) for _, t in all_titles if words(t))
    for w, n in opens.items():
        if n >= 3 and w:
            rep.add("REVIEW", "lang.repetition", 0, f"{n} titles start with '{w}'")
    vocab = Counter(w for _, t in all_titles for w in set(words(t)))
    for w, n in vocab.items():
        if n >= 4 and n >= len(all_titles) * 0.3:
            rep.add("REVIEW", "lang.repetition", 0, f"'{w}' appears in {n} titles")
    # notes residue
    for i, d in enumerate(slides, 1):
        if isinstance(d, dict) and d.get("notes") and (RESIDUE.search(d["notes"]) or PLACEHOLDER.search(d["notes"])):
            rep.add("WARN", "residue.notes", i, "speaker notes contain agent or placeholder wording")


def check_sequence(deck, rep):
    slides = [d for d in deck["slides"] if isinstance(d, dict)]
    lays = [d.get("layout") for d in slides]
    n = len(lays)
    run = 1
    for i in range(1, n):
        run = run + 1 if lays[i] == lays[i - 1] else 1
        if run == 3:
            rep.add("REVIEW", "rhythm.repeat", i + 1, f"three '{lays[i]}' slides in a row: vary scale or function")
    c = Counter(lays)
    if n >= 6:
        splitish = c["split"] + c["image-right"]
        if splitish / n > 0.35:
            rep.add("REVIEW", "rhythm.split", 0, f"{splitish} of {n} slides are text-beside-image splits")
        if (c["cards"] + c["columns"]) / n > 0.35:
            rep.add("REVIEW", "rhythm.cards", 0, f"{c['cards'] + c['columns']} of {n} slides are rows of equal cards/columns")
        if (c["stats"] + c["grid"] + c["chart"]) / n > 0.5:
            rep.add("REVIEW", "rhythm.dashboard", 0, "over half the deck is stats/grid/chart: it may read as a dashboard")
    if c["contents"] and (n < 10 or len((slides[lays.index("contents")].get("items") or [])) < 3):
        rep.add("REVIEW", "narrative.contents", lays.index("contents") + 1,
                "contents slide in a short deck or with under 3 chapters: is it useful to this audience?")
    div = [i for i, l in enumerate(lays) if l == "divider"]
    for a, b in zip(div, div[1:] + [n]):
        if b - a - 1 < 2:
            rep.add("REVIEW", "narrative.divider", a + 1, "chapter divider followed by fewer than 2 slides: let the caption carry the chapter")
    if div and len(div) > n / 4:
        rep.add("REVIEW", "narrative.divider", 0, f"{len(div)} dividers in {n} slides interrupt the narrative")
    if n >= 4:
        dens = [sum(len(x[1].split()) for x in texts_of(d)) for d in slides]
        if max(dens) - min(dens) < 15:
            rep.add("REVIEW", "rhythm.flat", 0, f"every slide carries {min(dens)}-{max(dens)} words: no change of pace")
    if lays and lays[-1] == "statement" and n > 3:
        rep.add("REVIEW", "narrative.closing", n, "deck ends on a statement: is it earned by the slides before it?")
    names = [d.get("name") for d in slides]
    if any(names) and not all(names):
        rep.add("REVIEW", "naming.partial", 0, "some slides have a 'name', others not: name all or none")
    dup = [k for k, v in Counter(x for x in names if x).items() if v > 1]
    if dup:
        rep.add("WARN", "naming.duplicate", 0, f"duplicate slide names: {dup}")
    for i, nm in enumerate(names, 1):
        if nm and re.search(r"(copy|untitled|frame \d+|rectangle|sans titre|test)", nm, re.I):
            rep.add("WARN", "naming.residue", i, f"slide name looks like a leftover: {nm!r}")


# ---------------------------------------------------------------------------- measured checks
MEASURE_JS = r"""
() => {
  const out = [];
  document.documentElement.style.setProperty('--k', 1);
  document.querySelectorAll('.slide').forEach((sl, si) => {
    const r0 = sl.getBoundingClientRect();
    const boxes = [];
    sl.querySelectorAll('.t,.r').forEach(el => {
      const r = el.getBoundingClientRect();
      const b = {name: el.dataset.name, text: el.classList.contains('t'), img: el.classList.contains('i'),
                 style: el.dataset.style || '', x: r.left - r0.left, y: r.top - r0.top, w: r.width, h: r.height,
                 est: parseFloat(el.dataset.h || '0'), sw: el.scrollWidth, cw: el.clientWidth};
      if (b.text) {
        const tops = []; const paras = []; let para = 0;
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        let n; while ((n = walker.nextNode())) {
          const re = /\S+|\n/g; let m;
          while ((m = re.exec(n.data))) {
            if (m[0] === '\n') { para++; continue; }
            const rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
            const rr = rg.getClientRects(); if (rr.length) { tops.push(Math.round(rr[0].top)); paras.push([para, m[0]]); }
          }
        }
        b.lines = new Set(tops).size;
        // a widow: the last line of a paragraph holds one word although the paragraph has several
        b.widows = [];
        const byPara = {};
        paras.forEach(([p, w], k) => { (byPara[p] = byPara[p] || []).push([tops[k], w]); });
        Object.values(byPara).forEach(ws => {
          const last = ws[ws.length - 1][0];
          const onLast = ws.filter(x => x[0] === last);
          if (ws.length > 1 && onLast.length === 1 && new Set(ws.map(x => x[0])).size > 1) b.widows.push(onLast[0][1]);
        });
      }
      boxes.push(b);
    });
    out.push({index: si + 1, boxes});
  });
  return out;
}
"""


def check_measured(deck_path, rep):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        rep.add("INFO", "measure.unavailable", 0, "Playwright not installed: real text measurement skipped")
        return
    from render_html import render
    tmp = os.path.join(tempfile.mkdtemp(prefix="tms_check_"), "measure.html")
    render(deck_path, tmp)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 2000, "height": 1200})
        pg.goto("file:///" + os.path.abspath(tmp).replace("\\", "/"))
        pg.wait_for_timeout(300)
        fonts = pg.evaluate("""() => { const c = document.createElement('canvas').getContext('2d');
            const m = f => { c.font = '40px ' + f; return c.measureText('Hamburgefonstiv 0123').width; };
            return m("'Helvetica Neue LT Pro', monospace") !== m('monospace'); }""")
        data = pg.evaluate(MEASURE_JS)
        b.close()
    if not fonts:
        rep.add("INFO", "type.font_substituted", 0,
                "Helvetica Neue LT Pro is not installed here: measurements use the fallback font")
    for sl in data:
        i = sl["index"]
        boxes = sl["boxes"]
        for bx in boxes:
            if not bx["text"]:
                continue
            nm = bx["name"]
            inside_img = nm in ("Image caption", "Badge number")
            if not inside_img and (bx["x"] < MX - 1 or bx["x"] + bx["w"] > W - MX + 1 or bx["y"] < MY - 1 or bx["y"] + bx["h"] > H - MY + 1):
                rep.add("ERROR", "measure.overflow", i, f"'{nm}' renders outside the safe area (bottom at {bx['y'] + bx['h']:.0f})")
            if bx["sw"] > bx["cw"] + 2:
                rep.add("WARN", "measure.word_too_wide", i, f"a word in '{nm}' is wider than its box")
            if nm == "Title" and bx["style"] == "H2" and bx["lines"] > 3:
                rep.add("ERROR", "measure.title_lines", i, f"title renders on {bx['lines']} lines (max 3)")
            if bx["style"] in ("H1", "H2", "H3", "H4") and bx.get("widows"):
                rep.add("REVIEW", "type.widow", i, f"'{nm}' leaves one word alone on a line ({', '.join(bx['widows'])}): rebalance with \\n")
        # collisions between real text boxes, and text running into images it does not belong to
        ts = [b for b in boxes if b["text"] and b["name"] not in ("Image caption", "Badge number")]
        imgs = [b for b in boxes if b["img"]]
        for a in range(len(ts)):
            for c in range(a + 1, len(ts)):
                if overlap(_xywh(ts[a]), _xywh(ts[c])) > 40:
                    rep.add("ERROR", "measure.overlap", i, f"'{ts[a]['name']}' collides with '{ts[c]['name']}'")
            for im in imgs:
                if overlap(_xywh(ts[a]), _xywh(im)) > 40:
                    rep.add("ERROR", "measure.text_on_image", i, f"'{ts[a]['name']}' runs into '{im['name']}'")


def _xywh(b):
    return {"x": b["x"], "y": b["y"], "w": b["w"], "h": b["h"]}


# ---------------------------------------------------------------------------- exported files
def check_exports(paths, n, rep):
    for p in paths:
        if not os.path.exists(p):
            rep.add("ERROR", "export.missing", 0, f"export not found: {p}")
            continue
        low = p.lower()
        try:
            if low.endswith(".pptx"):
                from pptx import Presentation
                prs = Presentation(p)
                if len(prs.slides) != n:
                    rep.add("ERROR", "export.count", 0, f"{p}: {len(prs.slides)} slides, deck has {n}")
                fonts = {r.font.name for s in prs.slides for sh in s.shapes if sh.has_text_frame
                         for para in sh.text_frame.paragraphs for r in para.runs}
                if fonts - FONTS_OK:
                    rep.add("WARN", "export.fonts", 0, f"{p}: unexpected fonts {sorted(fonts - FONTS_OK)}")
                bold = any(r.font.bold or r.font.italic for s in prs.slides for sh in s.shapes if sh.has_text_frame
                           for para in sh.text_frame.paragraphs for r in para.runs)
                if bold:
                    rep.add("WARN", "export.emphasis", 0, f"{p}: bold or italic runs found")
            elif low.endswith(".pdf"):
                with open(p, "rb") as f:
                    raw = f.read()
                if not raw.startswith(b"%PDF"):
                    rep.add("ERROR", "export.broken", 0, f"{p} is not a PDF")
                pages = len(re.findall(rb"/Type\s*/Page[^s]", raw))
                if pages and pages != n:
                    rep.add("ERROR", "export.count", 0, f"{p}: {pages} pages, deck has {n}")
            elif low.endswith(".html"):
                with open(p, encoding="utf-8") as f:
                    doc = f.read()
                k = doc.count('<section class="slide"')
                if k != n:
                    rep.add("ERROR", "export.count", 0, f"{p}: {k} slides, deck has {n}")
            elif os.path.isdir(p):
                pngs = sorted(x for x in os.listdir(p) if x.lower().endswith(".png") and x.startswith("slide-"))
                jsons = sorted(x for x in os.listdir(p) if x.lower().endswith(".json") and x.startswith("slide-"))
                if pngs:
                    from PIL import Image
                    if len(pngs) != n:
                        rep.add("ERROR", "export.count", 0, f"{p}: {len(pngs)} PNGs, deck has {n}")
                    for x in pngs:
                        with Image.open(os.path.join(p, x)) as im:
                            if im.size[0] * 9 != im.size[1] * 16:
                                rep.add("ERROR", "export.size", 0, f"{x} is {im.size}, not 16:9")
                if jsons:
                    if len(jsons) != n:
                        rep.add("ERROR", "export.count", 0, f"{p}: {len(jsons)} Figma payloads, deck has {n}")
                    fams = set()
                    for x in jsons:
                        with open(os.path.join(p, x), encoding="utf-8") as f:
                            item = json.load(f)
                        stack = [item]
                        while stack:
                            node = stack.pop()
                            stack.extend(node.get("children", []))
                            if node.get("fontFamily"):
                                fams.add((node["fontFamily"], node.get("fontStyle")))
                            if node.get("imageUrl") and not os.path.exists(node["imageUrl"]):
                                rep.add("ERROR", "export.image", 0, f"{x}: image path missing {node['imageUrl']}")
                    if len(fams) > 1:
                        rep.add("WARN", "export.fonts", 0, f"{p}: several font styles {sorted(fams)}")
                if not pngs and not jsons:
                    rep.add("WARN", "export.empty", 0, f"{p}: no slide-NN.png or slide-NN.json inside")
        except Exception as e:  # noqa: BLE001
            rep.add("ERROR", "export.broken", 0, f"{p}: cannot read ({e})")


# ---------------------------------------------------------------------------- main
def run(deck_path, measure=False, exports=None):
    rep = Report()
    base = os.path.dirname(os.path.abspath(deck_path))
    try:
        with open(deck_path, encoding="utf-8") as f:
            deck = json.load(f)
    except Exception as e:  # noqa: BLE001
        rep.add("ERROR", "deck.json", 0, f"cannot parse deck.json: {e}")
        return rep, None
    if not check_structure(deck, rep, base):
        return rep, deck
    check_direction(deck, rep)
    check_theme(deck, rep)
    built = check_built(deck, rep, base)
    check_images(deck, rep, base, built)
    check_content(deck, rep)
    check_sequence(deck, rep)
    if measure and not rep.count("ERROR"):
        check_measured(deck_path, rep)
    if exports:
        check_exports(exports, len(deck["slides"]), rep)
    return rep, deck


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(2)
    exports = []
    if "--exports" in a:
        k = a.index("--exports") + 1
        while k < len(a) and not a[k].startswith("--"):
            exports.append(a[k])
            k += 1
    rep, deck = run(a[0], "--measure" in a, exports)
    order = {"ERROR": 0, "WARN": 1, "REVIEW": 2, "INFO": 3}
    for it in sorted(rep.items, key=lambda x: (order[x["level"]], x["slide"])):
        where = "deck" if not it["slide"] else f"slide {it['slide']:02d}"
        fld = f" [{it['field']}]" if it.get("field") else ""
        print(f"{it['level']:<6} {where}{fld} {it['code']}: {it['message']}")
    print(f"\n{rep.count('ERROR')} errors, {rep.count('WARN')} warnings, {rep.count('REVIEW')} to review, "
          f"{rep.count('INFO')} info")
    if "--json" in a:
        with open(a[a.index("--json") + 1], "w", encoding="utf-8") as f:
            json.dump(rep.items, f, ensure_ascii=False, indent=1)
    sys.exit(1 if rep.count("ERROR") else 0)


if __name__ == "__main__":
    main()
