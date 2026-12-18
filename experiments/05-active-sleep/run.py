"""Experiment 05: active sleep (see BRIEF.md).

Experiment 01's world, format and recipe (sleeplib.py is an unchanged copy of
01's run.py; world01.json an unchanged copy of 01's frozen config.json).
Each seed: learn zarn, then mip, exactly as 01's arm A. Then every arm starts
from that adapter and learns dovo for exactly 600 steps in 4 rounds of 150.

  P   passive: drip + replay only
  D   dreaming: 16 random candidates a round, its own answers, unchecked
  R   checked at random: 16 random candidates a round, corrected by the world
  S   checked by choice: the 16 of 256 it is least sure of, corrected
  R64, S64   the second budget: 64 checks a round (256 in all)

Usage:
  python run.py pilot                       # seed 59, every arm: plumbing and timing
  python run.py main [--seeds 50,51] [--arms P,D,R,S]
  python run.py plots                       # by_arm.png, choices.png, summary.md
"""
import os
os.environ.setdefault("USE_HUB_KERNELS", "0")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
import argparse
import json
import random
import time
from pathlib import Path

import torch

import sleeplib as S

HERE = Path(__file__).parent
RESULTS = HERE / "results.json"
CONFIG = HERE / "config.json"
WORLD01 = json.loads((HERE / "world01.json").read_text())

DEFAULTS = {
    "steps_per_round": 150, "rounds": 4,
    "n_candidates": 256, "cand_lens": [2, 3, 4, 5],
    "checks_per_round": 16, "checks_per_round_big": 64,
    "practice_frac": 0.5,          # D/R/S: half of each batch from the practice pool
    "n_short": 64, "short_lens": [2, 3],
    "seeds": [50, 51, 52, 53, 54], "pilot_seed": 59,
    "arms": ["P", "D", "R", "S"], "arms_big": ["R64", "S64"],
    "max_train_words": 5,          # no line of 6+ colour words in anything trained on
}
log = S.log


def cfg_load():
    c = dict(DEFAULTS)
    if CONFIG.exists():
        c.update(json.loads(CONFIG.read_text()).get("settings", {}))
    return c


# ---------------------------------------------------------------- world and tests
class World05(S.World):
    def __init__(self, seed, cfg):
        super().__init__(seed, WORLD01)
        d = self.data["dovo"]
        # 2-3 words: new test, fixed here before any result
        rng = random.Random(f"data-{seed}-dovo-23")
        used, short = set(), []
        while len(short) < cfg["n_short"]:
            s = tuple(rng.choice(self.vocab) for _ in range(rng.choice(cfg["short_lens"])))
            if s not in used:
                used.add(s)
                short.append(list(s))
        d["short"] = short
        # 8-9 words: experiment 03's recipe for this set
        rng = random.Random(f"data-{seed}-dovo-89")
        used, l89 = {tuple(s) for s in d["long"]}, []
        while len(l89) < WORLD01["n_long"]:
            s = tuple(rng.choice(self.vocab) for _ in range(rng.choice([8, 9])))
            if s not in used:
                used.add(s)
                l89.append(list(s))
        d["long89"] = l89
        self.tests = {tuple(s) for l in self.data for k in ("test", "long", "short", "long89")
                      for s in self.data[l].get(k, [])}

    def candidates(self, rnd, cfg):
        """256 fresh 2-5-word inputs for round rnd, none in any test set (same for every arm)."""
        rng = random.Random(f"cand-{self.seed}-{rnd}")
        out, used = [], set()
        while len(out) < cfg["n_candidates"]:
            s = tuple(rng.choice(self.vocab) for _ in range(rng.choice(cfg["cand_lens"])))
            if s not in used and s not in self.tests:
                used.add(s)
                out.append(list(s))
        return out


TESTS = [("short", "2-3 words"), ("test", "4-5 words"), ("long", "6-7 words"), ("long89", "8-9 words")]


def guard(text, cfg):
    for ln in text.split("\n"):
        if sum(t in S.ALL_WORDS for t in ln.split()) > cfg["max_train_words"]:
            return False
    return True


