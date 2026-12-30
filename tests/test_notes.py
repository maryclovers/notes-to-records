import json, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parents[1]))
from decide import decide
from marked import load
from read_rules import read
from score import score
from to_fhir import bundle
from understand import condition, cut, dose, how_often, same_dose

item = lambda words, kind, name, when="now": {"words": words, "kind": kind, "name": name, "when": when}


@pytest.mark.parametrize("words, want", [("metformin 1g BD", (1000, "mg")), ("levothyroxine 75 mcg", (75, "ug")), ("bisoprolol 1.25mg", (1.25, "mg")), ("Lantus 14u", (14, "[IU]")), ("salbutamol prn", None)])
def test_doses(words, want): assert dose(words) == want


def test_a_milligram_is_a_thousand_micrograms():
    assert same_dose((0.05, "mg"), (50, "ug")) and not same_dose((5, "mg"), (50, "ug"))


@pytest.mark.parametrize("words, want", [("15mg once a week", "1/wk"), ("70mg every Sunday", "1/wk"), ("5mg OD", "1/d"), ("20mg ON", "1/d"), ("better on lansoprazole 15mg", None), ("500mg QDS", "4/d")])
def test_how_often(words, want): assert how_often(words) == want


def test_a_full_stop_inside_a_dose_does_not_cut_it():
    assert cut("Bisoprolol 1.25mg OD. BP 120/70") == ["Bisoprolol 1.25mg OD", "BP 120/70"]


def test_something_the_note_does_not_say_never_goes_in():
    d = decide("Seen today. Well.", [item("diabetes", "problem", "type 2 diabetes")])
    assert not d["record"] and d["ask"][0]["why"] == "these words are not in the note"


@pytest.mark.parametrize("text, words", [("Mum had a stroke.", "stroke"), ("No asthma.", "asthma"), ("?DVT, scan booked.", "?DVT")])
def test_it_asks_when_the_reader_ignores_the_word_in_front(text, words):
    d = decide(text, [item(words, "problem", words.strip("?"))])
    assert not d["record"] and d["ask"]


def test_a_weekly_medicine_with_no_week_goes_to_a_person():
    d = decide("Methotrexate 10mg OD.", [item("Methotrexate 10mg OD", "medicine", "methotrexate")])
    assert not d["record"] and "once a week" in d["ask"][0]["why"]


def test_a_medicine_they_react_to_goes_to_a_person():
    text = "Penicillin allergy. Penicillin 500mg QDS."
    d = decide(text, [item("Penicillin allergy", "allergy", "penicillin"), item("Penicillin 500mg QDS", "medicine", "penicillin")])
    assert [f["kind"] for f in d["record"]] == ["allergy"] and d["ask"]


def test_an_allergy_is_never_just_dropped():
    d = decide("Amoxicillin rash as a child.", [item("Amoxicillin rash as a child", "allergy", "amoxicillin", "past")])
    assert d["ask"]


def test_two_answers_for_the_same_thing_go_to_a_person():
    d = decide("HbA1c 60. HbA1c 71.", [item("HbA1c 60", "result", "HbA1c"), item("HbA1c 71", "result", "HbA1c")])
    assert not d["record"] and len(d["ask"]) == 2


@pytest.mark.parametrize("which", ["test", "fresh"])
def test_the_saved_readings_still_give_the_marks_in_the_readme(which):
    total, wrong, _ = score(which, "ai")
    assert (which, total["right"], total["wrong"]) in (("test", 192, 1), ("fresh", 102, 0))


def test_what_is_waiting_for_a_person_is_not_in_the_fhir():
    d = decide("Mum had a stroke. HTN.", read("Mum had a stroke. HTN."))
    b = json.dumps(bundle("x", d["record"]))
    assert "Essential hypertension" in b and "Cerebrovascular" not in b


def test_every_answer_can_be_found_in_its_note():
    for w in ("practice", "test", "fresh"):
        for n in load(w):
            for a in n["answers"]: assert n["text"][a["start"]:].startswith(a["words"])
