"""Experiment 04: do bricks pay back when they are reused? (see BRIEF.md)

Experiment 01's world and format (sleeplib.py = 01's run.py unchanged, world01.json = 01's
frozen config). Skills = one brick (zarn or mip) + one final step, shown with the brick's
result as the working line. A skill's cost = the smallest drip (8, 16, 32, 64, 128) after
which one sleep leaves >= 80% on 128 fresh sequences. Every try starts from the state the
model was in before it met that skill; only the successful try (or the 128 try) is kept.

  A  bricks first: zarn, mip (64 each, 01's recipe), then the skills in order, 25% replay
  B  cold: each skill alone on a fresh adapter
  C  no bricks taught: the skills in order with replay, zarn and mip never taught

Usage (each arm can run as its own process, in parallel):
  python run.py pilot --arm A|B|C              # seed 49
  python run.py run --arm A --seeds 40,41,42
  python run.py plots                           # cost_by_position.png, cumulative.png, summary.md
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
RUNS = HERE / "runs"            # one results file per arm and seed (merged by report.py)
STATE = HERE / "state"          # adapter checkpoints for resuming (gitignored, never published)
CONFIG = HERE / "config.json"
WORLD01 = json.loads((HERE / "world01.json").read_text())

# final steps on a list m of words
FINALS = {
    "first_to_end":   lambda m: m[1:] + m[:1],
    "last_to_front":  lambda m: m[-1:] + m[:-1],
    "swap_first_two": lambda m: [m[1], m[0]] + m[2:],
    "swap_last_two":  lambda m: m[:-2] + [m[-1], m[-2]],
    "swap_ends":      lambda m: [m[-1]] + m[1:-1] + [m[0]],
    "repeat_first":   lambda m: m + m[:1],
    # the four extra final steps (used only if the time estimate allows 20 skills)
    "repeat_last":    lambda m: m[-1:] + m,
    "drop_first":     lambda m: m[1:],
    "drop_last":      lambda m: m[:-1],
    "first_two_to_end": lambda m: m[2:] + m[:2],
}
NAMES = {   # invented names; ("mip", "first_to_end") is 01's dovo
    ("zarn", "first_to_end"): "pelk",   ("mip", "first_to_end"): "dovo",
    ("zarn", "last_to_front"): "vimo",  ("mip", "last_to_front"): "sefin",
    ("zarn", "swap_first_two"): "tursa", ("mip", "swap_first_two"): "kluma",
    ("zarn", "swap_last_two"): "gonif", ("mip", "swap_last_two"): "rufen",
    ("zarn", "swap_ends"): "hask",      ("mip", "swap_ends"): "jopa",
    ("zarn", "repeat_first"): "brelo",  ("mip", "repeat_first"): "nidel",
    ("zarn", "repeat_last"): "torb",    ("mip", "repeat_last"): "lirna",
    ("zarn", "drop_first"): "wesk",     ("mip", "drop_first"): "osper",
    ("zarn", "drop_last"): "yalt",      ("mip", "drop_last"): "pobu",
    ("zarn", "first_two_to_end"): "cumbo", ("mip", "first_two_to_end"): "ximet",
}
TAKEN = {"zarn", "mip", "kesh", "lub", "answer"} | set(S.ALL_WORDS)
assert len(set(NAMES.values())) == len(NAMES)
assert not (set(NAMES.values()) - {"dovo"}) & TAKEN

DEFAULTS = {
    "finals": ["first_to_end", "last_to_front", "swap_first_two", "swap_last_two", "swap_ends", "repeat_first"],
    "sizes": [8, 16, 32, 64, 128],
    "success_acc": 0.8, "n_fresh": 128,
    "min_steps": 300, "max_steps": 1500,           # check_every 20, wake 0.9 twice, patience 15: 01's
    "skip_early_checks": True,                     # speed only: checks before min_steps can't end a sleep
    "brick_drip": 64,
    "seeds": [40, 41, 42], "pilot_seed": 49,
    "arm_b_seeds": [40, 41, 42],
    "max_train_words": 5,                          # no line of 6+ colour words in anything trained on
}
log = S.log


def cfg_load():
    c = dict(DEFAULTS)
    if CONFIG.exists():
        c.update(json.loads(CONFIG.read_text()).get("settings", {}))
    return c


# ---------------------------------------------------------------- the world
class World04(S.World):
    """01's world (same mapping and zarn/mip data), plus the skill family."""

    def __init__(self, seed, cfg):
        super().__init__(seed, WORLD01)
        self.skills = {}
        for final in cfg["finals"]:
            for brick in ("zarn", "mip"):
                self.skills[NAMES[(brick, final)]] = (brick, final)
        order_rng = random.Random(f"order04-{seed}")
        self.order = sorted(self.skills)
        order_rng.shuffle(self.order)
        for name, (brick, final) in self.skills.items():
            grows = len(FINALS[final](["a", "b", "c"])) > 3
            lens = [n for n in WORLD01["train_lens"] if n + grows <= cfg["max_train_words"]]
            rng = random.Random(f"data04-{seed}-{name}")
            used = set()

            def sample(n):
                out = []
                while len(out) < n:
                    s = tuple(rng.choice(self.vocab) for _ in range(rng.choice(lens)))
                    if s not in used:
                        used.add(s)
                        out.append(list(s))
                return out
            self.data[name] = {"drip_all": sample(max(cfg["sizes"])), "wake": sample(WORLD01["n_wake"]),
                               "test": sample(cfg["n_fresh"]), "lens": lens}
        self.data["zarn"]["drip_all"] = self.data["zarn"]["drip"]
        self.data["mip"]["drip_all"] = self.data["mip"]["drip"]

    def example(self, layer, s):
        if layer not in getattr(self, "skills", {}):
            return super().example(layer, s)
        brick, final = self.skills[layer]
        j = " ".join
        mid = self.zarn(s) if brick == "zarn" else self.mip(s)
        lines = [f"{brick}: {j(mid)}", f"answer: {j(FINALS[final](mid))}"]
        return f"{layer}: {j(s)}\n", "\n".join(lines) + "\n", lines[0], lines[-1]


