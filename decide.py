# what goes in the record, what gets left out, and what goes to a person. plain code, whoever did the reading.
# the doses, times and numbers are always read again here from the copied words. the reader's own numbers are never used.
import re
from codes import RESULTS
from understand import condition, conditions_in, cut, dose, doses, how_often, result_name, same_dose, substance

DOUBT = [(r"\?|\b(query|possible|possibly|maybe|suspected|rule out|ruled out)\b", "the note is not sure about it"),
         (r"\b(no|not|never|denies|nil|without)\b", "the note may be saying they do not have it"),
         (r"\b(mum|mother|dad|father|sister|brother|aunt|uncle|son|parents?|husband|wife)('s)?\b", "it may be about a relative")]
# words that give a reason for leaving something out. if the reader left it out and none of these are there, somebody should look
REASON = (r"\b(no|not|never|denies|nil|without|was|were|had|last|previous|previously|old|usual|usually|normally|ago|before|best|until|up from|out|"
          r"stop|stopped|finished|came off|held|cancelled|if|will|next|could|once|avoid|rash|swelled|benefit|suit|"
          r"mum|mother|dad|father|sister|brother|aunt|uncle|son|parents?|husband|wife|family|(19|20)\d\d)\b")
ONLY_WEEKLY = {"methotrexate", "alendronic acid"}


def around(text, words):
    """the copied words, plus the few words before them in the same sentence"""
    at = text.lower().find(words.lower())
    if at < 0:
        return None
    before = re.split(r"[.;,]\s", text[:at])[-1]
    return " ".join(before.split()[-4:]) + " " + words


def number(words, name):
    if name == "blood pressure":
        m = re.search(r"(\d{2,3})\s*/\s*(\d{2,3})", words)
        return [int(m[1]), int(m[2])] if m else None
    clean = re.sub(r"(?i)hba1c|spo2|\bco2\b", " ", words)
    found = re.findall(r"\d+(?:\.\d+)?", clean)
    return [float(found[0])] if len(found) == 1 else None


def decide(text, items):
    if items is None:
        return {"record": [], "ask": [{"words": text[:60], "why": "the reader could not finish this note"}], "left_out": []}
    record, ask, left = [], [], []
    def send(i, why): ask.append({"words": i["words"], "kind": i["kind"], "name": i["name"], "why": why})
    seen = set()
    for i in items:
        here = around(text, i["words"])
        if here is None:
            send(i, "these words are not in the note")
            continue
        if i["when"] == "maybe":
            send(i, "the note is not sure about it")
            continue
        if i["kind"] == "allergy" and i["when"] != "now":      # losing an allergy is the worst thing this could do, so it never just drops one
            send(i, "it may be an allergy")
            continue
        if i["when"] == "planned" and i["kind"] == "medicine":
            send(i, "a change to a medicine, so somebody should confirm it")
            continue
        if i["when"] != "now":
            known = conditions_in(i["words"]) or substance(i["words"]) or result_name(i["words"])
            if known and not re.search(REASON, here.lower()): send(i, "the reader left this out and I cannot see why")
            else: left.append(i)
            continue
        doubt = next((why for p, why in DOUBT if re.search(p, here.lower())), None)
        if i["kind"] == "problem":
            name, there = condition(i["name"]), conditions_in(i["words"])
            if doubt: send(i, doubt); continue
            if not name and not there: send(i, "I have no code for this"); continue
            if name not in there: send(i, "the name does not match the words"); continue
            fact = {"kind": "problem", "name": name}
        elif i["kind"] == "allergy":
            name = substance(i["words"]) or (substance(i["name"]) if substance(here) == substance(i["name"]) else None)
            if not name: send(i, "I have no code for this allergy"); continue
            fact = {"kind": "allergy", "name": name}
        elif i["kind"] == "medicine":
            name = substance(i["words"])
            if doubt: send(i, doubt); continue
            if not name: send(i, "I do not know this medicine, or the words do not name it"); continue
            if substance(i["name"]) != name: send(i, "the name does not match the words"); continue
            times = how_often(i["words"])
            if len(doses(i["words"])) > 1: send(i, "there are two doses here"); continue
            if not dose(i["words"]) and times != "prn": send(i, "the note does not give the dose"); continue
            if name in ONLY_WEEKLY and times != "1/wk": send(i, "this is only ever taken once a week, and the note does not say so"); continue
            fact = {"kind": "medicine", "name": name, "dose": dose(i["words"]), "often": times}
        else:
            name = result_name(i["words"]) or result_name(i["name"])
            value = number(i["words"], name) if name else None
            if not name: send(i, "I have no code for this result"); continue
            if not value: send(i, "I cannot tell which number it is"); continue
            if result_name(i["words"]) and result_name(i["name"]) not in (None, name): send(i, "the name does not match the words"); continue
            low, high = RESULTS[name][3:]
            if not all(low <= v <= high for v in value): send(i, "that number does not look possible"); continue
            fact = {"kind": "result", "name": name, "value": value}
        if repr(fact) not in seen:
            seen.add(repr(fact))
            record.append({**fact, "words": i["words"]})
    # a dose or a "how often" can end up in a different piece from the name of the medicine. that is how a dose gets lost
    pieces = cut(text)
    for a, b in zip(pieces, pieces[1:]):
        f = next((f for f in record if f["kind"] == "medicine" and f["words"] == a and not f["often"]), None)
        if f and how_often(b) and not substance(b):
            record.remove(f)
            ask.append({**f, "why": f"how often might be in the next few words, {b}"})
    for piece in pieces:
        if dose(piece) and not substance(piece):
            ask.append({"words": piece, "kind": "medicine", "name": "", "why": "a dose with no medicine next to it"})
    # anything I know the name of that the reader walked straight past
    for piece in pieces:
        if any(i["words"] == piece for i in items) or re.search(REASON, piece.lower()): continue
        found = conditions_in(piece) or substance(piece) or (result_name(piece) if re.search(r"\d", piece) else None)
        done_already = {f["name"] for f in record}
        if found and not (found if isinstance(found, set) else {found}) <= done_already:
            ask.append({"words": piece, "kind": "", "name": "", "why": "the reader skipped this"})
    # now look at the facts next to each other
    final = []
    allergic = {f["name"] for f in record if f["kind"] == "allergy"}
    for f in record:
        others = [g for g in record if g is not f and g["kind"] == f["kind"] and g["name"] == f["name"]]
        stopped = any(s["kind"] == "medicine" and s["when"] == "stopped" and substance(s["words"]) == f["name"] for s in left)
        if f["kind"] == "medicine" and f["name"] in allergic: why = "the note says they react to it"
        elif f["kind"] == "medicine" and stopped: why = "the note also says it was stopped"
        elif others and f["kind"] in ("medicine", "result"): why = "the note gives two different answers"
        else: why = None
        if why: ask.append({**f, "why": why})
        else: final.append(f)
    return {"record": final, "ask": ask, "left_out": left}


def matches(fact, answer):
    if fact["kind"] != answer["kind"] or fact["name"] != answer["name"]:
        return False
    if fact["kind"] == "medicine":
        want = answer["details"]
        d = (float(want[0].split()[0]), want[0].split()[1]) if want[0] else None
        return (same_dose(fact["dose"], d) or (fact["dose"] is None and d is None)) and (fact["often"] or "") == want[1]
    if fact["kind"] == "result":
        return [float(x) for x in answer["details"][0].split("/")] == [float(v) for v in fact["value"]]
    return True
