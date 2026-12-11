"""Lay rendered slides out on one contact sheet, to judge the deck as a sequence.

    python contact_sheet.py pngs/ contact-sheet.png [--cols 4] [--width 480]

Reads slide-NN.png (from render_html.py --png-dir), writes one PNG with the
slides in order, numbered underneath. The sheet is a review artefact: keep it
next to audit.md, never in the deliverables.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def sheet(png_dir, out, cols=4, width=480):
    files = sorted(f for f in os.listdir(png_dir) if f.startswith("slide-") and f.lower().endswith(".png"))
    if not files:
        raise SystemExit(f"no slide-NN.png in {png_dir}")
    h = round(width * 9 / 16)
    gap, label = 24, 28
    rows = (len(files) + cols - 1) // cols
    W = cols * width + (cols + 1) * gap
    H = rows * (h + label) + (rows + 1) * gap
    canvas = Image.new("RGB", (W, H), (128, 128, 128))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for k, f in enumerate(files):
        r, c = divmod(k, cols)
        x = gap + c * (width + gap)
        y = gap + r * (h + label + gap)
        with Image.open(os.path.join(png_dir, f)) as im:
            canvas.paste(im.convert("RGB").resize((width, h), Image.LANCZOS), (x, y))
        draw.text((x, y + h + 6), f"{k + 1:02d}", fill=(255, 255, 255), font=font)
    canvas.save(out)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]

    def opt(k, d):
        return int(a[a.index(k) + 1]) if k in a else d
    print(sheet(a[0], a[1], opt("--cols", 4), opt("--width", 480)))
