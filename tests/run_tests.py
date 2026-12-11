"""Smoke tests for TMS_Presentation. Run from anywhere:  python tests/run_tests.py

- every layout builds and renders (HTML, PPTX, Figma payloads; PDF/PNG if Playwright is installed)
- the checker passes the shipped decks and catches known problems in bad-deck.json
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "scripts")
sys.path.insert(0, S)


def run(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def main():
    import tms_check
    from tms_layout import LAYOUTS
    fails = []
    tmp = tempfile.mkdtemp(prefix="tms_tests_")
    for deck in (os.path.join(HERE, "all-layouts.json"), os.path.join(ROOT, "assets", "example-deck.json")):
        name = os.path.splitext(os.path.basename(deck))[0]
        out = os.path.join(tmp, name)
        os.makedirs(out, exist_ok=True)
        steps = [
            (os.path.join(S, "render_html.py"), deck, os.path.join(out, "deck.html")),
            (os.path.join(S, "render_pptx.py"), deck, os.path.join(out, "deck.pptx")),
            (os.path.join(S, "render_figma.py"), deck, os.path.join(out, "figma")),
        ]
        try:
            import playwright  # noqa: F401
            steps[0] = steps[0] + ("--pdf", os.path.join(out, "deck.pdf"), "--png-dir", os.path.join(out, "png"))
        except ImportError:
            print("Playwright not installed: PDF/PNG and --measure skipped")
        for st in steps:
            code, log = run(*st)
            if code:
                fails.append(f"{name}: {os.path.basename(st[0])} failed\n{log}")
        exports = [os.path.join(out, x) for x in ("deck.html", "deck.pptx", "figma", "deck.pdf", "png")
                   if os.path.exists(os.path.join(out, x))]
        rep, _ = tms_check.run(deck, measure=os.path.exists(os.path.join(out, "png")), exports=exports)
        errs = [i for i in rep.items if i["level"] == "ERROR"]
        if errs:
            fails.append(f"{name}: checker errors {errs}")
        print(f"{name}: rendered {len(exports)} outputs, checker {rep.count('ERROR')} errors, "
              f"{rep.count('WARN')} warnings, {rep.count('REVIEW')} review")
    import json
    with open(os.path.join(HERE, "all-layouts.json"), encoding="utf-8") as f:
        used = {s["layout"] for s in json.load(f)["slides"]}
    if used != set(LAYOUTS):
        fails.append(f"all-layouts.json misses {set(LAYOUTS) - used}")
    rep, _ = tms_check.run(os.path.join(HERE, "bad-deck.json"))
    codes = {i["code"] for i in rep.items}
    expected = {"colour.invalid", "type.unexpected_font", "residue.placeholder", "field.truncated",
                "image.missing", "field.unknown", "lang.pattern", "lang.triad", "copy.exclamation",
                "direction.missing", "data.base"}
    if not expected <= codes:
        fails.append(f"bad-deck: checker missed {sorted(expected - codes)}")
    print(f"bad-deck: {len(rep.items)} findings, expected codes {'all found' if expected <= codes else 'MISSING'}")
    print("\nFAIL\n" + "\n".join(fails) if fails else "\nOK")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
