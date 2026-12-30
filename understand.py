# turns the words people use into numbers and names a computer can compare. no AI in here.
import re
from codes import CONDITIONS, OTHER_NAMES, RESULTS, SUBSTANCES

TIMES = [(r"\b(qds|four times (a|per) day|four times daily)\b", "4/d"), (r"\b(tds|three times (a|per) day|three times daily)\b", "3/d"),
         (r"\b(bd|twice (a|per) day|twice daily)\b", "2/d"), (r"\b(weekly|once (a|per) week|once weekly|every (mon|tues|wednes|thurs|fri|satur|sun)day|(mon|tues|wednes|thurs|fri|satur|sun)days)\b", "1/wk"),
         (r"\b(prn|as required|as needed|when needed|when required)\b", "prn"),
         (r"\b(od|om|nocte|mane|once (a|per) day|once daily|daily|each morning|at night|at bedtime|at tea ?time|with tea)\b", "1/d")]
UNITS = {"micrograms": "ug", "microgram": "ug", "mcg": "ug", "mg": "mg", "g": "mg", "units": "[IU]", "unit": "[IU]", "u": "[IU]"}


def how_often(words):
    # ON in capitals is "every night" on a chart. "on" in small letters is just the word
    if re.search(r"\bON\b", words) and not words.isupper():
        return "1/d"
    # weekly is looked for first, because reading a weekly medicine as daily can kill somebody
    for pattern, code in sorted(TIMES, key=lambda t: t[1] != "1/wk"):
        if re.search(pattern, words.lower()):
            return code
    return None


def dose(words):
    m = re.search(r"(\d+(?:\.\d+)?)\s*(micrograms?|mcg|mg|g|units?|u)\b", words.lower())
    if not m:
        return None
    n = float(m[1]) * (1000 if m[2] == "g" else 1)
    return n, UNITS[m[2]]


def doses(words):
    return {m[0].replace(" ", "") for m in re.finditer(r"\d+(?:\.\d+)?\s*(?:micrograms?|mcg|mg|g|units?|u)\b", words.lower())}


def same_dose(a, b):
    as_ug = lambda d: (d[0] * 1000, "ug") if d[1] == "mg" else d
    return a is not None and b is not None and as_ug(a)[1] == as_ug(b)[1] and abs(as_ug(a)[0] - as_ug(b)[0]) < 1e-6


def substance(name):
    name = re.sub(r"[^a-z ]", "", name.lower()).strip()
    name = OTHER_NAMES.get(name, name)
    if name in SUBSTANCES:
        return name
    for n in sorted(list(SUBSTANCES) + list(OTHER_NAMES), key=len, reverse=True):
        if re.search(rf"\b{n}\b", name):
            return OTHER_NAMES.get(n, n)
    return None


def condition(name):
    name = re.sub(r"[^a-z0-9 ]", " ", name.lower())
    best = None
    for key, (_, _, words) in CONDITIONS.items():
        for w in [key] + words:
            if re.search(rf"\b{w}\b", name) and (best is None or len(w) > len(best[1])):
                best = (key, w)
    return best[0] if best else None


def conditions_in(words):
    words = re.sub(r"[^a-z0-9 ]", " ", words.lower())
    return {k for k, (_, _, ways) in CONDITIONS.items() if any(re.search(rf"\b{w}\b", words) for w in [k] + ways)}


RESULT_WORDS = {"hba1c": ["hba1c"], "blood pressure": ["bp", "blood pressure"], "weight": ["wt", "weight", "kg"], "pulse": ["hr", "pulse", "heart rate", "bpm"],
                "oxygen level": ["sats", "spo2", "oxygen", "saturation", "saturations"], "temperature": ["temp", "temperature", "t"], "egfr": ["egfr"],
                "potassium": ["k", "potassium"], "sodium": ["na", "sodium"], "creatinine": ["creat", "creatinine"], "haemoglobin": ["hb", "haemoglobin", "hemoglobin"],
                "inr": ["inr"], "urate": ["urate"], "tsh": ["tsh"], "crp": ["crp"], "peak flow": ["peak flow", "pf", "pef"]}


def result_name(name):
    name = re.sub(r"(\d)(kg|bpm)\b", r"\1 \2", name.lower().replace("+", ""))
    if name in RESULTS:
        return name
    hits = [(len(w), k) for k, ws in RESULT_WORDS.items() for w in ws if re.search(rf"\b{re.escape(w)}\b", name)]
    return max(hits)[1] if hits else None


def cut(text):
    """the note in small pieces, at every full stop, comma, "and", "with", "but" or "so". 2.5mg stays in one piece"""
    return [p.strip(" .,;") for p in re.split(r"[.,;]\s+|\s+(?=(?:and|with|but|so|on|in)\s)", text) if p.strip(" .,;")]