def guard(text, cfg):
    for ln in text.split("\n"):
        n = sum(t in S.ALL_WORDS for t in ln.split())
        assert n <= cfg["max_train_words"], f"training text has {n} colour words in one line: {ln!r}"


class Lab04(S.Lab):
    def __init__(self, cfg04):
        super().__init__(WORLD01)
        self.c4 = cfg04

    def train_batch(self, world, items):
        for layer, s in items:
            p, c, _, _ = world.example(layer, s)
            guard(p + c, self.c4)
        return super().train_batch(world, items)


# ---------------------------------------------------------------- one sleep (01's recipe + minimum steps)
def sleep(lab, model, world, layer, drip, replay, seed, tag):
    R, C = WORLD01, lab.c4
    rng = random.Random(f"sleep04-{seed}-{tag}-{layer}-{len(drip)}")
    wake = world.data[layer]["wake"]
    n_rep = round(R["batch"] * R["replay_frac"]) if replay else 0
    n_new = R["batch"] - n_rep
    min_steps = C["min_steps"] if layer in world.skills else 0     # the bricks: exactly 01's recipe
    max_steps = C["max_steps"] if layer in world.skills else R["max_steps"]
    rec = {"layer": layer, "drip": len(drip), "replay_pool": len(replay), "replay_per_batch": n_rep}
    t0 = time.time()
    sur = lab.evaluate(model, world, layer, wake)
    rec["surprise_acc"], rec["surprise_work_acc"] = sur["acc"], sur.get("work_acc")
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=R["lr"], weight_decay=0.0)
    order, pos = [], 0
    checks, best, since, prev_acc = [], -1.0, 0, None
    step, outcome, sleep_time = 0, None, None
    while outcome is None:
        if pos + n_new > len(order):
            order = order[pos:] + rng.sample(drip, len(drip))
            pos = 0
        items = [(layer, s) for s in order[pos:pos + n_new]]
        pos += n_new
        items += [rng.choice(replay) for _ in range(n_rep)]
        model.train()
        ids, att, labels = lab.train_batch(world, items)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(input_ids=ids, attention_mask=att, labels=labels).loss
        loss.backward()
        opt.step()
        opt.zero_grad(set_to_none=True)
        step += 1
        if step % R["check_every"]:
            continue
        if C["skip_early_checks"] and step < min_steps - R["check_every"]:
            continue
        ev = lab.evaluate(model, world, layer, wake)
        checks.append({"step": step, "acc": ev["acc"], "loss": round(loss.item(), 4)})
        early = step < min_steps
        if not early and ev["acc"] >= R["wake_acc"] and prev_acc is not None and prev_acc >= R["wake_acc"]:
            outcome, sleep_time = "resolved", step - R["check_every"]
            break
        prev_acc = ev["acc"]
        if ev["acc"] > best:
            best, since = ev["acc"], 0
        elif not early:
            since += 1
        if since >= R["patience_checks"] or step >= max_steps:
            outcome, sleep_time = "set_aside", step
    rec.update({"outcome": outcome, "sleep_steps": sleep_time, "steps_run": step,
                "best_wake_acc": max(c["acc"] for c in checks), "checks": checks})
    rec["train_acc"] = lab.evaluate(model, world, layer, drip)["acc"]
    fr = lab.evaluate(model, world, layer, world.data[layer]["test"])
    rec["fresh_acc"], rec["fresh_work_acc"] = fr["acc"], fr.get("work_acc")
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def snapshot(model):
    return {n: p.detach().clone() for n, p in model.named_parameters() if p.requires_grad}


