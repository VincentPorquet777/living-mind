"""Experiment 03: a rule, not a length (see BRIEF.md).

The world, its test sets and the exact-match scoring come unchanged from
experiment 01 (sleeplib.py is an unchanged copy of 01's run.py; world01.json is
01's frozen config). What a "recipe" may change is listed in BRIEF.md; every
recipe is a dict of options on top of RECIPE_01 below.

Usage:
  python run.py explore <attempt-id> --seeds 10,11 [--arms A]   # recipe from recipes.json
  python run.py confirm [--round 1|2]     # frozen config.json, seeds 20-24 (or 30-34), arms A B C
  python run.py ablate <name> --seeds 10,11,12,13,14 [--arms A]  # recipe from recipes.json
  python run.py check <attempt-id>        # build the data, print examples, run the length guard
  python run.py plots
"""
import argparse
import json
import random
import time
from pathlib import Path

import sleeplib as S  # sets USE_HUB_KERNELS before torch/transformers load
import torch

HERE = Path(__file__).parent
RESULTS = HERE / "results.json"
RECIPES = HERE / "recipes.json"
CONFIG = HERE / "config.json"
WORLD01 = json.loads((HERE / "world01.json").read_text())
VOCAB = set(WORLD01["vocab_words"])
MAX_TRAIN_WORDS = 5          # brief: no sequence of 6+ words in anything trained on
DEV_SEEDS = set(range(10, 15))
CONFIRM_SEEDS = {1: [20, 21, 22, 23, 24], 2: [30, 31, 32, 33, 34]}

RECIPE_01 = {
    "train_lens": [4, 5],        # lengths in every drip / wake check (01: 4-5)
    "format": "01",              # how the working is written: 01 | full | idx
    "offset_max": 0,             # idx format: positions numbered from a random start 1..offset_max
    "offset_fresh": False,       # idx format: new random start each time an example is shown
    "pos_line": False,
    "count_line": False,         # idx format: before a reversal, write its position numbers counting down ("back:")           # idx format: first copy the input with its position numbers ("pos:")
    "bricks_A": ["zarn", "mip", "dovo"],
    "lr": 2e-4, "lora_r": 16, "lora_alpha": 32,
    "replay_frac": 0.25,
    "focus_wrong": 0.0,          # share of new items drawn from drip items it currently gets wrong
    "practice": 0,               # self-made practice problems per check, kept only if the world agrees
    "practice_frac": 0.0,        # share of each batch drawn from verified practice
    "min_steps": 0,              # sleep may not end before this many steps
    "max_steps": 1500, "patience_checks": 15, "wake_acc": 0.9, "check_every": 20,
    "model": "Qwen/Qwen3-0.6B",
}

OPS = {"zarn": ["Z"], "mip": ["Z", "R"], "dovo": ["Z", "R", "Rot"],
       "kesh": ["K"], "lub": ["K", "App"], "rev": ["R"]}
TAG = {("Z",): "zarn", ("Z", "R"): "mip", ("Z", "R", "Rot"): "dovo",
       ("K",): "kesh", ("K", "App"): "lub", ("R",): "rev"}
