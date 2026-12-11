"""Earlier copy check, kept so existing commands keep working.

    python check_deck.py deck.json

Runs the copy and language rules of tms_check.py (hype, contrasts, em dashes, emoji,
placeholders, exclamation marks, layout runs) and prints them. Exit code 1 if anything
is flagged. For the full validation use tms_check.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tms_check  # noqa: E402

COPY = ("lang.", "copy.", "type.", "residue.", "rhythm.repeat")

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rep, _ = tms_check.run(sys.argv[1])
    found = [i for i in rep.items if i["code"].startswith(COPY) and i["level"] != "INFO"]
    for i in found:
        where = "deck" if not i["slide"] else f"slides[{i['slide'] - 1}]"
        fld = f".{i['field']}" if i.get("field") else ""
        print(f"{where}{fld}: {i['code']}: {i['message']}")
    print(f"{len(found)} flagged")
    sys.exit(1 if found else 0)
