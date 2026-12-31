# Clinical Notes to Coded Records

**Whose stroke was it?**

**[Try it](https://maryclovers.github.io/notes-to-records/)**

"Mum had a stroke." Get that wrong and it is on her daughter's record for life.

Hospitals have years of notes like that, just typing. When they move to a new system, somebody has to pull out the problems, the medicines, the allergies and the results and put each one in the right box. This does that with a small AI, and it asks a person when it is not sure. All the notes are made up and I wrote them.

## What happened

I tested two readers. One is an AI, Qwen3 with 4 billion settings, running on two ordinary processor cores with nothing sent to the internet. The other one has no AI, it just looks for words it knows. After both of them, the same plain code decides what goes in, what is left out and what a person has to look at.

First 50 notes, 235 facts and 75 traps:

| | With the AI | Just looking for words |
|---|---|---|
| Right, straight onto the record | 191 | 204 |
| Wrong, and nobody asked | 4 | 8 |

A trap is something like her mum's stroke, a medicine she stopped or a heart attack in 2011. Both readers made the same 4 mistakes with medicines, so those were my code and not the reading:

- I had told it ON means at night, which it does on a drug chart. It read "better **on** lansoprazole 15mg" as a bedtime dose.
- "Levothyroxine 125mcg OD, TSH 0.1 so too much. Drop to 100mcg." It kept the 125.
- "Folic acid 5mg, Fridays" and "Metformin 500mg with tea" lost the second half.

I fixed those. Then I wrote 25 new notes, because marking it again on the ones I had just looked at proves nothing. 117 facts and 36 traps:

| | With the AI | Just looking for words |
|---|---|---|
| Right, straight onto the record | 102 | 104 |
| Sent to a person | 14 | 12 |
| Wrong, and nobody asked | **0** | 2 |
| Missed | 1 | 1 |

**The one it missed was an allergy.** "Amoxicillin rash as a child", and it decided that was in the past. That is the mistake that could kill somebody, so allergies are not allowed to be dropped any more, it has to ask. I have not marked it on new notes since.

So the AI did not find more. It made fewer mistakes that nobody would notice, because it understood that cellulitis in 2023 is not cellulitis now. The price is that it asks more, 36 questions over 25 notes instead of 27.

## How it works

1. The note is cut into pieces at the commas and full stops. The AI sees the whole note and says what each piece is. It never copies anything out, so it cannot make up a quote.
2. Plain code reads the dose, the times and the results off that piece. The AI's own numbers are never used.
3. More plain code looks for trouble. A weekly medicine with no "weekly". A medicine they are allergic to. Two different answers for the same thing. The word "mum". Anything like that goes to a person.
4. What is left gets its code, SNOMED CT for problems and medicines and LOINC for results, and goes into FHIR. That is the format hospitals use to send records to each other.

All 75 records went through the [official FHIR checker](https://github.com/hapifhir/org.hl7.fhir.core), which also looks up every code, and there were no errors.

## Run it

```
pip install -r requirements.txt
python3 read_ai.py fresh      # downloads the model the first time, about 2.5 GB, then 20 seconds a note
python3 read_rules.py fresh
python3 score.py fresh
python3 to_fhir.py fresh
```

The readings are saved in `read/`, so `score.py` and the 25 tests work without the model. `first_marks.txt` and `fresh_marks.txt` are what came out the first time, before I fixed anything.

## What it does not do

- I wrote the notes and the word list, so the word reader had a head start. Real notes are longer and messier.
- It knows 30 problems, 51 medicines and allergies and 16 results. Anything else goes to a person.
- NHS systems use dm+d codes for medicines. I used SNOMED CT because the checker can look it up, so that part would have to change.
- Nobody clinical has checked it. Everything it writes is marked unconfirmed.
