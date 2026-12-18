"""Pilot step 1: which lesson wording lets the model use the lesson in context (ceiling check).

Seed 69 only. Tries several wordings of each question form, with the lesson in context,
for 8 and 4 words. Results go to formats.log; the chosen wording is frozen in lessons.py.
"""
import random
import re
import sys

import torch

from run import Lab, load_cfg, words_of, log, DEV  # noqa: F401
from lessons import COLOURS, derangement, names_for


def table(n, Z, order, style):
    if style == "of":
        return (f"Here is the table for {n}. Every colour in it has exactly one {n}.\n"
                + "".join(f"{n} of {w} is {Z[w]}.\n" for w in order))
    if style == "arrow":
        return f"{n} table:\n" + "".join(f"{w} -> {Z[w]}\n" for w in order)


def main():
    cfg = load_cfg()
    if len(sys.argv) > 1:
        cfg["model"] = sys.argv[1]
    dtype = torch.bfloat16 if "4B" in cfg["model"] else torch.float32
    from transformers import AutoModelForCausalLM, AutoTokenizer
    lab = Lab.__new__(Lab)
    lab.cfg = cfg
    lab.tok = AutoTokenizer.from_pretrained(cfg["model"])
    lab.eot = lab.tok.convert_tokens_to_ids("<|endoftext|>")
    lab.model = AutoModelForCausalLM.from_pretrained(cfg["model"], dtype=dtype).to(DEV).eval()
    gc = lab.model.generation_config
    gc.temperature = gc.top_p = gc.top_k = None
    log("model", cfg["model"], dtype)
    for n_words in (8, 4):
        for seed in (69, 68):
            rng = random.Random(f"fmt-{seed}-{n_words}")
            n = names_for(seed)[0]
            words = rng.sample(COLOURS, n_words)
            Z = derangement(rng, words)
            order = words[:]
            rng.shuffle(order)
            pair = [words[0], words[1]]
            for style in ("of", "arrow"):
                ctx = table(n, Z, order, style)
                demo = f"{n} also works on lists, word by word: {n} of {' '.join(pair)} is {' '.join(Z[w] for w in pair)}.\n"
                forms = {
                    "direct": [(f"{n} of {w} is", Z[w], "w") for w in words],
                    "direct_arrow": [(f"{w} ->", Z[w], "w") for w in words],
                    "applied_demo": [(f"{n} of {a} {b} {c} is", [Z[a], Z[b], Z[c]], "l")
                                     for a, b, c in [rng.sample(words, 3) for _ in range(16)]],
                    "chained_bare": [(f"{n} of {n} of {w} is", Z[Z[w]], "w") for w in words],
                    "chained_the": [(f"{n} of the {n} of {w} is", Z[Z[w]], "w") for w in words],
                    "chained_steps": [(f"{n} of the {n} of {w}. Step by step: {n} of {w} is", Z[Z[w]], "last") for w in words],
                    "inverse_turns": [(f"The word that {n} turns into {Z[w]} is", w, "w") for w in words],
                    "inverse_what": [(f"{n} of what is {Z[w]}? {n} of", w, "w") for w in words],
                    "inverse_which": [(f"Which colour has {Z[w]} as its {n}? Answer:", w, "w") for w in words],
                    "inverse_blank": [(f"{n} of ___ is {Z[w]}. The blank is", w, "w") for w in words],
                    "inverse_arrow": [(f"? -> {Z[w]}. The ? is", w, "w") for w in words],
                }
                for form, items in forms.items():
                    c = ctx + ("\n" if "applied" not in form else demo + "\n")
                    prompts = [lab.seq(lab.enc(c), lab.enc(q)) for q, _, _ in items]
                    gens = lab.generate(prompts, 24)
                    ok = 0
                    for (q, exp, kind), g in zip(items, gens):
                        line = words_of(g.split("\n")[0])
                        if kind == "w":
                            ok += bool(line) and line[0] == exp
                        elif kind == "l":
                            ok += line[:3] == exp
                        else:
                            cols = [x for x in line if x in COLOURS]
                            ok += bool(cols) and cols[-1] == exp
                    ex = repr(gens[0][:60])
                    log(f"words={n_words} seed={seed} style={style:5s} {form:15s} {ok}/{len(items)}  e.g. {items[0][0]!r} -> {ex}")




