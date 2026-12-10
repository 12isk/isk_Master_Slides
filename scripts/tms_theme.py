"""TMS_Presentation colour rule: any background colour -> full set of theme tokens.

Usage:  python tms_theme.py "#1E3A8A"      (or: white | black | gray)
Prints the theme as JSON.
"""
import colorsys
import json
import sys

PRESETS = {
    "white": "#FFFFFF",
    "default": "#FFFFFF",
    "black": "#000000",
    "dark": "#000000",
    "gray": "#CCCDD1",
    "grey": "#CCCDD1",
}
DEFAULT_ACCENT = "#E04700"


def _hex(c):
    c = c.strip()
    c = PRESETS.get(c.lower(), c)
    if not c.startswith("#"):
        c = "#" + c
    if len(c) == 4:
        c = "#" + "".join(ch * 2 for ch in c[1:])
    return c[:7].upper()


def _rgb(h):
    h = _hex(h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def _to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02X}" for v in rgb)


def _lum(rgb):
    def ch(v):
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def theme(bg, accent=None):
    """Return the token dict for a background colour.

    Rule: text is black or white, whichever contrasts more with the background.
    Secondary text is that colour at 50%. Strong surfaces (pills, stat cards,
    award cards) use the text colour, with the background colour on top.
    The orange accent only appears on neutral backgrounds; on a coloured
    background the colour itself is the accent and no second hue is added.
    """
    bg_hex = _hex(bg)
    b = _rgb(bg_hex)
    black, white = (0, 0, 0), (1, 1, 1)
    fg = black if _contrast(b, black) >= _contrast(b, white) else white
    fg_hex = _to_hex(fg)
    _, light, sat = colorsys.rgb_to_hls(*b)
    neutral = sat < 0.15 or light > 0.95 or light < 0.05
    if accent:
        acc = _hex(accent)
    elif neutral:
        acc = DEFAULT_ACCENT
    else:
        acc = fg_hex
    return {
        "name": {"#FFFFFF": "Default", "#000000": "Dark", "#CCCDD1": "Gray"}.get(bg_hex, "Custom " + bg_hex),
        "bg": bg_hex,
        "text": fg_hex,
        "text_secondary": {"color": fg_hex, "opacity": 0.5},
        "strong": fg_hex,
        "on_strong": bg_hex,
        "on_strong_secondary": {"color": bg_hex, "opacity": 0.5},
        "strong_muted": {"color": fg_hex, "opacity": 0.5},
        "subtle": {"color": fg_hex, "opacity": 0.05},
        "rule": {"color": fg_hex, "opacity": 0.15},
        "placeholder": _to_hex(_mix(b, fg, 0.28)),
        "accent": acc,
        "fg_is_white": fg == white,
    }


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "white"
    acc = sys.argv[2] if len(sys.argv) > 2 else None
    print(json.dumps(theme(arg, acc), indent=2))
