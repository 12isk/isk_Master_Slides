"""Render a TMS deck.json to PowerPoint (16:9, 13.333 x 7.5 in).

    python render_pptx.py deck.json out.pptx

1 px on the 1920 canvas = 6350 EMU = 0.5 pt, so H1 (100 px) is 50 pt.
Needs: pip install python-pptx pillow
"""
import json
import os
import sys
from datetime import datetime, timezone

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tms_layout import STYLES, build_deck  # noqa: E402

PX = 6350
FONTS = ["Helvetica Neue LT Pro", "Helvetica Neue", "Helvetica", "Arial"]


def emu(v):
    return Emu(int(round(v * PX)))


def rgb(h):
    return RGBColor.from_string(h.lstrip("#")[:6].upper())


def set_alpha(fill_elm_parent, opacity):
    """Add <a:alpha> to the solidFill colour under an element."""
    if opacity >= 0.999:
        return
    for clr in fill_elm_parent.iter(qn("a:srgbClr")):
        a = etree.SubElement(clr, qn("a:alpha"))
        a.set("val", str(int(opacity * 100000)))


def solid(shape, c):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(c["color"])
    set_alpha(shape._element.spPr, c.get("opacity", 1))
    shape.line.fill.background()


def round_geom(sp_pr, radius, w, h):
    geom = sp_pr.find(qn("a:prstGeom"))
    if geom is None:
        return
    geom.set("prst", "roundRect")
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = etree.SubElement(geom, qn("a:avLst"))
    for g in list(av):
        av.remove(g)
    gd = etree.SubElement(av, qn("a:gd"))
    gd.set("name", "adj")
    gd.set("fmla", f"val {int(min(50000, radius / max(1, min(w, h)) * 100000))}")


def add_rect(slide, s):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if s["radius"] else MSO_SHAPE.RECTANGLE,
                                 emu(s["x"]), emu(s["y"]), emu(s["w"]), emu(s["h"]))
    solid(shp, s["fill"])
    if s["radius"]:
        round_geom(shp._element.spPr, s["radius"], s["w"], s["h"])
    shp.shadow.inherit = False
    if s.get("name"):
        shp.name = s["name"]
    return shp


def style_run(run, style, c, font):
    size, lh, ls = STYLES[style]
    f = run.font
    f.size = Pt(size * 0.5)
    f.name = font
    f.bold = False
    f.italic = False
    f.color.rgb = rgb(c["color"])
    rpr = run._r.get_or_add_rPr()
    if ls:
        rpr.set("spc", str(int(size * 0.5 * ls / 100 * 100)))
    set_alpha(rpr, c.get("opacity", 1))


def add_text(slide, s, font):
    tb = slide.shapes.add_textbox(emu(s["x"]), emu(s["y"]), emu(s["w"]), emu(max(s["h"], 10)))
    if s.get("name"):
        tb.name = s["name"]
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    size, lh, _ = STYLES[s["style"]]
    runs = s.get("runs") or [{"text": s.get("text", ""), "color": s["color"]}]
    # split runs into paragraphs on \n
    paras, cur = [], []
    for r in runs:
        parts = r["text"].split("\n")
        for j, part in enumerate(parts):
            if j:
                paras.append(cur)
                cur = []
            if part:
                cur.append({"text": part, "color": r["color"]})
    paras.append(cur)
    align = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[s.get("align", "left")]
    for i, pr in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = Pt(lh * 0.5)
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        if not pr:
            r = p.add_run()
            r.text = ""
            style_run(r, s["style"], s["color"], font)
        for item in pr:
            r = p.add_run()
            r.text = item["text"]
            style_run(r, s["style"], item["color"], font)
    return tb


def add_image(slide, s):
    src = s.get("src")
    if src and os.path.exists(src):
        from PIL import Image
        with Image.open(src) as im:
            iw, ih = im.size
            fmt = im.format
            data = src
            if fmt not in ("JPEG", "PNG", "GIF", "BMP", "TIFF"):  # e.g. WebP, AVIF: PowerPoint cannot embed them
                import io
                data = io.BytesIO()
                im.save(data, "PNG")
                data.seek(0)
        pic = slide.shapes.add_picture(data, emu(s["x"]), emu(s["y"]), emu(s["w"]), emu(s["h"]))
        box, img = s["w"] / s["h"], iw / ih
        if img > box:   # too wide: crop sides
            c = (1 - box / img) / 2
            pic.crop_left = pic.crop_right = c
        else:           # too tall: crop top/bottom
            c = (1 - img / box) / 2
            pic.crop_top = pic.crop_bottom = c
        if s.get("radius"):
            round_geom(pic._element.spPr, s["radius"], s["w"], s["h"])
        if s.get("name"):
            pic.name = s["name"]
        return pic
    return add_rect(slide, {"x": s["x"], "y": s["y"], "w": s["w"], "h": s["h"],
                            "fill": s["placeholder"], "radius": s.get("radius", 0),
                            "name": (s.get("name") or "Image") + " (placeholder)"})


def clean_properties(prs, deck):
    """Replace the python-pptx template metadata with the deck's own."""
    rels = prs.part.package._rels
    for rid, rel in list(rels.items()):
        if rel.reltype == RT.THUMBNAIL:
            rels.pop(rid)
    cp = prs.core_properties
    cp.title = deck.get("title", "")
    cp.author = cp.last_modified_by = deck.get("author", "")
    cp.comments = cp.subject = cp.keywords = cp.category = ""
    cp.revision = 1
    cp.created = cp.modified = datetime.now(timezone.utc).replace(tzinfo=None)


def render(deck_path, out_path):
    with open(deck_path, encoding="utf-8") as f:
        deck = json.load(f)
    built = build_deck(deck, os.path.dirname(os.path.abspath(deck_path)))
    font = deck.get("font") or FONTS[0]
    prs = Presentation()
    prs.slide_width, prs.slide_height = emu(1920), emu(1080)
    blank = prs.slide_layouts[6]
    for sl in built["slides"]:
        slide = prs.slides.add_slide(blank)
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = rgb(sl["bg"])
        for s in sl["shapes"]:
            {"rect": add_rect, "image": add_image}.get(s["type"], lambda sd, x: add_text(sd, x, font))(slide, s)
        if sl.get("notes"):
            slide.notes_slide.notes_text_frame.text = sl["notes"]
    clean_properties(prs, deck)
    prs.save(out_path)
    return out_path


if __name__ == "__main__":
    print(render(sys.argv[1], sys.argv[2]))
