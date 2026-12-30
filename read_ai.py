# the AI reader. Qwen3 4B, a small open model, running on two ordinary processor cores with nothing sent anywhere.
# the note is cut into pieces first and the AI only says what each piece is, so it cannot make up a quote.
#   python3 read_ai.py practice   or   python3 read_ai.py test
import json, sys, time
from pathlib import Path
from llama_cpp import Llama
from llama_cpp.llama_grammar import LlamaGrammar
from marked import load
from understand import cut

# the only answers it is allowed to give for a piece
SHAPE = r"""
root ::= " " ("nothing" | kind ", " when ", " name) "\n"
kind ::= "problem" | "medicine" | "result" | "allergy"
when ::= "now" | "past" | "stopped" | "planned" | "maybe" | "not present" | "family"
name ::= [A-Za-z0-9] [A-Za-z0-9 '/-]{1,40}
"""

RULES = """You read short NHS clinical notes, cut into pieces. After each piece write what it is, as kind, when, name. Write nothing if the piece has no problem, medicine, test result or allergy in it.
kind: problem, medicine, result or allergy
when: now (the patient has it, takes it, or it was measured at this visit), past (over, or an older result), stopped (a medicine no longer taken), planned (not started), maybe (being looked into, or a question mark), not present (the note says they do not have it), family (a relative has it)
name: the full plain name, with abbreviations written out
A medicine the patient must not have because of a reaction is an allergy."""
EXAMPLE = ("67M with T2DM and HTN. Metformin 500mg BD, amlodipine 5mg OD. Gliclazide stopped. BP 140/80, HbA1c 60, was 72. ?AF. No asthma. Brother had a stroke. Lives alone. Allergic to penicillin.",
           ["nothing", "problem, now, type 2 diabetes", "problem, now, hypertension", "medicine, now, metformin", "medicine, now, amlodipine",
            "medicine, stopped, gliclazide", "result, now, blood pressure", "result, now, HbA1c", "result, past, HbA1c", "problem, maybe, atrial fibrillation",
            "problem, not present, asthma", "problem, family, stroke", "nothing", "allergy, now, penicillin"])


def main(which):
    from huggingface_hub import hf_hub_download
    ai = Llama(hf_hub_download("Qwen/Qwen3-4B-GGUF", "Qwen3-4B-Q4_K_M.gguf"), n_ctx=4096, n_threads=2, seed=1, verbose=False)
    shape = LlamaGrammar.from_string(SHAPE, verbose=False)
    out = Path(__file__).with_name("read") / f"ai_{which}.json"
    out.parent.mkdir(exist_ok=True)
    done = json.loads(out.read_text()) if out.exists() else {}
    turn = lambda who, words: f"<|im_start|>{who}\n{words}<|im_end|>\n"
    quiet = "<think>\n\n</think>\n\n"
    example = "\n".join(f"{p} = {a}" for p, a in zip(cut(EXAMPLE[0]), EXAMPLE[1], strict=True))
    start_of_chat = turn("system", RULES) + turn("user", EXAMPLE[0] + " /no_think") + turn("assistant", quiet + example)
    for note in load(which):
        if note["ref"] in done:
            continue
        start, items = time.time(), []
        chat = start_of_chat + turn("user", note["text"] + " /no_think") + "<|im_start|>assistant\n" + quiet
        # one piece at a time. it sees the whole note, the piece, and everything it has already said
        for piece in cut(note["text"]):
            chat += f"{piece} ="
            said = ai.create_completion(chat, grammar=shape, temperature=0, max_tokens=40)["choices"][0]["text"].strip()
            chat += f" {said}\n"
            if said.count(", ") >= 2:
                kind, when, name = said.split(", ", 2)
                items.append({"words": piece, "kind": kind, "when": when, "name": name})
        done[note["ref"]] = {"items": items, "seconds": round(time.time() - start, 1)}
        out.write_text(json.dumps(done, indent=1))
        print(note["ref"], done[note["ref"]]["seconds"], len(items), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
