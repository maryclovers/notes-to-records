# makes page/index.html from what really happened. nothing on it is typed in by hand except the words round it
import html, json
from pathlib import Path
from codes import CONDITIONS, RESULTS, SUBSTANCES
from decide import decide
from marked import load
from score import score
from to_fhir import SPELL, bundle

here = Path(__file__).parent
PICK = [("fresh", "f20", "Every day?"), ("fresh", "f18", "Which leg, which year"), ("test", "t01", "Diabetes check"), ("test", "t04", "Gout again"), ("test", "t07", "Epilepsy"),
        ("test", "t44", "A heart attack in 2011"), ("fresh", "f24", "Warfarin"), ("test", "t20", "Going home")]
TIMES = {"1/d": "once a day", "2/d": "twice a day", "3/d": "3 times a day", "4/d": "4 times a day", "1/wk": "once a week", "prn": "when needed"}
n = lambda v: f"{v:g}"


def line(f):
    if f["kind"] == "problem": return f["name"], f"SNOMED {CONDITIONS[f['name']][0]}"
    if f["kind"] == "allergy": return f"allergic to {f['name']}", f"SNOMED {SUBSTANCES[f['name']]}"
    if f["kind"] == "medicine":
        d = f"{n(f['dose'][0])} {SPELL[f['dose'][1]]}{'s' if f['dose'][1] != 'mg' and f['dose'][0] != 1 else ''}" if f["dose"] else ""
        return " ".join(x for x in (f["name"], d) if x) + ", " + TIMES.get(f["often"], "note does not say how often"), f"SNOMED {SUBSTANCES[f['name']]}"
    unit = {"mm[Hg]": "mmHg", "Cel": "°C", "/min": "a minute", "mL/min/{1.73_m2}": "", "{INR}": "", "m[IU]/L": "mU/L", "umol/L": "µmol/L"}.get(RESULTS[f["name"]][2], RESULTS[f["name"]][2])
    return f"{RESULTS[f['name']][1]} {'/'.join(n(v) for v in f['value'])} {unit}".strip(), f"LOINC {RESULTS[f['name']][0]}"


def paint(text, d):
    spots = []
    for kind, items in (("in", d["record"]), ("ask", d["ask"]), ("out", d["left_out"])):
        for i in items:
            at = text.find(i["words"])
            if at >= 0 and not any(a < at + len(i["words"]) and at < b for a, b, _ in spots): spots.append((at, at + len(i["words"]), kind))
    out, last = "", 0
    for a, b, kind in sorted(spots):
        out += html.escape(text[last:a]) + f'<span class="{kind}">{html.escape(text[a:b])}</span>'
        last = b
    return out + html.escape(text[last:])


cards = []
for which, ref, title in PICK:
    note = next(x for x in load(which) if x["ref"] == ref)
    d = decide(note["text"], json.loads((here / "read" / f"ai_{which}.json").read_text())[ref]["items"])
    cards.append({"title": title, "note": paint(note["text"], d), "record": [line(f) for f in d["record"]], "ask": [[i["words"], i["why"]] for i in d["ask"]],
                  "fhir": json.dumps(bundle(ref, d["record"])["entry"][1:3], indent=2)})
if __name__ == "__main__":
    page = (here / "page.template.html").read_text()
    (here / "page" / "index.html").write_text(page.replace("/*CARDS*/", json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")))
    print(len(cards), "notes on the page")