def restore(model, snap):
    with torch.no_grad():
        for n, p in model.named_parameters():
            if p.requires_grad:
                p.copy_(snap[n])


def learn_skill(lab, model, world, name, replay, seed, tag):
    """Tries drip sizes in order from the same saved state; keeps the first success (or the last try)."""
    C = lab.c4
    start = snapshot(model)
    tries, kept = [], None
    for k, n in enumerate(C["sizes"]):
        if k:
            restore(model, start)
        drip = world.data[name]["drip_all"][:n]
        rec = sleep(lab, model, world, name, drip, replay, seed, tag)
        rec["success"] = rec["fresh_acc"] >= C["success_acc"]
        tries.append(rec)
        log(f"    {tag} seed {seed} {name:5s} drip {n:3d}: {rec['outcome']} at {rec['sleep_steps']} "
            f"(fresh {rec['fresh_acc']:.2f}, work {rec['fresh_work_acc']:.2f}, train {rec['train_acc']:.2f}, "
            f"surprise {rec['surprise_acc']:.2f}/{rec['surprise_work_acc']:.2f}, {rec['seconds']} s)")
        if rec["success"]:
            kept = n
            break
    last = tries[-1]
    return {"skill": name, "brick": world.skills[name][0], "final": world.skills[name][1],
            "cost": kept, "cost_text": str(kept) if kept else f"more than {C['sizes'][-1]}",
            "carried": last["drip"], "tries": tries,
            "fresh_acc": last["fresh_acc"], "fresh_work_acc": last["fresh_work_acc"],
            "surprise_acc": tries[0]["surprise_acc"], "surprise_work_acc": tries[0]["surprise_work_acc"]}


# ---------------------------------------------------------------- an arm on one seed
def out_path(section, arm, seed):
    return RUNS / f"{section}-{arm}-{seed}.json"


def save(path, obj):
    path.parent.mkdir(exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1))
    tmp.replace(path)


def evaluate_kept(lab, model, world, names):
    out = {}
    for l in names:
        r = lab.evaluate(model, world, l, world.data[l]["test"])
        out[l] = {"acc": r["acc"], "work_acc": r.get("work_acc")}
    return out