ARMS = {"B": ["dovo"], "C": ["kesh", "lub", "dovo"]}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- data in a recipe's format
class FWorld:
    """01's world (same test sets), with drips and working lines set by the recipe."""

    def __init__(self, seed, R):
        self.R, self.seed = R, seed
        self.w = S.World(seed, WORLD01)
        self.vocab = self.w.vocab
        self.fresh_rng = random.Random(f"offsets-fresh-{seed}")
        tests = {tuple(s) for l in self.w.data for k in ("test", "long") for s in self.w.data[l][k]}
        self.data = {}
        for layer in ["zarn", "mip", "dovo", "kesh", "lub", "rev"]:
            base = self.w.data.get(layer)
            d = {}
            if base is not None:
                d["test"], d["long"] = base["test"], base["long"]
            lens = [n for n in R["train_lens"] if n + (layer == "lub") <= MAX_TRAIN_WORDS]
            if base is not None and lens == [4, 5] and layer != "rev":
                d["drip"], d["wake"] = base["drip"], base["wake"]       # exactly 01's
            else:
                rng = random.Random(f"drip03-{seed}-{layer}-{''.join(map(str, lens))}")
                used = set(tests)

                def sample(n):
                    out = []
                    while len(out) < n:
                        s = tuple(rng.choice(self.vocab) for _ in range(rng.choice(lens)))
                        if s not in used:
                            used.add(s)
                            out.append(list(s))
                    return out
                d["drip"], d["wake"] = sample(WORLD01["n_drip"]), sample(WORLD01["n_wake"])
            self.data[layer] = d
        # 8-9 words: new test, fixed here before any result, never regenerated
        rng = random.Random(f"data-{seed}-dovo-89")
        used, l89 = {tuple(s) for s in self.data["dovo"]["long"]}, []
        while len(l89) < WORLD01["n_long"]:
            s = tuple(rng.choice(self.vocab) for _ in range(rng.choice([8, 9])))
            if s not in used:
                used.add(s)
                l89.append(list(s))
        self.data["dovo"]["long89"] = l89
        self.data["mip"]["long89"] = l89

    def _op(self, op, items):
        if op == "Z": return [(i, self.w.Z[x]) for i, x in items]
        if op == "K": return [(i, self.w.K[x]) for i, x in items]
        if op == "R": return items[::-1]
        if op == "Rot": return items[1:] + items[:1]
        if op == "App": return items + items[:1]
        raise ValueError(op)

    def offset(self, layer, s, training):
        R = self.R
        if R["format"] != "idx":
            return None
        if training and R["offset_fresh"]:
            return self.fresh_rng.randint(1, R["offset_max"])
        return random.Random(f"off-{self.seed}-{layer}-{' '.join(s)}").randint(1, R["offset_max"])

    def example(self, layer, s, training=False):
        """(prompt, completion, first working line or None, answer line) - same shape as 01."""
        fmt = self.R["format"]
        off = self.offset(layer, s, training)
        cur = [(i + (off or 0), x) for i, x in enumerate(s)]
        stages, ops = [], OPS[layer]
        for k, op in enumerate(ops):
            cur = self._op(op, cur)
            stages.append((TAG[tuple(ops[:k + 1])], cur))
        plain = lambda it: " ".join(x for _, x in it)
        indexed = lambda it: " ".join(f"{i} {x}" for i, x in it)
        if fmt == "01":
            work = [f"{t}: {plain(it)}" for t, it in stages[-2:-1]]
        elif fmt == "full":
            work = [f"{t}: {plain(it)}" for t, it in stages[:-1]]
        elif fmt == "idx":
            work, prev = [], [(i + (off or 0), x) for i, x in enumerate(s)]
            for op, (t, it) in zip(ops, stages):
                if op == "R" and self.R.get("count_line"):
                    # numbers only, counting down: the order the reversal will need
                    work.append("back: " + " ".join(str(i) for i, _ in reversed(prev)))
                work.append(f"{t}: {indexed(it)}")
                prev = it
            if self.R.get("pos_line"):
                work = [f"pos: {indexed([(i + (off or 0), x) for i, x in enumerate(s)])}"] + work
        else:
            raise ValueError(fmt)
        lines = work + [f"answer: {plain(stages[-1][1])}"]
        prompt = f"{layer}: {' '.join(s)}\n"
        return prompt, "\n".join(lines) + "\n", (lines[0] if work else None), lines[-1]


def guard(text):
    """Refuse any training text with a line of 6+ colour words."""
    for ln in text.split("\n"):
        n = sum(t in VOCAB for t in ln.split())
        if n > MAX_TRAIN_WORDS:
            raise AssertionError(f"training text has {n} colour words in one line: {ln!r}")


