# the plain reader. no AI, it looks for words it knows and then checks the few words before them for things like "no" and "mum".
import json, re, sys
from pathlib import Path
from codes import CONDITIONS, OTHER_NAMES, SUBSTANCES
from marked import load
from understand import RESULT_WORDS

BEFORE = [(r"\b(no|not|never|denies|without|nil)\b", "not present"), (r"\b(mum|mother|dad|father|sister|brother|aunt|uncle|son|daughter|family|parents|husband)\b", "family"),
          (r"(\?|\b(query|possible|maybe|rule|ruled|suspected)\b)", "maybe"), (r"\b(stop|stopped|finished|came off|held|cancelled)\b", "stopped"),
          (r"\b(will|could|once|if)\b", "planned"), (r"\b(was|last|previous|usual|old|from)\b", "past")]
ALLERGY = r"\b(allerg\w*|reaction|anaphylaxis|avoid|makes?|made|gave|caused|brings)\b"


def read(text):
    items = []
    for sentence in re.split(r"(?<=[.;])\s+(?=[A-Z?])", text):
        low = sentence.lower()
        # commas split a sentence into bits, and a "no" only reaches to the end of its own bit
        for bit in re.split(r",\s+|\s+and\s+|\s+with\s+", sentence):
            b = bit.lower()
            when = next((w for p, w in BEFORE if re.search(p, b)), "now")
            for key, (_, _, words) in CONDITIONS.items():
                if any(re.search(rf"\b{re.escape(w)}\b", b) for w in words):
                    items.append({"words": bit.strip(" ."), "kind": "problem", "name": key, "when": when})
            for name in list(SUBSTANCES) + list(OTHER_NAMES):
                if re.search(rf"\b{name}\b", b):
                    allergy = re.search(ALLERGY, low)
                    items.append({"words": bit.strip(" ."), "kind": "allergy" if allergy else "medicine", "name": OTHER_NAMES.get(name, name), "when": "now" if allergy else when})
            for name, words in RESULT_WORDS.items():
                if any(re.search(rf"\b{re.escape(w)}\b\+?\D{{0,14}}\d", b) for w in words if w != "kg") or (name == "weight" and re.search(r"\d ?kg", b)):
                    items.append({"words": bit.strip(" ."), "kind": "result", "name": name, "when": when})
    return items


if __name__ == "__main__":
    which = sys.argv[1]
    out = {n["ref"]: {"items": read(n["text"])} for n in load(which)}
    Path(__file__).with_name("read").joinpath(f"rules_{which}.json").write_text(json.dumps(out, indent=1))
