"""Charts and numbers summary for experiment 03 (reads results.json)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
COLORS = {"test": "#1f77b4", "long": "#d62728", "long89": "#9467bd"}
LABELS = {"test": "trained lengths (4-5)", "long": "6-7 words", "long89": "8-9 words"}


def finished(sec):
    return [r for r in sec["runs"].values() if "final" in r]


def row(name, r):
    d = r["final"]["dovo"]
    m = r["final"].get("mip")
    sl = {s["layer"]: s for s in r["sleeps"]}
    steps = ", ".join(f"{l} {s['sleep_steps']}{'' if s['outcome'] == 'resolved' else '*'}" for l, s in sl.items())
    return (f"| {name} | {r['arm']} | {r['seed']} | {d['test']['acc']:.2f} | {d['long']['acc']:.2f} | {d['long89']['acc']:.2f} | "
            f"{(m['test']['acc'] if m else float('nan')):.2f} | {(m['long']['acc'] if m else float('nan')):.2f} | "
            f"{steps} | {r['cost']['world_checks']} |")


def make():
    res = json.loads((HERE / "results.json").read_text())
    explore = res.get("explore", {})
    names = list(explore)

    # attempts.png: development accuracy for each attempt, in the order run
    groups = [(n, explore[n]) for n in names] + [(f"ABLATION:\n{n}", s) for n, s in res.get("ablate", {}).items()]
    if names:
        fig, ax = plt.subplots(figsize=(max(8, 1.1 * len(groups) + 3), 5))
        for i, (n, sec) in enumerate(groups):
            runs = [r for r in finished(sec) if r["arm"] == "A"]
            for k, dx in (("test", -0.2), ("long", 0.0), ("long89", 0.2)):
                vals = [r["final"]["dovo"][k]["acc"] for r in runs]
                if not vals:
                    continue
                ax.bar(i + dx, sum(vals) / len(vals), width=0.2, color=COLORS[k], alpha=0.35,
                       label=LABELS[k] if i == 0 else None)
                ax.plot([i + dx] * len(vals), vals, "o", color=COLORS[k], ms=4)
        ax.axhline(0.8, color=COLORS["test"], ls="--", lw=0.8)
        ax.axhline(0.7, color=COLORS["long"], ls="--", lw=0.8)
        ax.set_xticks(range(len(groups)), [g[0] for g in groups], rotation=30, ha="right", fontsize=8)
        ax.set_ylim(-0.02, 1.22)
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_ylabel("arm A final dovo accuracy (exact answer)")
        ax.set_title("Exploring on development seeds, in the order tried (bar = mean, dot = one seed)\n"
                     "dashed: targets, 80% at trained lengths and 70% at 6-7 words", fontsize=10)
        ax.legend(fontsize=8, loc="upper center", ncol=3, frameon=False)
        fig.tight_layout()
        fig.savefig(HERE / "attempts.png", dpi=130)
        plt.close(fig)

    # confirmation.png: by arm
    conf = res.get("confirm", {})
    if conf:
        rounds = list(conf)
        fig, axes = plt.subplots(1, len(rounds), figsize=(7 * len(rounds), 4.8), squeeze=False)
        for ax, rd in zip(axes[0], rounds):
            runs = finished(conf[rd])
            for i, arm in enumerate("ABC"):
                rs = [r for r in runs if r["arm"] == arm]
                for k, dx in (("test", -0.22), ("long", 0.0), ("long89", 0.22)):
                    vals = [r["final"]["dovo"][k]["acc"] for r in rs]
                    if not vals:
                        continue
                    ax.bar(i + dx, sum(vals) / len(vals), width=0.22, color=COLORS[k], alpha=0.35,
                           label=LABELS[k] if i == 0 else None)
                    ax.plot([i + dx] * len(vals), vals, "o", color=COLORS[k], ms=4)
            ax.axhline(0.8, color=COLORS["test"], ls="--", lw=0.8)
            ax.axhline(0.7, color=COLORS["long"], ls="--", lw=0.8)
            ax.set_xticks(range(3), ["A in order", "B cold", "C unrelated warm-up"])
            ax.set_ylim(-0.02, 1.15)
            ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
            ax.set_ylabel("final dovo accuracy (exact answer)")
            ax.set_title(f"Confirmation {rd} (seeds never used before the freeze)", fontsize=10)
            ax.legend(fontsize=8, loc="upper center", ncol=3, frameon=False)
        fig.tight_layout()
        fig.savefig(HERE / "confirmation.png", dpi=130)
        plt.close(fig)

    head = ["| attempt | arm | seed | dovo 4-5 | dovo 6-7 | dovo 8-9 | mip 4-5 | mip 6-7 | sleep steps (* = set aside) | world checks |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    L = ["## Exploring (development seeds)", ""] + head
    for n in names:
        for r in sorted(finished(explore[n]), key=lambda r: (r["arm"], r["seed"])):
            L.append(row(n, r))
    for sect in ("ablate", "confirm"):
        if res.get(sect):
            L += ["", f"## {sect}", ""] + head
            for n, sec in res[sect].items():
                for r in sorted(finished(sec), key=lambda r: (r["arm"], r["seed"])):
                    L.append(row(n, r))
    (HERE / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    make()
