"""Render a TMS deck.json to one self-contained HTML file (and optionally PDF).

    python render_html.py deck.json out.html [--pdf out.pdf] [--png-dir dir]

The HTML shows slides scaled to the window; arrow keys / space page through,
"g" toggles the margin grid. Printing (or --pdf) gives one 1920x1080 page per
slide. --pdf / --png-dir use Playwright's Chromium if it is installed.
"""
import base64
import html
import json
import mimetypes
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tms_layout import STYLES, build_deck  # noqa: E402

FONT_STACK = "'Helvetica Neue LT Pro','HelveticaNeueLTPro-Md','Helvetica Neue',Helvetica,Arial,sans-serif"


def css_color(c):
    h = c["color"].lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{round(c.get('opacity', 1), 3)})"


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def shape_html(s, font):
    box = f"left:{s['x']:.1f}px;top:{s['y']:.1f}px;width:{s['w']:.1f}px;"
    meta = f'data-name="{html.escape(s.get("name") or s["type"])}" data-h="{s["h"]:.1f}"'
    if s["type"] == "rect":
        return (f'<div class="r" {meta} style="{box}height:{s["h"]:.1f}px;background:{css_color(s["fill"])};'
                f'border-radius:{s["radius"]}px"></div>')
    if s["type"] == "image":
        rad = f"border-radius:{s.get('radius', 0)}px;"
        if s.get("src") and os.path.exists(s["src"]):
            return (f'<div class="r i" {meta} style="{box}height:{s["h"]:.1f}px;{rad}background:url({data_uri(s["src"])}) '
                    f'center/cover no-repeat"></div>')
        return (f'<div class="r i placeholder" {meta} style="{box}height:{s["h"]:.1f}px;{rad}'
                f'background:{css_color(s["placeholder"])}"></div>')
    size, lh, ls = STYLES[s["style"]]
    runs = s.get("runs") or [{"text": s.get("text", ""), "color": s["color"]}]
    inner = "".join(f'<span style="color:{css_color(r["color"])}">{html.escape(r["text"])}</span>' for r in runs)
    return (f'<div class="t" {meta} data-style="{s["style"]}" style="{box}font-size:{size}px;line-height:{lh}px;letter-spacing:{ls / 100}em;'
            f'text-align:{s.get("align", "left")}">{inner}</div>')


def render(deck_path, out_path):
    with open(deck_path, encoding="utf-8") as f:
        deck = json.load(f)
    built = build_deck(deck, os.path.dirname(os.path.abspath(deck_path)))
    font = (f"'{deck['font']}'," if deck.get("font") else "") + FONT_STACK
    slides = []
    for sl in built["slides"]:
        body = "".join(shape_html(s, font) for s in sl["shapes"])
        slides.append(f'<section class="slide" data-name="{html.escape(sl["name"])}" '
                      f'style="background:{sl["bg"]}">{body}<div class="grid"></div></section>')
    title = html.escape(deck.get("title", "Presentation"))
    doc = f"""<!DOCTYPE html>
<html lang="{deck.get('lang', 'fr')}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:#808080}}
body{{font-family:{font};font-weight:500;-webkit-font-smoothing:antialiased}}
.deck{{display:flex;flex-direction:column;align-items:center;gap:40px;padding:40px 0}}
.frame{{width:calc(1920px*var(--k));height:calc(1080px*var(--k));overflow:hidden}}
.slide{{position:relative;width:1920px;height:1080px;overflow:hidden;transform:scale(var(--k));transform-origin:0 0}}
.r,.t{{position:absolute}}
.t{{white-space:pre-wrap;font-weight:500;font-kerning:normal}}
.grid{{display:none;position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(rgba(224,71,0,.12),rgba(224,71,0,.12)) 0 0/100% 40px no-repeat,
  linear-gradient(rgba(224,71,0,.12),rgba(224,71,0,.12)) 0 100%/100% 40px no-repeat,
  linear-gradient(rgba(224,71,0,.12),rgba(224,71,0,.12)) 0 0/44px 100% no-repeat,
  linear-gradient(rgba(224,71,0,.12),rgba(224,71,0,.12)) 100% 0/44px 100% no-repeat}}
body.showgrid .grid{{display:block}}
@page{{size:1920px 1080px;margin:0}}
@media print{{html,body{{background:none}}.deck{{display:block;padding:0}}
  .frame{{width:1920px;height:1080px;page-break-after:always;break-after:page}}
  .slide{{transform:none}}}}
</style></head><body>
<div class="deck">{''.join(f'<div class="frame">{s}</div>' for s in slides)}</div>
<script>
function fit(){{const k=Math.min((innerWidth-80)/1920,1);document.documentElement.style.setProperty('--k',k)}}
addEventListener('resize',fit);fit();
addEventListener('keydown',e=>{{if(e.key==='g')document.body.classList.toggle('showgrid');
 const f=[...document.querySelectorAll('.frame')];const y=scrollY+innerHeight/3;
 let i=f.findIndex(x=>x.offsetTop+x.offsetHeight>y);
 if(['ArrowDown','ArrowRight',' ','PageDown'].includes(e.key)){{e.preventDefault();f[Math.min(i+1,f.length-1)].scrollIntoView({{behavior:'smooth'}})}}
 if(['ArrowUp','ArrowLeft','PageUp'].includes(e.key)){{e.preventDefault();f[Math.max(i-1,0)].scrollIntoView({{behavior:'smooth'}})}}}});
</script></body></html>"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    return out_path


def export(html_path, pdf_path=None, png_dir=None):
    from playwright.sync_api import sync_playwright
    url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 2000, "height": 1200})
        pg.goto(url)
        pg.wait_for_timeout(300)
        if pdf_path:
            pg.pdf(path=pdf_path, width="1920px", height="1080px", print_background=True,
                   margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        if png_dir:
            os.makedirs(png_dir, exist_ok=True)
            pg.evaluate("document.documentElement.style.setProperty('--k',1)")
            for i, el in enumerate(pg.query_selector_all(".frame")):
                el.screenshot(path=os.path.join(png_dir, f"slide-{i + 1:02d}.png"))
        b.close()


if __name__ == "__main__":
    args = sys.argv[1:]
    out = render(args[0], args[1])
    pdf = args[args.index("--pdf") + 1] if "--pdf" in args else None
    png = args[args.index("--png-dir") + 1] if "--png-dir" in args else None
    if pdf or png:
        export(out, pdf, png)
    print(out)
