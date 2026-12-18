"""Sleep-time experiment (see BRIEF.md).

Usage:
  python run.py base            # base model, no adapter, on the final tests (seed 0 world)
  python run.py pilot [--vocab N --drip N --lens 3,4]   # pilot seed 999: zarn alone, dovo cold
  python run.py quick           # arm A + B, first seed (uses frozen config.json)
  python run.py full            # arm C + remaining seeds for all arms
  python run.py plots           # sleep_time.png, wake_curves.png, summary.md
"""
import os
os.environ.setdefault("USE_HUB_KERNELS", "0")  # hub kernels need triton, absent on Windows
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
import argparse
import json
import random
import sys
import time
from pathlib import Path

import torch

HERE = Path(__file__).parent
RESULTS = HERE / "results.json"
CONFIG = HERE / "config.json"

ALL_WORDS = ["red", "blue", "green", "gold", "pink", "grey", "black", "white",
             "purple", "orange", "brown", "silver", "yellow", "navy", "teal", "cream"]

DEFAULTS = {
    "model": "Qwen/Qwen3-0.6B",
    "vocab_size": 8,
    "train_lens": [3, 4],
    "long_lens": [5, 6],
    "n_drip": 64, "n_wake": 32, "n_test": 128, "n_long": 64,
    "lora_r": 16, "lora_alpha": 32, "lora_dropout": 0.0,
    "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    "lr": 2e-4, "batch": 8, "replay_frac": 0.25,
    "check_every": 20, "wake_acc": 0.9, "patience_checks": 15, "max_steps": 1500,
    "seeds": [0, 1, 2, 3, 4], "pilot_seed": 999,
}

ARMS = {"A": ["zarn", "mip", "dovo"], "B": ["dovo"], "C": ["kesh", "lub", "dovo"]}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- the invented world
def derangement(rng, words, avoid=None):
    while True:
        out = words[:]
        rng.shuffle(out)
        if all(o != w for o, w in zip(out, words)) and (
                avoid is None or all(o != avoid[w] for o, w in zip(out, words))):
            return dict(zip(words, out))


class World:
    def __init__(self, seed, cfg):
        self.seed = seed
        rng = random.Random(f"world-{seed}")
        self.vocab = ALL_WORDS[:cfg["vocab_size"]]
        self.Z = derangement(rng, self.vocab)
        self.K = derangement(rng, self.vocab, avoid=self.Z)  # kesh never agrees with zarn
        self.data = {}
        for layer in ["zarn", "mip", "dovo", "kesh", "lub"]:
            lrng = random.Random(f"data-{seed}-{layer}")
            used = set()

            def sample(n, lens):
                out = []
                while len(out) < n:
                    s = tuple(lrng.choice(self.vocab) for _ in range(lrng.choice(lens)))
                    if s not in used:
                        used.add(s)
                        out.append(list(s))
                return out
            self.data[layer] = {
                "drip": sample(cfg["n_drip"], cfg["train_lens"]),
                "wake": sample(cfg["n_wake"], cfg["train_lens"]),
                "test": sample(cfg["n_test"], cfg["train_lens"]),
                "long": sample(cfg["n_long"], cfg["long_lens"]),
            }

    def zarn(self, s): return [self.Z[w] for w in s]
    def mip(self, s): return self.zarn(s)[::-1]
    def dovo(self, s): m = self.mip(s); return m[1:] + m[:1]
    def kesh(self, s): return [self.K[w] for w in s]
    def lub(self, s): k = self.kesh(s); return k + k[:1]

    def example(self, layer, s):
        """Returns (prompt, completion lines, work line or None, answer line)."""
        j = " ".join
        if layer == "zarn":
            lines = [f"answer: {j(self.zarn(s))}"]
        elif layer == "mip":
            lines = [f"zarn: {j(self.zarn(s))}", f"answer: {j(self.mip(s))}"]
        elif layer == "dovo":
            lines = [f"mip: {j(self.mip(s))}", f"answer: {j(self.dovo(s))}"]
        elif layer == "kesh":
            lines = [f"answer: {j(self.kesh(s))}"]
        elif layer == "lub":
            lines = [f"kesh: {j(self.kesh(s))}", f"answer: {j(self.lub(s))}"]
        prompt = f"{layer}: {j(s)}\n"
        work = lines[0] if len(lines) == 2 else None
        return prompt, "\n".join(lines) + "\n", work, lines[-1]