# ---------------------------------------------------------------- model helpers
class Lab05(S.Lab):
    def batch_rows(self, rows):
        """rows: (prompt text, completion text). Loss on completion + end token."""
        enc = []
        for p, c in rows:
            pi, ci = self.enc(p), self.enc(c) + [self.eot]
            enc.append((pi + ci, [-100] * len(pi) + ci))
        L = max(len(r[0]) for r in enc)
        ids = torch.full((len(enc), L), self.eot)
        lab = torch.full((len(enc), L), -100)
        att = torch.zeros((len(enc), L), dtype=torch.long)
        for i, (x, y) in enumerate(enc):
            ids[i, :len(x)] = torch.tensor(x)
            lab[i, :len(y)] = torch.tensor(y)
            att[i, :len(x)] = 1
        return ids.to(self.dev), att.to(self.dev), lab.to(self.dev)

    @torch.no_grad()
    def answer(self, model, world, seqs):
        """Greedy dovo answers: list of dicts with the text, its tokens, and right/wrong."""
        model.eval()
        out = []
        for i in range(0, len(seqs), 64):
            chunk = seqs[i:i + 64]
            exs = [world.example("dovo", s) for s in chunk]
            enc = [self.enc(e[0]) for e in exs]
            L = max(map(len, enc))
            ids = torch.full((len(enc), L), self.eot)
            att = torch.zeros((len(enc), L), dtype=torch.long)
            for j, x in enumerate(enc):
                ids[j, L - len(x):] = torch.tensor(x)
                att[j, L - len(x):] = 1
            max_new = max(len(self.enc(e[1])) for e in exs) + 12
            with torch.autocast("cuda", dtype=torch.bfloat16):
                gen = model.generate(input_ids=ids.to(self.dev), attention_mask=att.to(self.dev),
                                     max_new_tokens=max_new, do_sample=False,
                                     eos_token_id=self.eot, pad_token_id=self.eot)
            for j, e in enumerate(exs):
                toks = gen[j, L:].tolist()
                if self.eot in toks:
                    toks = toks[:toks.index(self.eot) + 1]
                text = self.tok.decode(toks, skip_special_tokens=True)
                lines = [ln.strip() for ln in text.split("\n")]
                ans = next((ln for ln in lines if ln.startswith("answer:")), None)
                out.append({"seq": chunk[j], "prompt": e[0], "tokens": toks, "text": text,
                            "answer_ok": ans == e[3], "work_ok": bool(lines) and lines[0] == e[2]})
        return out

    @torch.no_grad()
    def confidence(self, model, items):
        """Mean log-probability per token of the model's own greedy output (end token included)."""
        model.eval()
        for i in range(0, len(items), 16):
            chunk = items[i:i + 16]
            rows = [(self.enc(it["prompt"]), it["tokens"] or [self.eot]) for it in chunk]
            L = max(len(p) + len(g) for p, g in rows)
            ids = torch.full((len(rows), L), self.eot)
            lab = torch.full((len(rows), L), -100)
            att = torch.zeros((len(rows), L), dtype=torch.long)
            for j, (p, g) in enumerate(rows):
                ids[j, :len(p) + len(g)] = torch.tensor(p + g)
                lab[j, len(p):len(p) + len(g)] = torch.tensor(g)
                att[j, :len(p) + len(g)] = 1
            ids, lab, att = ids.to(self.dev), lab.to(self.dev), att.to(self.dev)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits = model(input_ids=ids, attention_mask=att).logits
            lp = -torch.nn.functional.cross_entropy(
                logits[:, :-1].float().transpose(1, 2), lab[:, 1:], ignore_index=-100, reduction="none")
            mask = (lab[:, 1:] != -100).float()
            mean = (lp * mask).sum(1) / mask.sum(1)
            for it, m in zip(chunk, mean.tolist()):
                it["conf"] = m


def own_completion(text):
    """The model's own output as a training completion: up to and including its answer line."""
    lines = text.split("\n")
    for k, ln in enumerate(lines):
        if ln.strip().startswith("answer:"):
            lines = lines[:k + 1]
            break
    return "\n".join(ln.strip() for ln in lines).strip() + "\n"


# ---------------------------------------------------------------- one arm
def evaluate_all(lab, model, world):
    out = {}
    for key, _ in TESTS:
        r = lab.evaluate(model, world, "dovo", world.data["dovo"][key])
        out[key] = {"acc": r["acc"], "work_acc": r.get("work_acc")}
    return out


