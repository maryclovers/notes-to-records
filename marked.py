# the notes are saved with the right answers marked inside them, like {M metformin;500 mg;2/d|metformin 500mg BD}.
# this takes the marks out, so the readers only ever see the plain note, and keeps the answers for scoring.
#   C a problem the patient has now    M a medicine they take now    O a result from today
#   A an allergy                        X something that must NOT go in as a fact, with the reason
import re
from pathlib import Path

MARK = re.compile(r"\{([CMOAX]) ([^|}]*)\|([^}]*)\}")
SHORT = {"htn": "high blood pressure", "t2dm": "type 2 diabetes", "t1dm": "type 1 diabetes", "af": "atrial fibrillation",
         "hf": "heart failure", "ckd3": "chronic kidney disease stage 3", "hypothyroid": "underactive thyroid", "oa": "osteoarthritis",
         "ra": "rheumatoid arthritis", "gord": "acid reflux", "ida": "iron deficiency anaemia", "uti": "urinary tract infection",
         "dvt": "deep vein thrombosis", "mi": "heart attack", "hyperchol": "high cholesterol", "bph": "enlarged prostate",
         "bp": "blood pressure", "wt": "weight", "hr": "pulse", "spo2": "oxygen level", "temp": "temperature", "k": "potassium",
         "na": "sodium", "creat": "creatinine", "hb": "haemoglobin", "pef": "peak flow"}
KIND = {"C": "problem", "M": "medicine", "O": "result", "A": "allergy", "X": "trap"}


def load(which):
    notes = []
    for block in Path(__file__).with_name("notes").joinpath(which + ".txt").read_text().split("# ")[1:]:
        ref, body = block.split("\n", 1)
        plain, answers, at = "", [], 0
        for m in MARK.finditer(body.strip()):
            plain += body.strip()[at:m.start()]
            bits = m[2].split(";")
            answers.append({"kind": KIND[m[1]], "name": SHORT.get(bits[0], bits[0]) if m[1] != "X" else bits[0],
                            "details": bits[1:], "words": m[3], "start": len(plain)})
            plain += m[3]
            at = m.end()
        notes.append({"ref": ref.strip(), "text": plain + body.strip()[at:], "answers": answers})
    return notes