# ---------------------------------------------------------------- round 2: a fixed preamble
FRAME = ("Facts and how to use them.\n"
         "next of 3 is 4.\nnext of 8 is 9.\n"
         "next of 2 5 7 is 3 6 8.\nnext of 1 4 is 2 5.\n"
         "next of the next of 3 is 5.\nnext of the next of 6 is 8.\n"
         "The number whose next is 7 is 6.\nThe number whose next is 2 is 1.\n\n")
FRAME_SHORT = ("Facts and how to use them.\n"
               "next of 3 is 4.\nnext of 2 5 7 is 3 6 8.\n"
               "next of the next of 3 is 5.\nThe number whose next is 7 is 6.\n\n")
FRAME_COT = ("Facts and how to use them.\n"
             "next of 3 is 4.\nnext of 8 is 9.\n"
             "next of 2 5 7 is 3 6 8.\nnext of 1 4 is 2 5.\n"
             "next of the next of 3: next of 3 is 4, next of 4 is 5.\n"
             "next of the next of 6: next of 6 is 7, next of 7 is 8.\n"
             "The number whose next is 7 is 6.\nThe number whose next is 2 is 1.\n\n")


def main2(model_name):
    import torch as _t
    from transformers import AutoModelForCausalLM, AutoTokenizer
    dtype = _t.bfloat16 if "4B" in model_name else _t.float32
    lab = Lab.__new__(Lab)
    lab.tok = AutoTokenizer.from_pretrained(model_name)
    lab.eot = lab.tok.convert_tokens_to_ids("<|endoftext|>")
    lab.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=dtype).to(DEV).eval()
    gc = lab.model.generation_config
    gc.temperature = gc.top_p = gc.top_k = None
    log("round 2 (preamble)", model_name, dtype)
    for n_words in (8, 5):
        tot = {}
        for seed in (69, 68, 67):
            rng = random.Random(f"fmt-{seed}-{n_words}")
            n = names_for(seed)[0]
            words = rng.sample(COLOURS, n_words)
            Z = derangement(rng, words)
            order = words[:]
            rng.shuffle(order)
            ctx = table(n, Z, order, "of") + "\n"
            trip = [rng.sample(words, 3) for _ in range(16)]
            forms = {
                "direct": (FRAME, [(f"{n} of {w} is", Z[w], "w") for w in words]),
                "applied": (FRAME, [(f"{n} of {' '.join(t)} is", [Z[x] for x in t], "l") for t in trip]),
                "chained": (FRAME, [(f"{n} of the {n} of {w} is", Z[Z[w]], "w") for w in words]),
                "chained_cot": (FRAME_COT, [(f"{n} of the {n} of {w}:", Z[Z[w]], "last") for w in words]),
                "inverse": (FRAME, [(f"The colour whose {n} is {Z[w]} is", w, "w") for w in words]),
                "chained_short": (FRAME_SHORT, [(f"{n} of the {n} of {w} is", Z[Z[w]], "w") for w in words]),
                "inverse_short": (FRAME_SHORT, [(f"The colour whose {n} is {Z[w]} is", w, "w") for w in words]),
                "applied_short": (FRAME_SHORT, [(f"{n} of {' '.join(t)} is", [Z[x] for x in t], "l") for t in trip]),
                "chained_noframe": ("", [(f"{n} of the {n} of {w} is", Z[Z[w]], "w") for w in words]),
                "inverse_noframe": ("", [(f"The colour whose {n} is {Z[w]} is", w, "w") for w in words]),
            }
            for form, (frame, items) in forms.items():
                for with_ctx in (False, True):
                    prompts = [[lab.eot] + lab.enc(frame) + (lab.enc(ctx) if with_ctx else []) + lab.enc(q)
                               for q, _, _ in items]
                    gens = lab.generate(prompts, 28, bs=16)
                    ok = 0
                    for (q, exp, kind), g in zip(items, gens):
                        line = words_of(g.split("\n")[0])
                        if kind == "w":
                            ok += bool(line) and line[0] == exp
                        elif kind == "l":
                            ok += line[:3] == exp
                        else:
                            cols = [x for x in line if x in COLOURS]
                            ok += bool(cols) and cols[-1] == exp
                    key = (form, with_ctx)
                    a, b = tot.get(key, (0, 0))
                    tot[key] = (a + ok, b + len(items))
                    if with_ctx and seed == 69:
                        log(f"   e.g. {items[0][0]!r} -> {gens[0][:70]!r}")
        for (form, with_ctx), (a, b) in tot.items():
            log(f"words={n_words} {form:12s} {'ceiling' if with_ctx else 'floor  '} {a}/{b} = {a / b:.0%}")


