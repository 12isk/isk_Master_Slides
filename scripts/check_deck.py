"""Flag common template and filler signs in a TMS deck.json (English and French).

    python check_deck.py deck.json

Exit code 1 if anything is flagged.
"""
import json
import re
import sys

HYPE = re.compile(
    r"\b(seamless(ly)?|unlock\w*|supercharge\w*|revolution\w*|game[- ]chang\w*|innovative|cutting[- ]edge|"
    r"elevate\w*|empower\w*|delve\w*|leverag\w*|tapestry|"
    r"révolutionn\w*|innovant\w*|incontournable\w*|sublim\w+)\b", re.I)
CONTRAST = re.compile(
    r"\bnot (just|only|merely)\b|\bisn't (just|only)\b|\bpas (seulement|juste|simplement)\b|"
    r", pas (un|une|des) |, not (a|an) ", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
PLACEHOLDER = re.compile(r"lorem ipsum|\[[Xx]\]|\bTODO\b|\bTBD\b|123,456")
SKIP = {"layout", "image", "background", "accent", "font", "lang", "trend", "size"}


def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if k not in SKIP:
                yield from walk(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


def check(deck):
    out = []
    for path, text in walk(deck):
        for rx, label in ((HYPE, "hype word"), (CONTRAST, "'not X, but Y' turn"),
                          (EMOJI, "emoji"), (PLACEHOLDER, "placeholder text")):
            if rx.search(text):
                out.append((path, label, text))
        if "—" in text:
            out.append((path, "em dash", text))
        if "!" in text:
            out.append((path, "exclamation mark", text))
        if ".bullets[" in path and text.rstrip().endswith("."):
            out.append((path, "full stop on a bullet", text))
        letters = [c for c in text if c.isalpha()]
        if len(letters) > 8 and all(c.isupper() for c in letters):
            out.append((path, "all caps", text))
    run, last = 0, None
    for i, slide in enumerate(deck.get("slides", [])):
        layout = slide.get("layout")
        run = run + 1 if layout == last else 1
        last = layout
        if run == 3 and layout in ("cards", "columns"):
            out.append((f"slides[{i}]", "same layout three times in a row", layout))
    return out


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        found = check(json.load(f))
    for path, label, text in found:
        print(f"{path}: {label}: {text!r}")
    print(f"{len(found)} flagged")
    sys.exit(1 if found else 0)
