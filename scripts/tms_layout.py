"""TMS_Presentation layout engine.

Turns a deck.json (content + background colour) into absolutely positioned
shapes on a 1920 x 1080 canvas. Every renderer (PowerPoint, HTML/PDF, Figma)
draws these same shapes, so the style is identical everywhere.

    python tms_layout.py deck.json            -> prints shapes JSON
    from tms_layout import build_deck          -> use from another script

Shape types (all units are px on the 1920 x 1080 canvas):
    rect  {x, y, w, h, fill, radius}
    text  {x, y, w, h, style, color, align, text | runs:[{text, color}]}
    image {x, y, w, h, radius, src (path or None), placeholder}
    colours are {"color": "#RRGGBB", "opacity": 0..1}
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tms_theme import theme as make_theme  # noqa: E402

W, H = 1920, 1080
MX, MY = 44, 40              # side margins, top/bottom margins
CW = W - 2 * MX              # 1832 content width
GUTTER = 24                  # text column <-> image
CARD_GAP = 32                # card <-> card
TEXT_COL = 810               # text column in split slides
RADIUS = 15                  # images, cards
PILL = 99                    # pills, badges

# size, line height, letter spacing (% of size)
STYLES = {
    "H1": (100, 112, -3), "H2": (60, 68, -3), "H3": (48, 56, 0),
    "H4": (34, 42, -1), "H5": (28, 32, 0), "H6": (24, 30, 0),
    "XL": (20, 26, 0), "LG": (18, 22, 0), "MD": (16, 20, 0),
    "SM": (14, 18, 0), "XS": (12, 16, 0),
}
CHAR_W = 0.53                # average glyph width / size, Helvetica Neue Medium


def col(c, o=1.0):
    if isinstance(c, dict):
        return {"color": c["color"], "opacity": c.get("opacity", 1.0) * o}
    return {"color": c, "opacity": o}


def lines_of(text, style, width):
    size = STYLES[style][0]
    per_line = max(1, int(width / (size * CHAR_W)))
    n = 0
    for para in str(text).split("\n"):
        words, cur, count = para.split(" "), 0, 1
        for w in words:
            add = len(w) + (1 if cur else 0)
            if cur + add > per_line and cur:
                count, cur = count + 1, len(w)
            else:
                cur += add
        n += count
    return n


def text_h(text, style, width):
    return lines_of(text, style, width) * STYLES[style][1]


class Slide:
    def __init__(self, t, bg=None):
        self.t = t
        self.bg = bg or t["bg"]
        self.shapes = []

    # primitives ---------------------------------------------------------
    def rect(self, x, y, w, h, fill, radius=0, name=None):
        self.shapes.append({"type": "rect", "x": x, "y": y, "w": w, "h": h,
                            "fill": col(fill), "radius": radius, "name": name})

    def text(self, x, y, w, text, style, color, align="left", h=None, name=None, runs=None):
        hh = h if h is not None else text_h(text if runs is None else "".join(r["text"] for r in runs), style, w)
        s = {"type": "text", "x": x, "y": y, "w": w, "h": hh, "style": style,
             "color": col(color), "align": align, "name": name}
        if runs:
            s["runs"] = [{"text": r["text"], "color": col(r["color"])} for r in runs]
        else:
            s["text"] = text
        self.shapes.append(s)
        return hh

    def image(self, x, y, w, h, src=None, radius=RADIUS, name=None, caption=None, number=None):
        self.shapes.append({"type": "image", "x": x, "y": y, "w": w, "h": h, "radius": radius,
                            "src": src, "placeholder": col(self.t["placeholder"]), "name": name})
        if caption:
            self.text(x + 16, y + 12, w - 60, caption, "MD", "#FFFFFF", name="Image caption")
        if number is not None:
            self.rect(x + w - 36, y + 10, 24, 24, "#FFFFFF", PILL, name="Badge")
            self.text(x + w - 36, y + 14, 24, str(number), "XS", "#000000", "center", name="Badge number")

    # building blocks -----------------------------------------------------
    @property
    def fg(self):
        return self.t["text"]

    @property
    def fg2(self):
        return self.t["text_secondary"]

    def header(self, caption=None, title=None, width=TEXT_COL + 200, subtitle=None):
        """Caption (XL 50%) + 6 + title (H2). Returns the y where content may start."""
        y = MY
        if caption:
            y += self.text(MX, y, width, caption, "XL", self.fg2, name="Caption")
        if title:
            if caption:
                y += 6
            y += self.text(MX, y, width, title, "H2", self.fg, name="Title")
        if subtitle:
            y += self.text(MX, y, width, subtitle, "H2", self.fg2, name="Subtitle")
        return y

    def footer(self, lines, x=MX):
        if not lines:
            return
        lh = STYLES["XL"][1]
        y = H - MY - lh * len(lines)
        for i, line in enumerate(lines):
            self.text(x, y + i * lh, 600, line, "XL", self.fg, name="Footer")


def cols(n, width=CW, gap=CARD_GAP, x0=MX):
    w = (width - gap * (n - 1)) / n
    return [(x0 + i * (w + gap), w) for i in range(n)]


# layouts -------------------------------------------------------------------
def L_cover(s, d, deck):
    y = MY
    y += s.text(MX, y, TEXT_COL, d.get("title", deck.get("title", "")), "H1", s.fg, name="Title")
    if d.get("subtitle"):
        s.text(MX, y, TEXT_COL, d["subtitle"], "H1", s.fg2, name="Subtitle")
    s.footer(d.get("footer", deck.get("footer")))
    x = MX + TEXT_COL + GUTTER
    s.image(x, MY, W - MX - x, H - 2 * MY, d.get("image"), name="Cover image")


def L_contents(s, d, deck):
    items = d.get("items") or [c for c in deck.get("chapters", [])]
    y = MY
    for i, it in enumerate(items):
        s.text(MX, y, CW, "", "H1", s.fg, name=f"Chapter {i + 1}",
               runs=[{"text": f"{i + 1:02d} ", "color": s.fg2}, {"text": it, "color": s.fg}])
        y += STYLES["H1"][1]
    s.footer(d.get("footer", deck.get("footer")))


def L_divider(s, d, deck):
    s.text(MX, MY, CW, "", "H1", s.fg, name="Chapter",
           runs=[{"text": f"{d.get('number', '01')} ", "color": s.fg2}, {"text": d.get("title", ""), "color": s.fg}])
    if d.get("subtitle"):
        s.text(MX, MY + 112, CW, d["subtitle"], "H1", s.fg2, name="Subtitle")
    s.footer(d.get("footer", deck.get("footer")))


def L_cards(s, d, deck):
    """Header + 2-4 image cards with title, subtitle, text or bullets."""
    cards = d.get("cards", [])[:4]
    n = max(1, len(cards))
    y0 = s.header(d.get("caption"), d.get("title")) + (60 if d.get("title") else 40)
    has_bullets = any(c.get("bullets") for c in cards)
    img_h = {2: 600, 3: 520, 4: 420}.get(n, 520)
    if has_bullets and not d.get("title"):
        img_h = 515
    # keep the text under the image inside the slide
    longest = 0
    for (x, w), c in zip(cols(n), cards):
        h = 28 + text_h(c.get("title", ""), "H6", w)
        if c.get("subtitle"):
            h += text_h(c["subtitle"], "H6", w)
        if c.get("text"):
            h += 36 + text_h(c["text"], "H6", w)
        if c.get("bullets"):
            h += 36 + len(c["bullets"]) * STYLES["XL"][1]
        longest = max(longest, h)
    img_h = max(200, min(img_h, H - MY - y0 - longest))
    for i, ((x, w), c) in enumerate(zip(cols(n), cards)):
        s.image(x, y0, w, img_h, c.get("image"), name=f"Card {i + 1} image",
                caption=c.get("image_caption"), number=c.get("number"))
        y = y0 + img_h + 28
        y += s.text(x, y, w, c.get("title", ""), "H6" if not has_bullets else "XL", s.fg, name="Card title")
        if c.get("subtitle"):
            y += s.text(x, y, w, c["subtitle"], "H6", s.fg2, name="Card subtitle")
        if c.get("text"):
            y += 36
            y += s.text(x, y, w, c["text"], "H6", s.fg2, name="Card text")
        if c.get("bullets"):
            y += 26
            for b in c["bullets"]:
                y += s.text(x, y, w, "", "XL", s.fg, name="Bullet",
                            runs=[{"text": "> ", "color": s.fg2}, {"text": b, "color": s.fg}])


def L_columns(s, d, deck):
    """Header + text-only cards, 3 per row (title 100% + text 50%)."""
    items = d.get("items", [])
    y = s.header(d.get("caption"), d.get("title")) + (140 if len(items) <= 3 else 80)
    per_row = 3 if len(items) != 4 else 2
    for r in range(0, len(items), per_row):
        row_h = 0
        for (x, w), it in zip(cols(per_row), items[r:r + per_row]):
            h = s.text(x, y, w, it.get("title", ""), "H6", s.fg, name="Item title")
            h += 36 + s.text(x, y + h + 36, w, it.get("text", ""), "H6", s.fg2, name="Item text")
            row_h = max(row_h, h)
        y += row_h + 80


def L_split(s, d, deck):
    """Header + paragraph on the left, tall image on the right."""
    img_w = d.get("image_width", 848)
    x_img = W - MX - img_w
    tw = min(TEXT_COL, x_img - GUTTER - MX)
    y = s.header(d.get("caption"), d.get("title"), width=tw) + 40
    if d.get("text"):
        y += s.text(MX, y, tw - 80, d["text"], "XL", s.fg, name="Body")
    for b in d.get("bullets", []):
        y += 6 + s.text(MX, y + 6, tw - 80, "", "XL", s.fg, name="Bullet",
                        runs=[{"text": "> ", "color": s.fg2}, {"text": b, "color": s.fg}])
    s.footer(d.get("footer"))
    s.image(x_img, MY, img_w, H - 2 * MY, d.get("image"), name="Image",
            caption=d.get("image_caption"))


def L_image_right(s, d, deck):
    """Header top-left, one image in the third column, bottom aligned."""
    y = s.header(d.get("caption"), d.get("title"))
    (x3, w3) = cols(3)[2]
    if d.get("text"):
        s.text(MX, H - MY - text_h(d["text"], "H6", 700), 700, d["text"], "H6", s.fg2, name="Body")
    top = max(y + 60, 275)
    s.image(x3, top, w3, H - MY - top, d.get("image"), name="Image", caption=d.get("image_caption"))


def L_timeline(s, d, deck):
    """Header + a row of pills sized by duration, month ticks above, 'Today' below."""
    s.header(d.get("caption"), d.get("title"))
    phases = d.get("phases", [])
    total = sum(p.get("weight", 1) for p in phases) or 1
    gap = 4
    avail = CW - gap * (len(phases) - 1)
    y = 540
    x = MX
    today_x = None
    for p in phases:
        w = avail * p.get("weight", 1) / total
        done = p.get("done", True)
        s.rect(x, y, w, 72, s.t["strong"] if done else s.t["strong_muted"], PILL, name="Phase")
        s.text(x, y + 25, w, p.get("label", ""), "LG", s.t["on_strong"], "center", name="Phase label")
        if not done and today_x is None:
            today_x = x
        x += w + gap
    ticks = d.get("ticks", [])
    if ticks:
        step = CW / max(1, len(ticks) - 1)
        for i, t in enumerate(ticks):
            align = "left" if i == 0 else ("right" if i == len(ticks) - 1 else "center")
            tx = MX + i * step - (0 if align == "left" else (200 if align == "right" else 100))
            s.text(tx, y - 30, 200, t, "SM", s.fg2, align, name="Tick")
    if d.get("today", True) and today_x is not None:
        s.text(today_x - 100, y + 84, 200, d.get("today_label", "Today"), "SM", s.fg, "center", name="Today")


def L_grid(s, d, deck):
    """Header + up to 12 cells, 3 columns. Done cells are solid, upcoming ones 50%."""
    y = s.header(d.get("caption"), d.get("title"))
    cells = d.get("cells", [])[:12]
    rows = math.ceil(len(cells) / 3) or 1
    top = max(y + 80, 205)
    ch = min(180, (H - MY - top - 32 * (rows - 1)) / rows)
    for i, c in enumerate(cells):
        x, w = cols(3)[i % 3]
        cy = top + (i // 3) * (ch + 32)
        s.rect(x, cy, w, ch, s.t["strong"] if c.get("done", True) else s.t["strong_muted"], RADIUS, name="Cell")
        mid = cy + ch / 2
        s.text(x, mid - 26, w, c.get("label", ""), "SM", s.t["on_strong"], "center", name="Cell label")
        s.text(x, mid - 6, w, c.get("value", ""), "XL", s.t["on_strong"], "center", name="Cell value")
        if c.get("tag"):
            s.text(x + w - 216, cy + 12, 200, c["tag"], "SM", s.t["on_strong"], "right", name="Cell tag")


def L_stats(s, d, deck):
    """Header + 2-4 stat cards on the bottom margin."""
    s.header(d.get("caption"), d.get("title"))
    stats = d.get("stats", [])[:4]
    ch = 395
    for (x, w), st in zip(cols(max(1, len(stats))), stats):
        y = H - MY - ch
        s.rect(x, y, w, ch, s.t["strong"], RADIUS, name="Stat card")
        s.text(x + 24, y + 20, w - 48, st.get("label", ""), "MD", s.t["on_strong"], name="Stat label")
        arrow = {"up": "▲ ", "down": "▼ "}.get(st.get("trend"), "")
        runs = [{"text": arrow, "color": s.t["on_strong_secondary"]}] if arrow else []
        runs.append({"text": st.get("value", ""), "color": s.t["on_strong"]})
        s.text(x, y + ch / 2 - 28, w, "", "H3", s.t["on_strong"], "center", runs=runs, name="Stat value")


def L_chart(s, d, deck):
    """Header + a bar chart (or chart image) in a strong card, comment bottom-right."""
    y = s.header(d.get("caption"), d.get("title"))
    top = y + 60
    (x3, w3) = cols(3)[2]
    cw = x3 - CARD_GAP - MX
    if d.get("image"):
        s.image(MX, top, cw, H - MY - top, d["image"], name="Chart")
    else:
        s.rect(MX, top, cw, H - MY - top, s.t["strong"], RADIUS, name="Chart card")
        bars = d.get("bars", [])
        if bars:
            vmax = max(b["value"] for b in bars) or 1
            n = len(bars)
            pad = 48
            bw = (cw - 2 * pad - 16 * (n - 1)) / n
            base = H - MY - pad - 22
            hmax = base - (top + pad + 40)
            for i, b in enumerate(bars):
                bh = hmax * b["value"] / vmax
                bx = MX + pad + i * (bw + 16)
                hl = b.get("highlight", b["value"] == vmax)
                s.rect(bx, base - bh, bw, bh, s.t["on_strong"] if hl else s.t["on_strong_secondary"], 6, name="Bar")
                s.text(bx, base - bh - 26, bw, b.get("display", str(b["value"])), "MD", s.t["on_strong"], "center", name="Bar value")
                s.text(bx, base + 8, bw, b.get("label", ""), "SM", s.t["on_strong_secondary"], "center", name="Bar label")
    if d.get("text"):
        th = text_h(d["text"], "XL", w3)
        s.text(x3, H - MY - th, w3, d["text"], "XL", s.fg2, name="Comment")


def L_awards(s, d, deck):
    """Header + up to 6 award cards in the two right-hand columns."""
    s.header(d.get("caption"), d.get("title"))
    items = d.get("items", [])[:6]
    rows = math.ceil(len(items) / 2) or 1
    ch, g = 180, 36
    c2 = cols(3)
    for i, it in enumerate(items):
        x, w = c2[1 + i % 2]
        y = H - MY - (rows - i // 2) * ch - (rows - 1 - i // 2) * g
        s.rect(x, y, w, ch, s.t["strong"], RADIUS, name="Award card")
        s.text(x + 20, y + 16, w - 220, it.get("date", ""), "SM", s.t["on_strong_secondary"], name="Award date")
        s.text(x + 20, y + 68, w - 220, it.get("name", ""), "XL", s.t["on_strong"], name="Award name")
        s.image(x + w - 164, y + 16, 148, 148, it.get("image"), radius=10, name="Award image")


def L_statement(s, d, deck):
    """Caption + one big statement (H1 or H3), optional attribution at the bottom."""
    y = MY
    if d.get("caption"):
        y += s.text(MX, y, CW, d["caption"], "XL", s.fg2, name="Caption") + 6
    style = d.get("size", "H1" if len(d.get("text", "")) < 90 else "H2")
    s.text(MX, y, 1500, d.get("text", ""), style, s.fg, name="Statement")
    if d.get("attribution"):
        s.footer([d["attribution"]])


def L_contact(s, d, deck):
    y = MY
    y += s.text(MX, y, CW, d.get("caption", "Contact"), "XL", s.fg2, name="Caption") + 6
    s.text(MX, y, CW, "\n".join(d.get("lines", [])), "H2", s.fg, name="Contact lines")
    s.footer(d.get("footer", deck.get("footer")))


LAYOUTS = {
    "cover": L_cover, "contents": L_contents, "divider": L_divider, "cards": L_cards,
    "columns": L_columns, "split": L_split, "image-right": L_image_right,
    "timeline": L_timeline, "grid": L_grid, "stats": L_stats, "chart": L_chart,
    "awards": L_awards, "statement": L_statement, "contact": L_contact,
}


def build_deck(deck, base_dir="."):
    t = make_theme(deck.get("background", "white"), deck.get("accent"))
    out = []
    for i, d in enumerate(deck["slides"]):
        st = make_theme(d["background"], deck.get("accent")) if d.get("background") else t
        s = Slide(st)
        # resolve relative image paths
        for key in ("image",):
            if d.get(key) and not os.path.isabs(d[key]):
                d[key] = os.path.normpath(os.path.join(base_dir, d[key]))
        for group in ("cards", "items"):
            for c in d.get(group, []) or []:
                if isinstance(c, dict) and c.get("image") and not os.path.isabs(c["image"]):
                    c["image"] = os.path.normpath(os.path.join(base_dir, c["image"]))
        fn = LAYOUTS.get(d.get("layout"))
        if not fn:
            raise ValueError(f"Slide {i + 1}: unknown layout {d.get('layout')!r}. Use one of {sorted(LAYOUTS)}")
        fn(s, d, deck)
        out.append({"index": i + 1, "name": d.get("name") or f"{i + 1:02d} {d['layout']}",
                    "bg": st["bg"], "theme": st, "shapes": s.shapes, "notes": d.get("notes", "")})
    return {"width": W, "height": H, "font": deck.get("font"), "styles": STYLES, "slides": out}


if __name__ == "__main__":
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        deck = json.load(f)
    print(json.dumps(build_deck(deck, os.path.dirname(os.path.abspath(path))), indent=1, ensure_ascii=False))