# ---------------------------------------------------------------- round 3: applied and inverse wordings (4B)
FRAME3 = ("Facts and how to use them.\n"
          "next of 3 is 4.\n"
          "next of each of 2 5 7: 3 6 8.\n"
          "next of the next of 3: next of 3 is 4, next of 4 is 5.\n"
          "Which number has next 7? next of 6 is 7, so 6.\n\n")


def main3(model_name):
    import torch as _t
    from transformers import AutoModelForCausalLM, AutoTokenizer
    lab = Lab.__new__(Lab)
    lab.tok = AutoTokenizer.from_pretrained(model_name)
    lab.eot = lab.tok.convert_tokens_to_ids("<|endoftext|>")
    lab.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=_t.bfloat16).to(DEV).eval()
    gc = lab.model.generation_config
    gc.temperature = gc.top_p = gc.top_k = None
    log("round 3", model_name)
    tot = {}
    for seed in (69, 68, 67):
        rng = random.Random(f"fmt-{seed}-8")
        n = names_for(seed)[0]
        words = rng.sample(COLOURS, 8)
        Z = derangement(rng, words)
        order = words[:]
        rng.shuffle(order)
        ctx = table(n, Z, order, "of") + "\n"
        trip = [rng.sample(words, 3) for _ in range(16)]
        forms = {
            "applied_eachof": [(f"{n} of each of {' '.join(t)}:", [Z[x] for x in t], "l") for t in trip],
            "applied_list": [(f"{n} of {', '.join(t)}:", [Z[x] for x in t], "l") for t in trip],
            "chained_cot": [(f"{n} of the {n} of {w}:", Z[Z[w]], "last") for w in words],
            "inverse_cot": [(f"Which colour has {n} {Z[w]}?", w, "last") for w in words],
            "inverse_plain": [(f"Which colour has {n} {Z[w]}? It is", w, "w") for w in words],
            "direct": [(f"{n} of {w} is", Z[w], "w") for w in words],
        }
        for form, items in forms.items():
            for with_ctx in (False, True):
                prompts = [[lab.eot] + lab.enc(FRAME3) + (lab.enc(ctx) if with_ctx else []) + lab.enc(q)
                           for q, _, _ in items]
                gens = lab.generate(prompts, 28, bs=16)
                ok = 0
                for (q, exp, kind), g in zip(items, gens):
                    line = words_of(g.split("\n")[0])
                    if kind == "w":
                        ok += bool(line) and line[0] == exp
                    elif kind == "l":
                        ok += line[:3] == exp
                    else:
                        cols = [x for x in line if x in COLOURS]
                        ok += bool(cols) and cols[-1] == exp
                a, b = tot.get((form, with_ctx), (0, 0))
                tot[(form, with_ctx)] = (a + ok, b + len(items))
                if with_ctx and seed == 69:
                    log(f"   e.g. {items[0][0]!r} -> {gens[0][:80]!r}")
    for (form, with_ctx), (a, b) in tot.items():
        log(f"{form:15s} {'ceiling' if with_ctx else 'floor  '} {a}/{b} = {a / b:.0%}")


# ---------------------------------------------------------------- round 4: reversed sentence, list format (4B)
FRAME4 = ("Facts and how to use them.\n"
          "next of 3 is 4.\n"
          "next list: 2 5 7\nanswer: 3 6 8\n"
          "next of the next of 3: next of 3 is 4, next of 4 is 5.\n"
          "4 is the next of 3.\n\n")


