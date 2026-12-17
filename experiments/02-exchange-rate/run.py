"""Experiment 02: the exchange rate.

Arm B (cold dovo) at larger drip sizes. Everything else is experiment 01's
frozen recipe (sleeplib.py is an unchanged copy of 01's run.py), with the step
cap raised to 4,000. The first 64 drip examples of every run are exactly 01's;
extra examples are new sequences drawn disjoint from every 01 set, so the wake
check, final test and long test are identical to experiment 01's.

Usage:
  python run.py run 128 256 512 1024 2048    # sizes to run (seeds from config.json)
  python run.py plots
"""
import json
import random
import sys
import time
from pathlib import Path

import sleeplib as S  # sets USE_HUB_KERNELS before torch/transformers load
import torch

HERE = Path(__file__).parent
RESULTS = HERE / "results.json"
CFG = json.loads((HERE / "config.json").read_text())


def extend_drip(world, layer, n, seed):
    sets = world.data[layer]
    used = {tuple(s) for k in sets for s in sets[k]}
    drip = [list(s) for s in sets["drip"]]
    rng = random.Random(f"extra-{seed}-{layer}")
    while len(drip) < n:
        s = tuple(rng.choice(world.vocab) for _ in range(rng.choice(CFG["train_lens"])))
        if s not in used:
            used.add(s)
            drip.append(list(s))
    sets["drip"] = drip
    return world


def load():
    return json.loads(RESULTS.read_text()) if RESULTS.exists() else {"runs": {}}


def save(res):
    tmp = RESULTS.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1))
    tmp.replace(RESULTS)


def run(sizes):
    lab = S.Lab(CFG)
    res = load()
    f, t = torch.cuda.mem_get_info()
    S.log(f"GPU {torch.cuda.get_device_name(0)}, free {f / 1e9:.1f} of {t / 1e9:.1f} GB; sizes {sizes}")
    t0 = time.time()
    for n in sizes:
        for seed in CFG["seeds"]:
            key = f"B-{n}-{seed}"
            if key in res["runs"] and "final" in res["runs"][key]:
                S.log(f"skip {key}")
                continue
            world = extend_drip(S.World(seed, CFG), "dovo", n, seed)
            assert world.data["dovo"]["drip"][:64] == S.World(seed, CFG).data["dovo"]["drip"]
            model = lab.fresh_model(seed)
            S.log(f"B drip {n} seed {seed}")
            rec = S.sleep(lab, model, world, "dovo", [], seed)
            test = lab.evaluate(model, world, "dovo", world.data["dovo"]["test"], keep_preds=True)
            lng = lab.evaluate(model, world, "dovo", world.data["dovo"]["long"], keep_preds=True)
            res["runs"][key] = {"arm": "B", "drip": n, "seed": seed, "sleep": rec,
                                "final": {"test": test, "long": lng}}
            save(res)
            S.log(f"  final drip {n} seed {seed}: test {test['acc']:.2f} (mip line {test['work_acc']:.2f}), "
                  f"long {lng['acc']:.2f}; elapsed {(time.time() - t0) / 60:.1f} min")
            del model
            torch.cuda.empty_cache()


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run([int(x) for x in sys.argv[2:]])
    elif sys.argv[1] == "plots":
        import report
        report.make()
