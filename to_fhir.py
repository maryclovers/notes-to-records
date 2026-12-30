# puts the facts into FHIR R4, the shape hospitals use to send records to each other.
# only things in "record" get in here. anything waiting for a person stays out.
#   python3 to_fhir.py test     writes one file per note into fhir/
import json, sys, uuid
from pathlib import Path
from codes import CONDITIONS, RESULTS, SUBSTANCES
from decide import decide
from marked import load

SNOMED, LOINC, UCUM = "http://snomed.info/sct", "http://loinc.org", "http://unitsofmeasure.org"
WHEN = "2026-12-30T10:00:00Z"
T = "http://terminology.hl7.org/CodeSystem/"
VITALS = {"blood pressure", "weight", "pulse", "oxygen level", "temperature"}
SPELL = {"mg": "mg", "ug": "microgram", "[IU]": "unit"}


def one(system, code, words=None):
    c = {"coding": [{"system": system, "code": code, **({"display": words} if words else {})}]}
    return c


def quantity(n, unit, spelled=None):
    return {"value": int(n) if float(n).is_integer() else n, "unit": spelled or unit, "system": UCUM, "code": unit}


def bundle(ref, record):
    new = lambda what: "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"notes-to-records/{ref}/{what}"))
    who = {"reference": new("patient")}
    entries = [{"fullUrl": who["reference"], "resource": {"resourceType": "Patient", "name": [{"text": f"Made-up patient {ref}"}]}}]
    for n, f in enumerate(record):
        said = [{"text": f"From the note: {f['words']}"}]
        if f["kind"] == "problem":
            code, official, _ = CONDITIONS[f["name"]]
            r = {"resourceType": "Condition", "clinicalStatus": one(T + "condition-clinical", "active"),
                 "verificationStatus": one(T + "condition-ver-status", "unconfirmed"), "category": [one(T + "condition-category", "encounter-diagnosis")],
                 "code": {**one(SNOMED, code, official), "text": f["name"]}, "subject": who, "recordedDate": WHEN, "note": said}
        elif f["kind"] == "allergy":
            r = {"resourceType": "AllergyIntolerance", "clinicalStatus": one(T + "allergyintolerance-clinical", "active"),
                 "verificationStatus": one(T + "allergyintolerance-verification", "unconfirmed"),
                 "code": {**one(SNOMED, SUBSTANCES[f["name"]]), "text": f["name"]}, "patient": who, "recordedDate": WHEN, "note": said}
        elif f["kind"] == "medicine":
            dosage = {"text": f["words"]}
            if f["often"] == "prn": dosage["asNeededBoolean"] = True
            elif f["often"]:
                times, per = f["often"].split("/")
                dosage["timing"] = {"repeat": {"frequency": int(times), "period": 1, "periodUnit": per}}
            if f["dose"]:
                dosage["doseAndRate"] = [{"doseQuantity": quantity(f["dose"][0], f["dose"][1], SPELL[f["dose"][1]])}]
            r = {"resourceType": "MedicationStatement", "status": "active",
                 "medicationCodeableConcept": {**one(SNOMED, SUBSTANCES[f["name"]]), "text": f["name"]},
                 "subject": who, "effectiveDateTime": WHEN, "dosage": [dosage], "note": said}
        else:
            code, _, unit, *_ = RESULTS[f["name"]]
            r = {"resourceType": "Observation", "status": "preliminary",
                 "category": [one(T + "observation-category", "vital-signs" if f["name"] in VITALS else "laboratory")],
                 "code": {**one(LOINC, code), "text": f["name"]}, "subject": who, "effectiveDateTime": WHEN, "note": said}
            if f["name"] == "blood pressure":
                r["component"] = [{"code": one(LOINC, c), "valueQuantity": quantity(v, unit)} for c, v in zip(("8480-6", "8462-4"), f["value"])]
            else:
                r["valueQuantity"] = quantity(f["value"][0], unit)
            if f["name"] == "oxygen level":      # the official rules want this second code next to it
                r["code"]["coding"].append({"system": LOINC, "code": "2708-6"})
        entries.append({"fullUrl": new(n), "resource": r})
    return {"resourceType": "Bundle", "type": "collection", "timestamp": WHEN, "entry": entries}


if __name__ == "__main__":
    here = Path(__file__).parent
    read = json.loads((here / "read" / f"ai_{sys.argv[1]}.json").read_text())
    (here / "fhir").mkdir(exist_ok=True)
    for note in load(sys.argv[1]):
        d = decide(note["text"], read[note["ref"]]["items"])
        (here / "fhir" / f"{note['ref']}.json").write_text(json.dumps(bundle(note["ref"], d["record"]), indent=1))