def main4(model_name):
    import torch as _t
    from transformers import AutoModelForCausalLM, AutoTokenizer
    lab = Lab.__new__(Lab)
    lab.tok = AutoTokenizer.from_pretrained(model_name)
    lab.eot = lab.tok.convert_tokens_to_ids("<|endoftext|>")
    lab.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=_t.bfloat16).to(DEV).eval()
    gc = lab.model.generation_config
    gc.temperature = gc.top_p = gc.top_k = None
    log("round 4", model_name)
    for n_words in (8, 4):
        tot = {}
        for seed in (69, 68, 67, 66):
            rng = random.Random(f"fmt-{seed}-{n_words}")
            n = names_for(seed)[0]
            words = rng.sample(COLOURS, n_words)
            Z = derangement(rng, words)
            order = words[:]
            rng.shuffle(order)
            ctx = table(n, Z, order, "of") + "\n"
            trip = [[rng.choice(words) for _ in range(3)] for _ in range(16)]
            forms = {
                "applied_list": [(f"{n} list: {' '.join(t)}\nanswer:", [Z[x] for x in t], "l") for t in trip],
                "inverse_rev": [(f"{Z[w]} is the {n} of", w, "w") for w in words],
                "chained_cot": [(f"{n} of the {n} of {w}:", Z[Z[w]], "last") for w in words],
                "direct": [(f"{n} of {w} is", Z[w], "w") for w in words],
            }
            for form, items in forms.items():
                for with_ctx in (False, True):
                    prompts = [[lab.eot] + lab.enc(FRAME4) + (lab.enc(ctx) if with_ctx else []) + lab.enc(q)
                               for q, _, _ in items]
                    gens = lab.generate(prompts, 28, bs=16)
                    ok = 0
                    for (q, exp, kind), g in zip(items, gens):
                        line = words_of(g.split("\n")[0])
                        if kind == "w":
                            ok += bool(line) and line[0] == exp
                        elif kind == "l":
                            ok += line[:3] == exp
                        else:
                            cols = [x for x in line if x in COLOURS]
                            ok += bool(cols) and cols[-1] == exp
                    a, b = tot.get((form, with_ctx), (0, 0))
                    tot[(form, with_ctx)] = (a + ok, b + len(items))
                    if with_ctx and seed == 69:
                        log(f"   e.g. {items[0][0]!r} -> {gens[0][:80]!r}  (want {items[0][1]})")
        for (form, with_ctx), (a, b) in tot.items():
            log(f"words={n_words} {form:13s} {'ceiling' if with_ctx else 'floor  '} {a}/{b} = {a / b:.0%}")


# ---------------------------------------------------------------- round 5: working shown for applied and inverse (4B)
FRAME5 = ("Facts and how to use them.\n"
          "next of 3 is 4.\n"
          "next list: 2 5 7\nnext of 2 is 3, next of 5 is 6, next of 7 is 8\nanswer: 3 6 8\n"
          "next of the next of 3: next of 3 is 4, next of 4 is 5.\n"
          "4 is the next of: next of 3 is 4, so 3.\n\n")


def main5(model_name):
    import torch as _t
    from transformers import AutoModelForCausalLM, AutoTokenizer
    lab = Lab.__new__(Lab)
    lab.tok = AutoTokenizer.from_pretrained(model_name)
    lab.eot = lab.tok.convert_tokens_to_ids("<|endoftext|>")
    lab.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=_t.bfloat16).to(DEV).eval()
    gc = lab.model.generation_config
    gc.temperature = gc.top_p = gc.top_k = None
    log("round 5", model_name)
    tot = {}
    for seed in (69, 68, 67, 66):
        rng = random.Random(f"fmt-{seed}-8")
        n = names_for(seed)[0]
        words = rng.sample(COLOURS, 8)
        Z = derangement(rng, words)
        order = words[:]
        rng.shuffle(order)
        ctx = table(n, Z, order, "of") + "\n"
        trip = [[rng.choice(words) for _ in range(3)] for _ in range(16)]
        forms = {
            "applied_work": [(f"{n} list: {' '.join(t)}\n", [Z[x] for x in t], "ans") for t in trip],
            "inverse_work": [(f"{Z[w]} is the {n} of:", w, "last") for w in words],
            "inverse_rev": [(f"{Z[w]} is the {n} of", w, "w") for w in words],
            "chained_cot": [(f"{n} of the {n} of {w}:", Z[Z[w]], "last") for w in words],
            "direct": [(f"{n} of {w} is", Z[w], "w") for w in words],
        }
        for form, items in forms.items():
            for with_ctx in (False, True):
                prompts = [[lab.eot] + lab.enc(FRAME5) + (lab.enc(ctx) if with_ctx else []) + lab.enc(q)
                           for q, _, _ in items]
                gens = lab.generate(prompts, 48, bs=16)
                ok = 0
                for (q, exp, kind), g in zip(items, gens):
                    line = words_of(g.split("\n")[0])
                    if kind == "w":
                        ok += bool(line) and line[0] == exp
                    elif kind == "ans":
                        ans = [l for l in g.split("\n") if l.startswith("answer:")]
                        ok += bool(ans) and words_of(ans[0])[1:] == exp
                    else:
                        cols = [x for x in line if x in COLOURS]
                        ok += bool(cols) and cols[-1] == exp
                a, b = tot.get((form, with_ctx), (0, 0))
                tot[(form, with_ctx)] = (a + ok, b + len(items))
                if with_ctx and seed == 69:
                    log(f"   e.g. {items[0][0]!r} -> {gens[0][:110]!r}  (want {items[0][1]})")
    for (form, with_ctx), (a, b) in tot.items():
        log(f"{form:13s} {'ceiling' if with_ctx else 'floor  '} {a}/{b} = {a / b:.0%}")