# ---------------------------------------------------------------- model helpers
class Lab03(S.Lab):
    def train_batch(self, world, items):
        rows = []
        for layer, s in items:
            p, c, _, _ = world.example(layer, s, training=True)
            guard(p + c)
            pi, ci = self.enc(p), self.enc(c) + [self.eot]
            rows.append((pi + ci, [-100] * len(pi) + ci))
        L = max(len(r[0]) for r in rows)
        ids = torch.full((len(rows), L), self.eot)
        lab = torch.full((len(rows), L), -100)
        att = torch.zeros((len(rows), L), dtype=torch.long)
        for i, (x, y) in enumerate(rows):
            ids[i, :len(x)] = torch.tensor(x)
            lab[i, :len(y)] = torch.tensor(y)
            att[i, :len(x)] = 1
        return ids.to(self.dev), att.to(self.dev), lab.to(self.dev)

    @torch.no_grad()
    def mean_loss(self, model, world, layer, seqs):
        model.eval()
        tot, n = 0.0, 0
        for i in range(0, len(seqs), 32):
            ids, att, lab = self.train_batch(world, [(layer, s) for s in seqs[i:i + 32]])
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits = model(input_ids=ids, attention_mask=att).logits.float()
            lp = torch.nn.functional.cross_entropy(
                logits[:, :-1].reshape(-1, logits.size(-1)), lab[:, 1:].reshape(-1),
                ignore_index=-100, reduction="sum")
            tot += lp.item()
            n += (lab[:, 1:] != -100).sum().item()
        return tot / n

    @torch.no_grad()
    def evaluate(self, model, world, layer, seqs, keep_preds=False, want_correct=False):
        """Exact match on the answer: line, as in 01. Generation budget scales with the expected
        completion (the model chooses its own position numbers in the idx format)."""
        model.eval()
        ok, preds, correct = 0, [], []
        step = 64 if self.cfg["format"] != "idx" else 16   # long numbered working: keep the KV cache in VRAM
        for i in range(0, len(seqs), step):
            chunk = seqs[i:i + step]
            exs = [world.example(layer, s) for s in chunk]
            enc = [self.enc(e[0]) for e in exs]
            L = max(map(len, enc))
            ids = torch.full((len(enc), L), self.eot)
            att = torch.zeros((len(enc), L), dtype=torch.long)
            for j, x in enumerate(enc):
                ids[j, L - len(x):] = torch.tensor(x)
                att[j, L - len(x):] = 1
            max_new = max(len(self.enc(e[1])) for e in exs) + 12 + 4 * max(len(s) for s in chunk)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                out = model.generate(input_ids=ids.to(self.dev), attention_mask=att.to(self.dev),
                                     max_new_tokens=max_new, do_sample=False,
                                     eos_token_id=self.eot, pad_token_id=self.eot)
            for j, e in enumerate(exs):
                text = self.tok.decode(out[j, L:], skip_special_tokens=True)
                lines = [ln.strip() for ln in text.split("\n")]
                ans = next((ln for ln in lines if ln.startswith("answer:")), None)
                good = ans == e[3]
                ok += good
                correct.append(good)
                if keep_preds and not good and len(preds) < 6:
                    preds.append({"prompt": e[0].strip(), "want": e[1].strip(), "got": text.strip()[:300]})
        torch.cuda.empty_cache()
        r = {"acc": ok / len(seqs), "n": len(seqs)}
        if keep_preds:
            r["wrong_examples"] = preds
        if want_correct:
            r["correct"] = correct
        return r