def run_arm(lab, model, world, saved, arm, seed, cfg):
    with torch.no_grad():
        for n, p in model.named_parameters():
            if p.requires_grad:
                p.copy_(saved[n])
    rng = random.Random(f"arm05-{seed}-{arm}")
    kind = arm[0]
    checks = cfg["checks_per_round_big"] if arm.endswith("64") else cfg["checks_per_round"]
    drip = world.data["dovo"]["drip"]
    replay = [("zarn", s) for s in world.data["zarn"]["drip"]] + [("mip", s) for s in world.data["mip"]["drip"]]
    B = WORLD01["batch"]
    n_prac = 0 if kind == "P" else round(B * cfg["practice_frac"])
    n_rep = round((B - n_prac) * WORLD01["replay_frac"])
    n_new = B - n_prac - n_rep
    pool = []                       # (prompt, completion)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=WORLD01["lr"], weight_decay=0.0)
    order, pos, t0, step = [], 0, time.time(), 0
    run = {"arm": arm, "seed": seed, "batch": {"drip": n_new, "replay": n_rep, "practice": n_prac},
           "checks_per_round": checks if kind in "RS" else 0, "rounds": []}
    for rnd in range(cfg["rounds"]):
        rec = {"round": rnd + 1}
        if kind in "DRS":
            cands = world.candidates(rnd, cfg)
            if kind == "S":
                items = lab.answer(model, world, cands)
                lab.confidence(model, items)
                ranked = sorted(range(len(items)), key=lambda k: (items[k]["conf"], k))
                pick = set(ranked[:checks])
                chosen = [items[k] for k in sorted(pick)]
                rest = [items[k] for k in range(len(items)) if k not in pick]
                rec["chosen_lens"] = [len(it["seq"]) for it in chosen]
                rec["chosen_wrong"] = sum(not it["answer_ok"] for it in chosen) / len(chosen)
                rec["others_wrong"] = sum(not it["answer_ok"] for it in rest) / max(1, len(rest))
                rec["chosen_work_wrong"] = sum(not it["work_ok"] for it in chosen) / len(chosen)
                rec["others_work_wrong"] = sum(not it["work_ok"] for it in rest) / max(1, len(rest))
                rec["all_wrong_by_len"] = {n: [sum(not it["answer_ok"] for it in items if len(it["seq"]) == n),
                                              sum(len(it["seq"]) == n for it in items)] for n in cfg["cand_lens"]}
                rec["conf_chosen_max"] = max(it["conf"] for it in chosen)
                rec["examples"] = [{"in": " ".join(it["seq"]), "got": it["text"].strip()[:80],
                                    "ok": it["answer_ok"], "conf": round(it["conf"], 3)} for it in chosen[:4]]
            else:   # D and R: the same 16 (or 64) at random, per seed and round
                prng = random.Random(f"pick-{seed}-{rnd}-{checks}")
                chosen = [cands[k] for k in sorted(prng.sample(range(len(cands)), checks))]
                if kind == "D":
                    chosen = lab.answer(model, world, chosen)
                rec["chosen_lens"] = [len(it["seq"] if kind == "D" else it) for it in chosen]
            added = refused = 0
            for it in chosen:
                if kind == "D":
                    prompt, comp = it["prompt"], own_completion(it["text"])
                else:
                    s = it["seq"] if kind == "S" else it
                    prompt, comp, _, _ = world.example("dovo", s)
                if not guard(prompt + comp, cfg):
                    refused += 1
                    continue
                pool.append((prompt, comp))
                added += 1
            rec["added"], rec["refused_by_guard"], rec["pool_size"] = added, refused, len(pool)
            if kind == "D":
                rec["own_wrong"] = sum(not it["answer_ok"] for it in chosen) / len(chosen)
                rec["own_work_wrong"] = sum(not it["work_ok"] for it in chosen) / len(chosen)
                rec["examples"] = [{"in": " ".join(it["seq"]), "got": it["text"].strip()[:80],
                                    "ok": it["answer_ok"]} for it in chosen[:4]]
        losses = []
        for _ in range(cfg["steps_per_round"]):
            if pos + n_new > len(order):
                order = order[pos:] + rng.sample(drip, len(drip))
                pos = 0
            rows = [world.example("dovo", s)[:2] for s in order[pos:pos + n_new]]
            pos += n_new
            rows += [world.example(l, s)[:2] for l, s in (rng.choice(replay) for _ in range(n_rep))]
            rows += [rng.choice(pool) for _ in range(n_prac)]
            model.train()
            ids, att, labels = lab.batch_rows(rows)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = model(input_ids=ids, attention_mask=att, labels=labels).loss
            loss.backward()
            opt.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            losses.append(loss.item())
        rec["steps"] = step
        rec["loss"] = round(sum(losses[-20:]) / 20, 4)
        rec["eval"] = evaluate_all(lab, model, world)
        run["rounds"].append(rec)
        e = rec["eval"]
        extra = ""
        if kind == "S":
            extra = f" | chose lens {sorted(rec['chosen_lens'])}, wrong {rec['chosen_wrong']:.2f} vs others {rec['others_wrong']:.2f}"
        if kind == "D":
            extra = f" | own answers wrong {rec['own_wrong']:.2f}"
        log(f"  {arm:3s} seed {seed} round {rnd + 1}: " + ", ".join(f"{k} {e[k]['acc']:.2f}" for k, _ in TESTS) + extra)
    run["prereqs_final"] = {l: lab.evaluate(model, world, l, world.data[l]["test"])["acc"] for l in ("zarn", "mip")}
    run["final"] = run["rounds"][-1]["eval"]
    run["seconds"] = round(time.time() - t0, 1)
    log(f"  {arm:3s} seed {seed} done in {run['seconds']} s; zarn {run['prereqs_final']['zarn']:.2f}, mip {run['prereqs_final']['mip']:.2f}")
    return run