# ---------------------------------------------------------------- round 6: the candidate frozen preamble (4B)
FRAME6 = ("Facts and how to use them.\n"
          "next of 3 is 4.\n"
          "next of each of 2 5 7: next of 2 is 3, next of 5 is 6, next of 7 is 8.\n"
          "next of the next of 3: next of 3 is 4, next of 4 is 5.\n"
          "4 is the next of 3.\n\n")


def main6(model_name):
    import torch as _t
    from transformers import AutoModelForCausalLM, AutoTokenizer
    lab = Lab.__new__(Lab)
    lab.tok = AutoTokenizer.from_pretrained(model_name)
    lab.eot = lab.tok.convert_tokens_to_ids("<|endoftext|>")
    lab.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=_t.bfloat16).to(DEV).eval()
    gc = lab.model.generation_config
    gc.temperature = gc.top_p = gc.top_k = None
    log("round 6", model_name)
    tot = {}
    for seed in (69, 68, 67, 66):
        rng = random.Random(f"fmt-{seed}-8")
        n = names_for(seed)[0]
        words = rng.sample(COLOURS, 8)
        Z = derangement(rng, words)
        order = words[:]
        rng.shuffle(order)
        ctx = table(n, Z, order, "of") + "\n"
        trip = [[rng.choice(words) for _ in range(3)] for _ in range(16)]
        forms = {
            "applied_each": [(f"{n} of each of {' '.join(t)}:", [Z[x] for x in t], "pairs") for t in trip],
            "inverse_rev": [(f"{Z[w]} is the {n} of", w, "w") for w in words],
            "chained_cot": [(f"{n} of the {n} of {w}:", Z[Z[w]], "last") for w in words],
            "chained_1step": [(f"{n} of the {n} of {w} is", Z[Z[w]], "w") for w in words],
            "direct": [(f"{n} of {w} is", Z[w], "w") for w in words],
        }
        for form, items in forms.items():
            for with_ctx in (False, True):
                prompts = [[lab.eot] + lab.enc(FRAME6) + (lab.enc(ctx) if with_ctx else []) + lab.enc(q)
                           for q, _, _ in items]
                gens = lab.generate(prompts, 40, bs=16)
                ok = 0
                for (q, exp, kind), g in zip(items, gens):
                    first = g.split("\n")[0]
                    line = words_of(first)
                    if kind == "w":
                        ok += bool(line) and line[0] == exp
                    elif kind == "pairs":
                        ok += [b for a, b in re.findall(r"of (\w+) is (\w+)", first.lower())] == exp
                    else:
                        cols = [x for x in line if x in COLOURS]
                        ok += bool(cols) and cols[-1] == exp
                a, b = tot.get((form, with_ctx), (0, 0))
                tot[(form, with_ctx)] = (a + ok, b + len(items))
                if with_ctx and seed == 69:
                    log(f"   e.g. {items[0][0]!r} -> {gens[0][:110]!r}  (want {items[0][1]})")
    for (form, with_ctx), (a, b) in tot.items():
        log(f"{form:13s} {'ceiling' if with_ctx else 'floor  '} {a}/{b} = {a / b:.0%}")