# ---------------------------------------------------------------- one sleep (01's, plus recipe options)
def sleep(lab, model, world, layer, replay_layers, seed, cost):
    R = lab.cfg
    rng = random.Random(f"sleep-{seed}-{layer}-{'-'.join(replay_layers)}")
    prng = random.Random(f"practice-{seed}-{layer}")
    drip = world.data[layer]["drip"]
    wake = world.data[layer]["wake"]
    pool = [(l, s) for l in replay_layers for s in world.data[l]["drip"]]
    n_rep = round(R["batch"] * R["replay_frac"]) if pool else 0
    n_prac = round(R["batch"] * R["practice_frac"]) if R["practice"] else 0
    n_new = R["batch"] - n_rep - n_prac
    lens = [n for n in R["train_lens"] if n + (layer == "lub") <= MAX_TRAIN_WORDS]
    seen = {tuple(s) for s in drip} | {tuple(s) for l in world.data.values() for k in ("test", "long", "long89", "wake") for s in l.get(k, [])}

    rec = {"layer": layer, "replay_from": replay_layers, "replay_per_batch": n_rep,
           "practice_per_batch": n_prac, "new_per_batch": n_new}
    t0 = time.time()
    rec["surprise_loss"] = lab.mean_loss(model, world, layer, wake)
    rec["surprise_acc"] = lab.evaluate(model, world, layer, wake)["acc"]

    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=R["lr"], weight_decay=0.0)
    order, pos = [], 0
    wrong, practice_pool, checks_used = [], [], 0
    checks, best, since, prev_acc = [], -1.0, 0, None
    step, outcome, sleep_time = 0, None, None
    while outcome is None:
        items = []
        for _ in range(n_new):
            if wrong and rng.random() < R["focus_wrong"]:
                items.append((layer, rng.choice(wrong)))
                continue
            if pos >= len(order):
                order, pos = rng.sample(drip, len(drip)), 0
            items.append((layer, order[pos]))
            pos += 1
        items += [rng.choice(pool) for _ in range(n_rep)]
        if n_prac:
            src = practice_pool or [(layer, s) for s in drip]
            items += [rng.choice(src) for _ in range(n_prac)]
        model.train()
        ids, att, labels = lab.train_batch(world, items)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(input_ids=ids, attention_mask=att, labels=labels).loss
        loss.backward()
        opt.step()
        opt.zero_grad(set_to_none=True)
        step += 1
        if step % R["check_every"] == 0 and R.get("skip_early_checks") and step < R.get("min_steps", 0) - R["check_every"]:
            continue    # speed only: a check this early can neither wake the sleep nor count towards patience
        if step % R["check_every"] == 0:
            ev = lab.evaluate(model, world, layer, wake)
            checks.append({"step": step, "acc": ev["acc"], "loss": round(loss.item(), 4)})
            if R["focus_wrong"]:
                c = lab.evaluate(model, world, layer, drip, want_correct=True)["correct"]
                wrong = [s for s, g in zip(drip, c) if not g]
            if R["practice"]:
                probs = []
                while len(probs) < R["practice"]:
                    s = tuple(prng.choice(world.vocab) for _ in range(prng.choice(lens)))
                    if s not in seen:
                        seen.add(s)
                        probs.append(list(s))
                c = lab.evaluate(model, world, layer, probs, want_correct=True)["correct"]
                checks_used += len(probs)        # each one checked against the world (the script)
                practice_pool += [(layer, s) for s, g in zip(probs, c) if g]
            early = step < R.get("min_steps", 0)          # consolidation: no waking before min_steps
            if not early and ev["acc"] >= R["wake_acc"] and prev_acc is not None and prev_acc >= R["wake_acc"]:
                outcome, sleep_time = "resolved", step - R["check_every"]
                break
            prev_acc = ev["acc"]
            if ev["acc"] > best:
                best, since = ev["acc"], 0
            elif not early:
                since += 1
            if since >= R["patience_checks"] or step >= R["max_steps"]:
                outcome, sleep_time = "set_aside", step
    cost["world_checks"] += checks_used
    rec.update({
        "outcome": outcome, "sleep_steps": sleep_time, "steps_run": step,
        "best_wake_acc": max(c["acc"] for c in checks), "checks": checks,
        "world_checks": checks_used, "practice_kept": len(practice_pool),
        "seconds": round(time.time() - t0, 1),
    })
    rec["train_acc_at_wake"] = lab.evaluate(model, world, layer, drip)["acc"]
    log(f"  sleep {layer:5s} seed {seed}: {outcome} at {sleep_time} steps (best wake {rec['best_wake_acc']:.2f}, "
        f"train {rec['train_acc_at_wake']:.2f}, surprise loss {rec['surprise_loss']:.2f}, checks {checks_used}, {rec['seconds']} s)")
    return rec