# ---------------------------------------------------------------- model helpers
class Lab:
    def __init__(self, cfg):
        from transformers import AutoTokenizer
        self.cfg = cfg
        self.tok = AutoTokenizer.from_pretrained(cfg["model"])
        self.eot = self.tok.convert_tokens_to_ids("<|endoftext|>")
        self.dev = "cuda"

    def fresh_model(self, seed, adapter=True):
        from transformers import AutoModelForCausalLM
        from peft import LoraConfig, get_peft_model
        base = AutoModelForCausalLM.from_pretrained(self.cfg["model"], dtype=torch.float32).to(self.dev)
        base.generation_config.temperature = None
        base.generation_config.top_p = None
        base.generation_config.top_k = None
        if not adapter:
            base.eval()
            return base
        for p in base.parameters():
            p.requires_grad_(False)
        torch.manual_seed(seed)
        lc = LoraConfig(r=self.cfg["lora_r"], lora_alpha=self.cfg["lora_alpha"],
                        lora_dropout=self.cfg["lora_dropout"], target_modules=self.cfg["target_modules"],
                        task_type="CAUSAL_LM")
        return get_peft_model(base, lc)

    def enc(self, text):
        return self.tok(text, add_special_tokens=False).input_ids

    def train_batch(self, world, items):
        """items: list of (layer, seq). Right-padded, loss on completion + end token only."""
        rows = []
        for layer, s in items:
            p, c, _, _ = world.example(layer, s)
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
    def evaluate(self, model, world, layer, seqs, keep_preds=False):
        model.eval()
        ok = work_ok = 0
        preds = []
        for i in range(0, len(seqs), 64):
            chunk = seqs[i:i + 64]
            exs = [world.example(layer, s) for s in chunk]
            enc = [self.enc(e[0]) for e in exs]
            L = max(map(len, enc))
            ids = torch.full((len(enc), L), self.eot)
            att = torch.zeros((len(enc), L), dtype=torch.long)
            for j, x in enumerate(enc):  # left padding
                ids[j, L - len(x):] = torch.tensor(x)
                att[j, L - len(x):] = 1
            max_new = len(self.enc(exs[0][1])) + 12
            max_new = max(max_new, max(len(self.enc(e[1])) for e in exs) + 12)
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
                if e[2] is not None:
                    work_ok += bool(lines) and lines[0] == e[2]
                if keep_preds and len(preds) < 8:
                    preds.append({"prompt": e[0].strip(), "want": e[1].strip(), "got": text.strip()[:120]})
        r = {"acc": ok / len(seqs), "n": len(seqs)}
        if world.example(layer, seqs[0])[2] is not None:
            r["work_acc"] = work_ok / len(seqs)
        if keep_preds:
            r["examples"] = preds
        return r


# ---------------------------------------------------------------- one sleep
def sleep(lab, model, world, layer, replay_layers, seed):
    cfg = lab.cfg
    rng = random.Random(f"sleep-{seed}-{layer}-{'-'.join(replay_layers)}")
    drip = world.data[layer]["drip"]
    wake = world.data[layer]["wake"]
    pool = [(l, s) for l in replay_layers for s in world.data[l]["drip"]]
    n_rep = round(cfg["batch"] * cfg["replay_frac"]) if pool else 0
    n_new = cfg["batch"] - n_rep

    rec = {"layer": layer, "replay_from": replay_layers, "replay_per_batch": n_rep, "new_per_batch": n_new}
    t0 = time.time()
    rec["surprise_loss"] = lab.mean_loss(model, world, layer, wake)
    before = lab.evaluate(model, world, layer, wake)
    rec["surprise_acc"] = before["acc"]
    if "work_acc" in before:
        rec["surprise_work_acc"] = before["work_acc"]

    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=0.0)
    order, pos = [], 0
    checks, best, since, prev_acc = [], -1.0, 0, None
    step, outcome, sleep_time = 0, None, None
    while outcome is None:
        if pos + n_new > len(order):
            order = order[pos:] + rng.sample(drip, len(drip))
            pos = 0
        items = [(layer, s) for s in order[pos:pos + n_new]]
        pos += n_new
        items += [rng.choice(pool) for _ in range(n_rep)]
        model.train()
        ids, att, labels = lab.train_batch(world, items)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(input_ids=ids, attention_mask=att, labels=labels).loss
        loss.backward()
        opt.step()
        opt.zero_grad(set_to_none=True)
        step += 1
        if step % cfg["check_every"] == 0:
            ev = lab.evaluate(model, world, layer, wake)
            checks.append({"step": step, "acc": ev["acc"], "work_acc": ev.get("work_acc"), "loss": round(loss.item(), 4)})
            if ev["acc"] >= cfg["wake_acc"] and prev_acc is not None and prev_acc >= cfg["wake_acc"]:
                outcome, sleep_time = "resolved", step - cfg["check_every"]
                break
            prev_acc = ev["acc"]
            if ev["acc"] > best:
                best, since = ev["acc"], 0
            else:
                since += 1
            if since >= cfg["patience_checks"] or step >= cfg["max_steps"]:
                outcome, sleep_time = "set_aside", step
    rec.update({
        "outcome": outcome, "sleep_steps": sleep_time,
        "new_examples_seen": sleep_time * n_new, "steps_run": step,
        "best_wake_acc": max(c["acc"] for c in checks), "checks": checks,
        "seconds": round(time.time() - t0, 1),
    })
    tr = lab.evaluate(model, world, layer, drip)
    rec["train_acc_at_wake"] = tr["acc"]
    log(f"  sleep {layer:5s} seed {seed}: {outcome} at {sleep_time} steps "
        f"(best wake {rec['best_wake_acc']:.2f}, train {tr['acc']:.2f}, surprise loss {rec['surprise_loss']:.2f}, "
        f"{rec['seconds']} s)")
    return rec


