"""Chart and numbers summary for experiment 02 (reads results.json and 01's results.json)."""
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
R01 = HERE.parent / "01-sleep-time" / "results.json"


def make():
    res = json.loads((HERE / "results.json").read_text())
    r01 = json.loads(R01.read_text())["runs"]
    cfg = json.loads((HERE / "config.json").read_text())
    a_final = sorted(r01[f"A-{s}"]["final"]["dovo"]["test"]["acc"] for s in range(5))
    a_med = statistics.median(a_final)
    target = cfg["target_acc"]
    runs = [r for r in res["runs"].values() if "final" in r]
    # experiment 01's arm B (64 examples) for the same seeds, as the first point
    for s in cfg["seeds"]:
        f = r01[f"B-{s}"]
        sl = next(x for x in f["sleeps"] if x["layer"] == "dovo")
        runs.append({"arm": "B", "drip": 64, "seed": s, "from_01": True, "sleep": sl,
                     "final": {"test": f["final"]["dovo"]["test"], "long": f["final"]["dovo"]["long"]}})
    sizes = sorted({r["drip"] for r in runs})

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharex=True)
    for ax, key, title in [(axes[0], "test", "fresh dovo sequences, trained lengths (4-5 words)"),
                           (axes[1], "long", "dovo at 6-7 words (never trained)")]:
        ax.axhspan(a_final[0], a_final[-1], color="#1f77b4", alpha=0.15,
                   label=f"arm A with 64 examples (exp. 01): {a_final[0]:.0%}-{a_final[-1]:.0%}")
        ax.axhline(a_med, color="#1f77b4", ls="--", lw=1, label=f"arm A median {a_med:.0%}")
        means = []
        for n in sizes:
            rs = sorted([r for r in runs if r["drip"] == n], key=lambda r: r["seed"])
            vals = [r["final"][key]["acc"] for r in rs]
            means.append(sum(vals) / len(vals))
            for j, (r, v) in enumerate(zip(rs, vals)):
                x = n * (1 + (j - 1) * 0.06)
                filled = r["sleep"]["outcome"] == "resolved"
                ax.plot(x, v, "o", color="#d62728", mfc="#d62728" if filled else "white", mew=1.5)
        ax.plot(sizes, means, "-", color="#d62728", lw=1.5, alpha=0.7, label="arm B cold (mean of 3 seeds)")
        ax.set_xscale("log", base=2)
        ax.set_xticks(sizes, [str(n) for n in sizes])
        ax.set_ylim(-0.02, 1.02)
        ax.set_xlabel("dovo examples given to the cold model")
        ax.set_ylabel("final accuracy (exact answer)")
        ax.set_title(title, fontsize=10)
    axes[0].legend(loc="lower right", fontsize=8)
    fig.suptitle("How much data the cold model needs to match the in-order model "
                 "(dot = one seed; filled = woke, hollow = set aside)")
    fig.tight_layout()
    fig.savefig(HERE / "exchange_rate.png", dpi=130)
    plt.close(fig)

    L = ["| drip | seed | outcome | steps | examples seen | best wake | train acc | final dovo (4-5) | mip line | final 6-7 |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    reached = None
    for n in sizes:
        rs = sorted([r for r in runs if r["drip"] == n], key=lambda r: r["seed"])
        for r in rs:
            s, f = r["sleep"], r["final"]
            L.append(f"| {n}{' (exp. 01)' if r.get('from_01') else ''} | {r['seed']} | {s['outcome']} | {s['sleep_steps']} | "
                     f"{s['new_examples_seen']} | {s['best_wake_acc']:.2f} | {s['train_acc_at_wake']:.2f} | "
                     f"{f['test']['acc']:.2f} | {f['test'].get('work_acc', 0):.2f} | {f['long']['acc']:.2f} |")
        hits = sum(r["final"]["test"]["acc"] >= target for r in rs)
        if reached is None and hits >= 2 and len(rs) == 3:
            reached = n
    L.append(f"\nArm A in experiment 01 (64 examples), final dovo by seed: {', '.join(f'{v:.2f}' for v in a_final)}; "
             f"median {a_med:.2f}; target used {target:.2f}.")
    if reached:
        L.append(f"Smallest drip with cold dovo >= {target:.0%} in at least 2 of 3 seeds: {reached} "
                 f"-> the prerequisites were worth about {reached // 64} times the data.")
    else:
        best = max(sizes, key=lambda n: sum(r["final"]["test"]["acc"] for r in runs if r["drip"] == n))
        L.append(f"No drip size reached {target:.0%} in 2 of 3 seeds; best mean at {best}.")
    L.append("Best 6-7-word score at any size: "
             f"{max(r['final']['long']['acc'] for r in runs):.2f}")
    (HERE / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    make()