def run_arm(lab, arm, seed, save_cb):
    R = lab.cfg
    layers = R["bricks_A"] if arm == "A" else ARMS[arm]
    world = FWorld(seed, R)
    model = lab.fresh_model(seed)
    cost = {"outside_examples": {l: len(world.data[l]["drip"]) for l in layers}, "world_checks": 0}
    run = {"arm": arm, "seed": seed, "layers": layers, "sleeps": [], "cost": cost}
    learned = []
    for layer in layers:
        if layer == "dovo" and learned:
            run["prereqs_before_dovo"] = {l: lab.evaluate(model, world, l, world.data[l]["test"])["acc"]
                                          for l in learned if "test" in world.data[l]}
        run["sleeps"].append(sleep(lab, model, world, layer, list(learned), seed, cost))
        learned.append(layer)
        save_cb(run)
    fin = {"dovo": {k: lab.evaluate(model, world, "dovo", world.data["dovo"][k], keep_preds=True)
                    for k in ("test", "long", "long89")}}
    if "mip" in layers:
        fin["mip"] = {k: lab.evaluate(model, world, "mip", world.data["mip"][k]) for k in ("test", "long")}
    run["final"] = fin
    d = fin["dovo"]
    log(f"  final {arm} seed {seed}: dovo {d['test']['acc']:.2f} / 6-7 {d['long']['acc']:.2f} / 8-9 {d['long89']['acc']:.2f}"
        + (f"; mip {fin['mip']['test']['acc']:.2f} / 6-7 {fin['mip']['long']['acc']:.2f}" if "mip" in fin else ""))
    save_cb(run)
    del model
    torch.cuda.empty_cache()
    return run


# ---------------------------------------------------------------- bookkeeping
def load(p, default):
    return json.loads(p.read_text()) if p.exists() else default


def save(p, obj):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1))
    tmp.replace(p)


def recipe(changes):
    R = dict(RECIPE_01)
    R.update({k: WORLD01[k] for k in ("batch", "lora_dropout", "target_modules")})
    R.update(changes)
    return R


def run_jobs(section, name, R, seeds, arms):
    res = load(RESULTS, {})
    sec = res.setdefault(section, {}).setdefault(name, {"recipe": R, "runs": {}})
    sec["recipe"] = R
    lab = Lab03(R)
    t0 = time.time()
    log(f"{section} {name}: seeds {seeds} arms {arms}")
    for seed in seeds:
        for arm in arms:
            key = f"{arm}-{seed}"
            if key in sec["runs"] and "final" in sec["runs"][key]:
                log(f"skip {key}")
                continue

            def cb(run, key=key):
                sec["runs"][key] = run
                save(RESULTS, res)
            log(f"arm {arm} seed {seed}")
            run_arm(lab, arm, seed, cb)
            log(f"elapsed {(time.time() - t0) / 60:.1f} min")
    sec["minutes"] = sec.get("minutes", 0) + round((time.time() - t0) / 60, 1)
    save(RESULTS, res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode")
    ap.add_argument("name", nargs="?")
    ap.add_argument("--seeds", default="10,11")
    ap.add_argument("--arms", default="A")
    ap.add_argument("--round", type=int, default=1)
    a = ap.parse_args()
    seeds = [int(x) for x in a.seeds.split(",")]
    arms = list(a.arms)

    if a.mode == "plots":
        import report
        report.make()
        return
    if a.mode == "confirm":
        cfg = json.loads(CONFIG.read_text())
        assert cfg.get("frozen"), "config.json must be frozen before confirmation"
        run_jobs("confirm", f"round{a.round}", recipe(cfg["recipe"]), CONFIRM_SEEDS[a.round], ["A", "B", "C"])
        return

    recs = load(RECIPES, {})
    R = recipe(recs[a.name]["changes"])
    if a.mode == "check":
        w = FWorld(10, R)
        for layer in R["bricks_A"] + ["kesh", "lub"]:
            for s in w.data[layer]["drip"]:
                p, c, _, _ = w.example(layer, s, training=True)
                guard(p + c)
            p, c, _, _ = w.example(layer, w.data[layer]["drip"][0], training=True)
            print(p + c)
        for k in ("test", "long", "long89"):
            s = w.data["dovo"][k][0]
            print(k, len(w.data["dovo"][k]), "|", w.example("dovo", s)[0].strip(), "->", w.example("dovo", s)[3])
        print("lens drip dovo:", sorted({len(s) for s in w.data["dovo"]["drip"]}))
        return
    assert not (set(seeds) - DEV_SEEDS), "exploring and ablation use development seeds 10-14 only"
    run_jobs("explore" if a.mode == "explore" else "ablate", a.name, R, seeds, arms)


if __name__ == "__main__":
    main()