def run_arm(lab, arm, seed, layers, save_cb):
    world = World(seed, lab.cfg)
    model = lab.fresh_model(seed)
    run = {"arm": arm, "seed": seed, "sleeps": []}
    learned = []
    for layer in layers:
        if layer == "dovo" and learned:
            run["prereqs_before_dovo"] = {l: lab.evaluate(model, world, l, world.data[l]["test"])["acc"] for l in learned}
            log(f"  prereqs before dovo: {run['prereqs_before_dovo']}")
        run["sleeps"].append(sleep(lab, model, world, layer, list(learned), seed))
        learned.append(layer)
        save_cb(run)
    fin = {}
    last = layers[-1]
    finals = layers if arm == "A" else [last]
    for l in finals:
        t = lab.evaluate(model, world, l, world.data[l]["test"], keep_preds=(l == last))
        lg = lab.evaluate(model, world, l, world.data[l]["long"], keep_preds=(l == last))
        fin[l] = {"test": t, "long": lg}
    run["final"] = fin
    log(f"  final {arm} seed {seed}: " + ", ".join(f"{l} {v['test']['acc']:.2f}/long {v['long']['acc']:.2f}" for l, v in fin.items()))
    save_cb(run)
    del model
    torch.cuda.empty_cache()
    return run


# ---------------------------------------------------------------- results file
def load_results():
    return json.loads(RESULTS.read_text()) if RESULTS.exists() else {}


def save_results(res):
    tmp = RESULTS.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1))
    tmp.replace(RESULTS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode")
    ap.add_argument("--vocab", type=int)
    ap.add_argument("--drip", type=int)
    ap.add_argument("--lens")
    ap.add_argument("--long")
    ap.add_argument("--only", help="pilot: zarn or dovo")
    a = ap.parse_args()

    if a.mode == "plots":
        import report
        report.make()
        return

    if a.mode in ("base", "pilot"):
        cfg = dict(DEFAULTS)
        if CONFIG.exists() and a.mode == "base":
            cfg.update(json.loads(CONFIG.read_text()))
        if a.vocab: cfg["vocab_size"] = a.vocab
        if a.drip: cfg["n_drip"] = a.drip
        if a.lens: cfg["train_lens"] = [int(x) for x in a.lens.split(",")]
        if a.long: cfg["long_lens"] = [int(x) for x in a.long.split(",")]
    else:
        cfg = json.loads(CONFIG.read_text())
    lab = Lab(cfg)
    res = load_results()
    f, t = torch.cuda.mem_get_info()
    log(f"GPU {torch.cuda.get_device_name(0)}, free VRAM {f / 1e9:.1f} of {t / 1e9:.1f} GB; mode {a.mode}")

    if a.mode == "base":
        world = World(cfg["seeds"][0], cfg)
        model = lab.fresh_model(0, adapter=False)
        out = {}
        for l in ["zarn", "mip", "dovo"]:
            out[l] = {"test": lab.evaluate(model, world, l, world.data[l]["test"], keep_preds=True),
                      "long": lab.evaluate(model, world, l, world.data[l]["long"])}
            log(f"  base {l}: test {out[l]['test']['acc']:.3f}, long {out[l]['long']['acc']:.3f}")
        res["base_eval"] = {"seed": cfg["seeds"][0], "vocab_size": cfg["vocab_size"], **out}
        save_results(res)
        return

    if a.mode == "pilot":
        seed = cfg["pilot_seed"]
        tag = f"v{cfg['vocab_size']}-d{cfg['n_drip']}-l{''.join(map(str, cfg['train_lens']))}"
        res.setdefault("pilot", [])
        for layer in ([a.only] if a.only else ["zarn", "dovo"]):
            world = World(seed, cfg)
            model = lab.fresh_model(seed)
            rec = sleep(lab, model, world, layer, [], seed)
            rec.update({"setting": tag})
            res["pilot"].append(rec)
            save_results(res)
            del model
            torch.cuda.empty_cache()
        return

    jobs = []
    if a.mode == "quick":
        jobs = [("A", cfg["seeds"][0]), ("B", cfg["seeds"][0])]
    elif a.mode == "full":
        jobs = [("C", cfg["seeds"][0])] + [(arm, s) for s in cfg["seeds"][1:] for arm in "ABC"]
    res.setdefault("runs", {})
    t0 = time.time()
    for arm, seed in jobs:
        key = f"{arm}-{seed}"
        if key in res["runs"] and "final" in res["runs"][key]:
            log(f"skip {key} (done)")
            continue
        log(f"arm {arm} seed {seed}")

        def cb(run, key=key):
            res["runs"][key] = run
            save_results(res)
        run_arm(lab, arm, seed, ARMS[arm], cb)
        log(f"elapsed {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