# ---------------------------------------------------------------- round 7: list task and inverse with the first step started (4B)
FRAME7 = ("Facts and how to use them.\n"
          "next of 3 is 4.\n"
          "next list: 2 5 7\nnext of 2 is 3, next of 5 is 6, next of 7 is 8\nanswer: 3 6 8\n"
          "next of the next of 3: next of 3 is 4, next of 4 is 5.\n"
          "Which number has next 7? next of 6 is 7, so 6.\n\n")


def main7(model_name):
    import torch as _t
    from transformers import AutoModelForCausalLM, AutoTokenizer
    lab = Lab.__new__(Lab)
    lab.tok = AutoTokenizer.from_pretrained(model_name)
    lab.eot = lab.tok.convert_tokens_to_ids("<|endoftext|>")
    lab.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=_t.bfloat16).to(DEV).eval()
    gc = lab.model.generation_config
    gc.temperature = gc.top_p = gc.top_k = None
    log("round 7", model_name)
    tot = {}
    for seed in (69, 68, 67, 66):
        rng = random.Random(f"fmt-{seed}-8")
        n = names_for(seed)[0]
        words = rng.sample(COLOURS, 8)
        Z = derangement(rng, words)
        order = words[:]
        rng.shuffle(order)
        ctx = table(n, Z, order, "of") + "\n"
        trip = [rng.sample(words, 3) for _ in range(16)]
        forms = {
            "applied_started": [(f"{n} list: {' '.join(t)}\n{n} of {t[0]} is", [Z[x] for x in t], "ans") for t in trip],
            "applied_bare": [(f"{n} list: {' '.join(t)}\n", [Z[x] for x in t], "ans") for t in trip],
            "inverse_started": [(f"Which colour has {n} {Z[w]}? {n} of", w, "so") for w in words],
            "inverse_question": [(f"Which colour has {n} {Z[w]}?", w, "so") for w in words],
            "inverse_rev": [(f"{Z[w]} is the {n} of", w, "w") for w in words],
            "chained_cot": [(f"{n} of the {n} of {w}:", Z[Z[w]], "lastis") for w in words],
            "direct": [(f"{n} of {w} is", Z[w], "w") for w in words],
        }
        for form, items in forms.items():
            for with_ctx in (False, True):
                prompts = [[lab.eot] + lab.enc(FRAME7) + (lab.enc(ctx) if with_ctx else []) + lab.enc(q)
                           for q, _, _ in items]
                gens = lab.generate(prompts, 40, bs=16)
                ok = 0
                for (q, exp, kind), g in zip(items, gens):
                    first = g.split("\n")[0].lower()
                    line = words_of(first)
                    if kind == "w":
                        ok += bool(line) and line[0] == exp
                    elif kind == "ans":
                        ans = [l for l in g.split("\n") if l.startswith("answer:")]
                        ok += bool(ans) and words_of(ans[0])[1:] == exp
                    elif kind == "so":
                        m = re.findall(r"so (\w+)", first)
                        ok += bool(m) and m[-1] == exp
                    else:
                        m = re.findall(r"\bis (\w+)", first)
                        ok += bool(m) and m[-1] == exp
                a, b = tot.get((form, with_ctx), (0, 0))
                tot[(form, with_ctx)] = (a + ok, b + len(items))
                if with_ctx and seed == 69:
                    log(f"   e.g. {items[0][0]!r} -> {gens[0][:110]!r}  (want {items[0][1]})")
    for (form, with_ctx), (a, b) in tot.items():
        log(f"{form:16s} {'ceiling' if with_ctx else 'floor  '} {a}/{b} = {a / b:.0%}")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "frame7":
        main7(sys.argv[1])
    elif len(sys.argv) > 2 and sys.argv[2] == "frame6":
        main6(sys.argv[1])
    elif len(sys.argv) > 2 and sys.argv[2] == "frame5":
        main5(sys.argv[1])
    elif len(sys.argv) > 2 and sys.argv[2] == "frame4":
        main4(sys.argv[1])
    elif len(sys.argv) > 2 and sys.argv[2] == "frame3":
        main3(sys.argv[1])
    elif len(sys.argv) > 2 and sys.argv[2] == "frame":
        main2(sys.argv[1])
    else:
        main()