def run_arm(lab, arm, seed, section, limit=None):
    C = lab.c4
    path = out_path(section, arm, seed)
    run = json.loads(path.read_text()) if path.exists() else {"arm": arm, "seed": seed, "skills": [], "bricks": []}
    if run.get("done"):
        log(f"skip {arm} seed {seed} (done)")
        return run
    world = World04(seed, C)
    order = world.order[:limit] if limit else world.order
    run["order"] = order
    t0 = time.time()
    if arm == "B":
        done = {r["skill"] for r in run["skills"]}
        for name in order:
            if name in done:
                continue
            model = lab.fresh_model(seed)
            r = learn_skill(lab, model, world, name, [], seed, arm)
            r["position"] = order.index(name) + 1
            run["skills"].append(r)
            save(path, run)
            log(f"  B seed {seed} {name}: cost {r['cost_text']}")
            del model
            torch.cuda.empty_cache()
    else:
        model = lab.fresh_model(seed)
        ck = STATE / f"{section}-{arm}-{seed}.pt"
        learned = []
        if ck.exists() and run["skills"] or (ck.exists() and run["bricks"]):
            restore(model, torch.load(ck))
            learned = (["zarn", "mip"] if arm == "A" else []) + [r["skill"] for r in run["skills"]]
            log(f"  resumed {arm} seed {seed} after {len(learned)} lessons")
        if arm == "A" and not run["bricks"]:
            for layer in ("zarn", "mip"):
                drip = world.data[layer]["drip"][:C["brick_drip"]]
                replay = [(l, s) for l in learned for s in world.data[l]["drip"]]
                rec = sleep(lab, model, world, layer, drip, replay, seed, arm)
                run["bricks"].append(rec)
                learned.append(layer)
                log(f"  A seed {seed} brick {layer}: {rec['outcome']} at {rec['sleep_steps']}, fresh {rec['fresh_acc']:.2f}")
            STATE.mkdir(exist_ok=True)
            torch.save(snapshot(model), ck)
            save(path, run)
        kept_drips = {r["skill"]: r["carried"] for r in run["skills"]}
        for name in order:
            if name in kept_drips:
                continue
            replay = []
            for l in learned:
                n = C["brick_drip"] if l in ("zarn", "mip") else kept_drips[l]
                replay += [(l, s) for s in world.data[l]["drip_all"][:n]]
            r = learn_skill(lab, model, world, name, replay, seed, arm)
            r["position"] = order.index(name) + 1
            # in arm C: can the model already do the bricks as tasks of their own? (never taught)
            if arm == "C":
                r["bricks_now"] = evaluate_kept(lab, model, world, ["zarn", "mip"])
            run["skills"].append(r)
            learned.append(name)
            kept_drips[name] = r["carried"]
            STATE.mkdir(exist_ok=True)
            torch.save(snapshot(model), ck)
            save(path, run)
            log(f"  {arm} seed {seed} #{r['position']} {name}: cost {r['cost_text']}")
        run["kept_at_end"] = evaluate_kept(lab, model, world, ["zarn", "mip"] + [r["skill"] for r in run["skills"]])
        del model
        torch.cuda.empty_cache()
    run["done"] = True
    run["seconds_this_session"] = round(time.time() - t0, 1)
    save(path, run)
    log(f"{arm} seed {seed} finished in {(time.time() - t0) / 60:.1f} min")
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["pilot", "run", "plots"])
    ap.add_argument("--arm")
    ap.add_argument("--seeds")
    ap.add_argument("--limit", type=int, help="pilot: number of skills")
    a = ap.parse_args()
    if a.mode == "plots":
        import report
        report.make()
        return
    frac = os.environ.get("MEMFRAC")
    if frac:
        torch.cuda.set_per_process_memory_fraction(float(frac))
    C = cfg_load()
    lab = Lab04(C)
    f, t = torch.cuda.mem_get_info()
    log(f"GPU {torch.cuda.get_device_name(0)}, free VRAM {f / 1e9:.1f} of {t / 1e9:.1f} GB; mode {a.mode} arm {a.arm}")
    if a.mode == "pilot":
        run_arm(lab, a.arm, C["pilot_seed"], "pilot", limit=a.limit or 1)
        return
    assert CONFIG.exists(), "freeze config.json after the pilot first"
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else (C["arm_b_seeds"] if a.arm == "B" else C["seeds"])
    for seed in seeds:
        run_arm(lab, a.arm, seed, "main")


if __name__ == "__main__":
    main()
