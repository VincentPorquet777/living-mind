"""Plots and a numbers summary from results.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
COLORS = {"A": "#1f77b4", "B": "#d62728", "C": "#2ca02c"}
NAMES = {"A": "A in order", "B": "B cold", "C": "C unrelated warm-up"}


def dovo_sleep(run):
    return next(s for s in run["sleeps"] if s["layer"] == "dovo")


def make():
    res = json.loads((HERE / "results.json").read_text())
    runs = [r for r in res.get("runs", {}).values() if "final" in r]
    arms = sorted({r["arm"] for r in runs})

    # sleep_time.png: two panels, steps and new-layer examples seen
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6))
    for ax, key, label in [(axes[0], "sleep_steps", "dovo sleep (training steps)"),
                           (axes[1], "new_examples_seen", "dovo sleep (new-layer examples seen)"),
                           (axes[2], "best_wake_acc", "best dovo wake-check accuracy")]:
        for i, arm in enumerate(arms):
            rs = sorted([r for r in runs if r["arm"] == arm], key=lambda r: r["seed"])
            vals = [dovo_sleep(r)[key] for r in rs]
            ax.bar(i, sum(vals) / len(vals), color=COLORS[arm], alpha=0.35, width=0.6)
            for j, (r, v) in enumerate(zip(rs, vals)):
                s = dovo_sleep(r)
                x = i + (j - (len(vals) - 1) / 2) * 0.08
                if s["outcome"] == "resolved":
                    ax.plot(x, v, "o", color=COLORS[arm])
                else:
                    ax.plot(x, v, "o", mfc="white", mec=COLORS[arm], mew=1.5)
        ax.set_xticks(range(len(arms)), [NAMES[a] for a in arms])
        ax.set_ylabel(label)
    for ax in axes[:2]:
        ax.set_title("filled = woke (>=90% twice); hollow = set aside, never woke", fontsize=9)
    axes[2].axhline(0.9, color="grey", ls="--", lw=0.8)
    axes[2].set_ylim(0, 1.02)
    axes[2].set_title("dashed line = 90% wake bar", fontsize=9)
    fig.suptitle("dovo sleep by arm (bar = mean over seeds, dot = one seed). Hollow dots stopped for lack of progress, not because they learned.")
    fig.tight_layout()
    fig.savefig(HERE / "sleep_time.png", dpi=130)
    plt.close(fig)

    # wake_curves.png
    fig, ax = plt.subplots(figsize=(8, 4.5))
    seen = set()
    for r in sorted(runs, key=lambda r: (r["arm"], r["seed"])):
        s = dovo_sleep(r)
        xs = [0] + [c["step"] for c in s["checks"]]
        ys = [s["surprise_acc"]] + [c["acc"] for c in s["checks"]]
        lab = NAMES[r["arm"]] if r["arm"] not in seen else None
        seen.add(r["arm"])
        ax.plot(xs, ys, color=COLORS[r["arm"]], alpha=0.8, lw=1.4, label=lab)
    ax.axhline(0.9, color="grey", ls="--", lw=0.8)
    ax.set_xlabel("training steps in the dovo sleep")
    ax.set_ylabel("wake-check accuracy (exact answer)")
    ax.set_ylim(-0.02, 1.02)
    ax.legend()
    ax.set_title("dovo wake-check accuracy during sleep (one line per seed)")
    fig.tight_layout()
    fig.savefig(HERE / "wake_curves.png", dpi=130)
    plt.close(fig)

    # summary.md: every number, for writing the report
    L = ["| arm | seed | dovo outcome | steps | new ex. seen | surprise loss | surprise acc | best wake | train acc at wake | mip-line acc (last check) | final dovo | final long | prereqs before dovo | earlier sleeps |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(runs, key=lambda r: (r["arm"], r["seed"])):
        s = dovo_sleep(r)
        f = r["final"]["dovo"]
        pre = ", ".join(f"{k} {v:.2f}" for k, v in r.get("prereqs_before_dovo", {}).items()) or "-"
        earlier = ", ".join(f"{x['layer']} {x['sleep_steps']}{'' if x['outcome'] == 'resolved' else ' (set aside)'}"
                            for x in r["sleeps"] if x["layer"] != "dovo") or "-"
        L.append(f"| {r['arm']} | {r['seed']} | {s['outcome']} | {s['sleep_steps']} | {s['new_examples_seen']} | "
                 f"{s['surprise_loss']:.2f} | {s['surprise_acc']:.2f} | {s['best_wake_acc']:.2f} | {s['train_acc_at_wake']:.2f} | "
                 f"{s['checks'][-1].get('work_acc')} | {f['test']['acc']:.2f} (mip line {f['test'].get('work_acc', 0):.2f}) | "
                 f"{f['long']['acc']:.2f} (mip line {f['long'].get('work_acc', 0):.2f}) | {pre} | {earlier} |")
    for r in sorted(runs, key=lambda r: r["seed"]):
        if r["arm"] == "A":
            L.append(f"\nArm A seed {r['seed']} finals: " + ", ".join(
                f"{l} {v['test']['acc']:.2f} / long {v['long']['acc']:.2f}" for l, v in r["final"].items()))
    (HERE / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    make()
