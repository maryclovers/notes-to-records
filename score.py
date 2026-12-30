# marks the two readers against the answers.  python3 score.py test
import json, sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from decide import decide, matches
from marked import load
from understand import condition, substance

here = Path(__file__).parent


def overlap(a, b):
    """the same bit of the note, even if one of them starts or stops a few words later"""
    return a in b or b in a or SequenceMatcher(None, a, b, False).find_longest_match(0, len(a), 0, len(b)).size >= 12


def score(which, reader, show=False):
    read = json.loads((here / "read" / f"{reader}_{which}.json").read_text())
    total, wrong, missed = Counter(), [], []
    for n in load(which):
        if n["ref"] not in read: continue
        d = decide(n["text"], read[n["ref"]]["items"])
        facts = [a for a in n["answers"] if a["kind"] != "trap"]
        total["facts"] += len(facts); total["traps"] += len(n["answers"]) - len(facts); total["asked"] += len(d["ask"])
        for f in d["record"]:
            if any(matches(f, a) for a in facts): total["right"] += 1
            else:
                total["wrong"] += 1; wrong.append((n["ref"], f["kind"], f["name"], f["words"], f.get("dose"), f.get("often"), f.get("value")))
        for a in facts:
            if any(matches(f, a) for f in d["record"]): continue
            asked = any(overlap(a["words"].lower(), q["words"].lower()) for q in d["ask"])
            total["sent to a person" if asked else "missed"] += 1
            if not asked: missed.append((n["ref"], a["kind"], a["name"], a["words"]))
    if show:
        print(reader, dict(total)); print(" WRONG"); [print("  ", w) for w in wrong]; print(" MISSED"); [print("  ", m) for m in missed]
    return total, wrong, missed


if __name__ == "__main__":
    for reader in ("rules", "ai"):
        score(sys.argv[1], reader, show=True)
