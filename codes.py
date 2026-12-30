# the codes. every one was looked up on a public terminology server on 30 December 2026.
# SNOMED CT is what NHS systems use for problems and medicines, LOINC is what I used for results.
# "words" are the ways people write the thing down.
CONDITIONS = {
    "type 2 diabetes": ("44054006", "Type 2 diabetes mellitus", ["t2dm", "type 2 diabetes", "type two diabetes"]),
    "type 1 diabetes": ("46635009", "Type 1 diabetes mellitus", ["t1dm", "type 1 diabetes"]),
    "high blood pressure": ("59621000", "Essential hypertension", ["htn", "hypertension", "high blood pressure"]),
    "asthma": ("195967001", "Asthma", ["asthma", "asthmatic"]),
    "copd": ("13645005", "Chronic obstructive pulmonary disease", ["copd"]),
    "atrial fibrillation": ("49436004", "Atrial fibrillation", ["af", "atrial fibrillation"]),
    "heart failure": ("84114007", "Heart failure", ["hf", "heart failure", "hfref"]),
    "chronic kidney disease stage 3": ("433144002", "Chronic kidney disease stage 3", ["ckd 3", "ckd3", "ckd stage 3", "stage 3 kidney disease"]),
    "underactive thyroid": ("40930008", "Hypothyroidism", ["hypothyroid", "hypothyroidism", "underactive thyroid"]),
    "depression": ("35489007", "Depressive disorder", ["depression"]),
    "anxiety": ("48694002", "Anxiety", ["anxiety", "anxious"]),
    "osteoarthritis": ("396275006", "Osteoarthritis", ["oa", "osteoarthritis"]),
    "rheumatoid arthritis": ("69896004", "Rheumatoid arthritis", ["ra", "rheumatoid arthritis", "rheumatoid"]),
    "gout": ("90560007", "Gout", ["gout"]),
    "acid reflux": ("235595009", "Gastroesophageal reflux disease", ["gord", "reflux"]),
    "epilepsy": ("84757009", "Epilepsy", ["epilepsy"]),
    "migraine": ("37796009", "Migraine", ["migraine", "migraines"]),
    "iron deficiency anaemia": ("87522002", "Iron deficiency anemia", ["iron deficiency anaemia", "low iron anaemia", "ida"]),
    "osteoporosis": ("64859006", "Osteoporosis", ["osteoporosis"]),
    "urinary tract infection": ("68566005", "Urinary tract infectious disease", ["uti", "urinary tract infection", "water infection"]),
    "pneumonia": ("233604007", "Pneumonia", ["pneumonia", "community acquired pneumonia"]),
    "cellulitis": ("128045006", "Cellulitis", ["cellulitis"]),
    "deep vein thrombosis": ("128053003", "Deep venous thrombosis", ["dvt", "deep vein thrombosis"]),
    "stroke": ("230690007", "Cerebrovascular accident", ["stroke"]),
    "psoriasis": ("9014002", "Psoriasis", ["psoriasis"]),
    "eczema": ("24079001", "Atopic dermatitis", ["eczema"]),
    "heart attack": ("22298006", "Myocardial infarction", ["mi", "heart attack", "myocardial infarction"]),
    "angina": ("194828000", "Angina pectoris", ["angina"]),
    "high cholesterol": ("13644009", "Hypercholesterolemia", ["high cholesterol", "raised cholesterol", "hypercholesterolaemia"]),
    "enlarged prostate": ("266569009", "Benign prostatic hyperplasia", ["bph", "enlarged prostate"]),
}
_S = """metformin 372567009|gliclazide 395731001|insulin glargine 411529005|amlodipine 386864001|ramipril 386872004|losartan 373567002
bisoprolol 386868003|furosemide 387475002|atorvastatin 373444002|simvastatin 387584000|warfarin 372756006|apixaban 698090000
levothyroxine 710809001|sertraline 372594008|citalopram 372596005|amitriptyline 372726002|allopurinol 387135004|colchicine 387413002
methotrexate 387381009|folic acid 63718003|omeprazole 387137007|lansoprazole 386888004|levetiracetam 387000003|sodium valproate 387481005
ferrous sulfate 387402000|alendronic acid 391730008|nitrofurantoin 373543005|trimethoprim 387179001|amoxicillin 372687004|doxycycline 372478003
flucloxacillin 387544009|clarithromycin 387487009|paracetamol 387517004|ibuprofen 387207008|naproxen 372588000|codeine 387494007
prednisolone 116601002|salbutamol 372897005|tiotropium 409169006|tamsulosin 372509005|aspirin 387458008|clopidogrel 386952008
spironolactone 387078006|dapagliflozin 703674001|candesartan 372512008|digoxin 387461009
penicillin 764146007|morphine 373529000|lamotrigine 387562000|latex 111088007|egg 102263004"""
SUBSTANCES = {k: v for k, v in (x.rsplit(" ", 1) for x in _S.replace("\n", "|").split("|"))}
OTHER_NAMES = {"mtx": "methotrexate", "fluclox": "flucloxacillin", "pred": "prednisolone", "amox": "amoxicillin", "simva": "simvastatin",
               "glargine": "insulin glargine", "lantus": "insulin glargine", "alendronate": "alendronic acid", "ferrous sulphate": "ferrous sulfate",
               "pen": "penicillin", "acetaminophen": "paracetamol", "valproate": "sodium valproate"}
# name, code, official name, unit code, and the range I would believe before asking somebody
RESULTS = {
    "hba1c": ("59261-8", "HbA1c", "mmol/mol", 15, 200), "blood pressure": ("85354-9", "Blood pressure", "mm[Hg]", 30, 280),
    "weight": ("29463-7", "Weight", "kg", 1, 300), "pulse": ("8867-4", "Pulse", "/min", 20, 250),
    "oxygen level": ("59408-5", "Oxygen level", "%", 50, 100), "temperature": ("8310-5", "Temperature", "Cel", 30, 43),
    "egfr": ("98979-8", "eGFR", "mL/min/{1.73_m2}", 2, 150), "potassium": ("2823-3", "Potassium", "mmol/L", 1.5, 9),
    "sodium": ("2951-2", "Sodium", "mmol/L", 100, 180), "creatinine": ("14682-9", "Creatinine", "umol/L", 15, 2000),
    "haemoglobin": ("718-7", "Haemoglobin", "g/L", 30, 250), "inr": ("34714-6", "INR", "{INR}", 0.8, 15),
    "urate": ("14933-6", "Urate", "umol/L", 50, 1500), "tsh": ("3016-3", "TSH", "m[IU]/L", 0.01, 150),
    "crp": ("1988-5", "CRP", "mg/L", 0, 600), "peak flow": ("33452-4", "Peak flow", "L/min", 50, 900),
}