def run_seed(lab, seed, arms, cfg, res, section):
    sec = res.setdefault(section, {})
    todo = [a for a in arms if f"{a}-{seed}" not in sec.get("runs", {})]
    if not todo:
        log(f"skip seed {seed} (done)")
        return
    world = World05(seed, cfg)
    model = lab.fresh_model(seed)
    t0 = time.time()
    pre = []
    for layer, rep in (("zarn", []), ("mip", ["zarn"])):     # exactly 01's arm A
        pre.append(S.sleep(lab, model, world, layer, rep, seed))
    pre_eval = {l: lab.evaluate(model, world, l, world.data[l]["test"])["acc"] for l in ("zarn", "mip")}
    start = evaluate_all(lab, model, world)
    sec.setdefault("prereq", {})[str(seed)] = {"sleeps": pre, "acc": pre_eval, "dovo_before": start,
                                                "seconds": round(time.time() - t0, 1)}
    before = ", ".join("%s %.2f" % (k, start[k]["acc"]) for k, _ in TESTS)
    log(f"seed {seed}: prerequisites {pre_eval}; dovo before {before}")
    saved = {n: p.detach().clone() for n, p in model.named_parameters() if p.requires_grad}
    for arm in todo:
        sec.setdefault("runs", {})[f"{arm}-{seed}"] = run_arm(lab, model, world, saved, arm, seed, cfg)
        save(res)
    del model
    torch.cuda.empty_cache()


def load():
    return json.loads(RESULTS.read_text()) if RESULTS.exists() else {}


def save(res):
    tmp = RESULTS.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1))
    tmp.replace(RESULTS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["pilot", "main", "plots"])
    ap.add_argument("--seeds")
    ap.add_argument("--arms")
    a = ap.parse_args()
    if a.mode == "plots":
        import report
        report.make()
        return
    cfg = cfg_load()
    lab = Lab05(WORLD01)
    res = load()
    f, t = torch.cuda.mem_get_info()
    log(f"GPU {torch.cuda.get_device_name(0)}, free VRAM {f / 1e9:.1f} of {t / 1e9:.1f} GB; mode {a.mode}")
    if a.mode == "pilot":
        arms = a.arms.split(",") if a.arms else cfg["arms"] + cfg["arms_big"]
        run_seed(lab, cfg["pilot_seed"], arms, cfg, res, "pilot")
    else:
        assert CONFIG.exists(), "freeze config.json after the pilot first"
        seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else cfg["seeds"]
        arms = a.arms.split(",") if a.arms else cfg["arms"] + cfg["arms_big"]
        t0 = time.time()
        for seed in seeds:
            run_seed(lab, seed, arms, cfg, res, "main")
            save(res)
            log(f"elapsed {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
