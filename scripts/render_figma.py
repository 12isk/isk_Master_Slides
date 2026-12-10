"""Turn a TMS deck.json into ready-to-send Vibma payloads (Figma).

    python render_figma.py deck.json out_dir [--family "Helvetica Neue LT Pro"] [--style "65 Medium"]
                                             [--x 0] [--y 0]

Writes out_dir/slide-NN.json, one per slide. Each file is the exact argument
object for:   frames(method:"create", type:"frame", items:[ <file content> ])
Slides are placed left to right, 1920 wide with a 100 px gap (like the
Case Study page). Images use local file paths (Vibma uploads them).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tms_layout import STYLES, build_deck  # noqa: E402


def paint(c):
    p = {"type": "SOLID", "color": c["color"]}
    if c.get("opacity", 1) < 0.999:
        p["opacity"] = round(c["opacity"], 3)
    return [p]


def text_node(text, style, color, family, fstyle, **extra):
    size, lh, ls = STYLES[style]
    n = {"type": "text", "text": text, "fontFamily": family, "fontStyle": fstyle, "fontSize": size,
         "lineHeight": {"value": lh, "unit": "PIXELS"}, "letterSpacing": {"value": ls, "unit": "PERCENT"},
         "fills": paint(color)}
    n.update(extra)
    return n


def convert(s, family, fstyle):
    name = s.get("name") or s["type"]
    if s["type"] == "rect":
        n = {"type": "rectangle", "name": name, "x": round(s["x"], 1), "y": round(s["y"], 1),
             "width": round(s["w"], 1), "height": round(s["h"], 1), "fills": paint(s["fill"])}
        if s["radius"]:
            n["cornerRadius"] = s["radius"]
        return n
    if s["type"] == "image":
        n = {"type": "rectangle", "name": name, "x": round(s["x"], 1), "y": round(s["y"], 1),
             "width": round(s["w"], 1), "height": round(s["h"], 1)}
        if s.get("radius"):
            n["cornerRadius"] = s["radius"]
        if s.get("src") and os.path.exists(s["src"]):
            n["imageUrl"] = s["src"]
            n["imageScaleMode"] = "FILL"
        else:
            n["fills"] = paint(s["placeholder"])
            n["name"] = name + " (placeholder)"
        return n
    align = {"left": "LEFT", "center": "CENTER", "right": "RIGHT"}[s.get("align", "left")]
    if not s.get("runs"):
        return text_node(s.get("text", ""), s["style"], s["color"], family, fstyle, name=name,
                         x=round(s["x"], 1), y=round(s["y"], 1), width=round(s["w"], 1),
                         textAlignHorizontal=align, textAutoResize="HEIGHT")
    # mixed colours: horizontal auto-layout row of text nodes, the space becomes itemSpacing
    size = STYLES[s["style"]][0]
    kids = []
    runs = [r for r in s["runs"] if r["text"].strip()]
    for i, r in enumerate(runs):
        last = i == len(runs) - 1 and align == "LEFT"
        kids.append(text_node(r["text"].strip(), s["style"], r["color"], family, fstyle,
                              name=r["text"].strip()[:30],
                              layoutSizingHorizontal="FILL" if last else "HUG",
                              layoutSizingVertical="HUG"))
    # Fixed width AND height on the row (no layoutSizing keys): Vibma refuses HUG/FILL
    # children directly inside the slide's layoutMode NONE frame.
    return {"type": "frame", "name": name, "x": round(s["x"], 1), "y": round(s["y"], 1),
            "width": round(s["w"], 1), "height": round(s["h"], 1),
            "layoutMode": "HORIZONTAL", "itemSpacing": round(size * 0.2),
            "primaryAxisAlignItems": {"LEFT": "MIN", "CENTER": "CENTER", "RIGHT": "MAX"}[align],
            "counterAxisAlignItems": "MIN", "fills": [], "children": kids}


def render(deck_path, out_dir, family, fstyle, x0=0, y0=0):
    with open(deck_path, encoding="utf-8") as f:
        deck = json.load(f)
    built = build_deck(deck, os.path.dirname(os.path.abspath(deck_path)))
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i, sl in enumerate(built["slides"]):
        item = {"name": sl["name"], "x": x0 + i * 2020, "y": y0, "width": 1920, "height": 1080,
                "layoutMode": "NONE",
                "fills": paint({"color": sl["bg"]}), "clipsContent": True,
                "children": [convert(s, family, fstyle) for s in sl["shapes"]]}
        p = os.path.join(out_dir, f"slide-{i + 1:02d}.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False)
        paths.append(p)
    return paths


if __name__ == "__main__":
    a = sys.argv[1:]

    def opt(k, d):
        return a[a.index(k) + 1] if k in a else d
    fam = opt("--family", "Helvetica Neue LT Pro")
    sty = opt("--style", "65 Medium")
    for p in render(a[0], a[1], fam, sty, float(opt("--x", 0)), float(opt("--y", 0))):
        print(p)
