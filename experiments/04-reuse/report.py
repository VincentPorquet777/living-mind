"""Charts and summary for experiment 04: cost_by_position.png, cumulative.png, summary.md, results.json."""
import json
import statistics as st
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
COL = {"A": "#1f77b4", "B": "#7f7f7f", "C": "#d62728"}
LAB = {"A": "A bricks first", "B": "B cold (each skill alone)", "C": "C no bricks taught"}
FAIL = 256      # where "more than 128" is drawn


def load(section="main"):
    runs = {}
    for p in sorted((HERE / "runs").glob(f"{section}-*.json")):
        r = json.loads(p.read_text())
        runs[(r["arm"], r["seed"])] = r
    return runs


def cost_val(r):
    return r["cost"] if r["cost"] else FAIL


def used(r):
    """Outside examples actually used for a skill: the largest drip tried (drips are nested)."""
    return r["carried"]


def b_cost(runs, seed, name):
    b = runs.get(("B", seed))
    if not b:
        return None
    for r in b["skills"]:
        if r["skill"] == name:
            return r
    return None


def cost_by_position(runs, seeds):
    fig, axes = plt.subplots(1, len(seeds), figsize=(5.2 * len(seeds), 4.8), sharey=True)
    if len(seeds) == 1:
        axes = [axes]
    for ax, seed in zip(axes, seeds):
        for arm, dx, mk in (("A", -0.15, "o"), ("C", 0.15, "s")):
            r = runs.get((arm, seed))
            if not r:
                continue
            xs = [s["position"] + dx for s in r["skills"]]
            ys = [cost_val(s) for s in r["skills"]]
            ax.plot(xs, ys, marker=mk, color=COL[arm], label=LAB[arm], lw=1.2)
        ref = runs.get(("A", seed)) or runs.get(("C", seed))
        bx, by = [], []
        for s in ref["skills"]:
            b = b_cost(runs, seed, s["skill"])
            if b:
                bx.append(s["position"])
                by.append(cost_val(b))
        if bx:
            ax.scatter(bx, by, marker="_", s=260, color=COL["B"], linewidths=3, label="B: same skill learned cold", zorder=3)
        ax.set_yscale("log", base=2)
        ax.set_yticks([8, 16, 32, 64, 128, FAIL])
        ax.set_yticklabels(["8", "16", "32", "64", "128", ">128"])
        ax.set_xticks([s["position"] for s in ref["skills"]])
        ax.set_xticklabels([f"{s['position']}\n{s['skill']}\n({s['brick']})" for s in ref["skills"]], fontsize=7)
        ax.set_title(f"seed {seed}", fontsize=10)
        ax.grid(alpha=0.3)
        ax.set_ylim(6, 330)
    axes[0].set_ylabel("cost: fewest outside examples that worked")
    axes[0].legend(fontsize=8, loc="upper right")
    fig.suptitle("Experiment 04: what each new skill cost, by its place in the order", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(HERE / "cost_by_position.png", dpi=110)
    plt.close(fig)


def totals(runs, arm, seed):
    """Running total of outside examples after each skill (A starts at 128 for the bricks)."""
    ref = runs.get(("A", seed)) or runs.get(("C", seed))
    out = [128 if arm == "A" else 0]
    for s in ref["skills"]:
        if arm == "B":
            b = b_cost(runs, seed, s["skill"])
            if b is None:
                return None
            out.append(out[-1] + used(b))
        else:
            r = runs.get((arm, seed))
            if not r:
                return None
            rs = next(x for x in r["skills"] if x["skill"] == s["skill"])
            out.append(out[-1] + used(rs))
    return out


def cumulative(runs, seeds):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for arm in ("A", "B", "C"):
        lines = [t for t in (totals(runs, arm, s) for s in seeds) if t]
        if not lines:
            continue
        n = len(lines[0])
        for t in lines:
            ax.plot(range(n), t, color=COL[arm], alpha=0.25, lw=1)
        ax.plot(range(n), [st.mean(c) for c in zip(*lines)], color=COL[arm], lw=2.5,
                label=f"{LAB[arm]} (mean of {len(lines)} seeds)")
    ax.set_xlabel("skills learned")
    ax.set_ylabel("outside examples used so far")
    ax.set_title("Experiment 04: running total of outside examples (thin = one seed; a skill over 128 counts as 128)", fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / "cumulative.png", dpi=110)
    plt.close(fig)


def break_even(runs, seed):
    a, b = totals(runs, "A", seed), totals(runs, "B", seed)
    if not a or not b:
        return None
    for k, (x, y) in enumerate(zip(a, b)):
        if k and x < y:
            return k
    return "never in this run"


def summary(runs, seeds, section):
    L = [f"# Experiment 04 summary ({section}, seeds {', '.join(map(str, seeds))})", ""]
    L += ["## Cost of each skill (outside examples; >128 = failed at 128)", "",
          "| seed | # | skill | brick | final step | A | B cold | C |", "|---|---|---|---|---|---|---|---|"]
    for seed in seeds:
        ref = runs.get(("A", seed)) or runs.get(("C", seed))
        for s in ref["skills"]:
            row = []
            for arm in "ABC":
                if arm == "B":
                    x = b_cost(runs, seed, s["skill"])
                else:
                    r = runs.get((arm, seed))
                    x = next((y for y in r["skills"] if y["skill"] == s["skill"]), None) if r else None
                row.append(x["cost_text"] if x else "-")
            L.append(f"| {seed} | {s['position']} | {s['skill']} | {s['brick']} | {s['final']} | " + " | ".join(row) + " |")
    L += ["", "## Typical cost per skill", "", "| arm | median | mean (>128 counted as 128) | failed at 128 | skills |", "|---|---|---|---|---|"]
    for arm in "ABC":
        xs = [s for (a, sd), r in runs.items() if a == arm for s in r["skills"]]
        if xs:
            L.append(f"| {LAB[arm]} | {st.median(cost_val(s) for s in xs) if all(s['cost'] for s in xs) else st.median([cost_val(s) for s in xs])} | "
                     f"{st.mean(used(s) for s in xs):.1f} | {sum(not s['cost'] for s in xs)} | {len(xs)} |")
    L += ["", "## Cost by position (mean over seeds, >128 counted as 128)", "", "| position | A | C | B (same skill cold) |", "|---|---|---|---|"]
    n = max(len(r["skills"]) for r in runs.values())
    for k in range(n):
        row = []
        for arm in "AC":
            v = [used(r["skills"][k]) for (a, sd), r in runs.items() if a == arm and len(r["skills"]) > k]
            row.append(f"{st.mean(v):.0f}" if v else "-")
        v = []
        for seed in seeds:
            ref = runs.get(("A", seed)) or runs.get(("C", seed))
            if len(ref["skills"]) > k:
                b = b_cost(runs, seed, ref["skills"][k]["skill"])
                if b:
                    v.append(used(b))
        row.append(f"{st.mean(v):.0f}" if v else "-")
        L.append(f"| {k + 1} | " + " | ".join(row) + " |")
    L += ["", "## Running totals and break-even (A below B)", ""]
    for seed in seeds:
        L.append(f"- seed {seed}: A {totals(runs, 'A', seed)}, B {totals(runs, 'B', seed)}, C {totals(runs, 'C', seed)}; "
                 f"A below B after skill: {break_even(runs, seed)}")
    L += ["", "## Every try (arm, seed, skill: drip -> outcome at steps, fresh / working / train accuracy)", ""]
    for (arm, seed), r in sorted(runs.items()):
        for b in r.get("bricks", []):
            L.append(f"- {arm} {seed} brick {b['layer']}: {b['outcome']} at {b['sleep_steps']}, fresh {b['fresh_acc']:.2f}")
        for s in r["skills"]:
            t = "; ".join(f"{x['drip']} -> {x['outcome']} at {x['sleep_steps']}, {x['fresh_acc']:.2f}/{x['fresh_work_acc']:.2f}/{x['train_acc']:.2f}"
                          for x in s["tries"])
            L.append(f"- {arm} {seed} #{s['position']} {s['skill']}: {t}")
    L += ["", "## Before training on a new skill: working line and answer already right (wake set, first try)", "",
          "| arm | seed | " + " | ".join(f"#{k + 1}" for k in range(n)) + " |", "|---|---|" + "---|" * n]
    for (arm, seed), r in sorted(runs.items()):
        if arm == "B":
            continue
        L.append(f"| {arm} | {seed} | " + " | ".join(f"{s['surprise_work_acc']:.2f}/{s['surprise_acc']:.2f}" for s in r["skills"]) + " |")
    L += ["", "## Arm C: can it do zarn and mip as tasks of their own (never taught), after each skill", "",
          "| seed | " + " | ".join(f"#{k + 1}" for k in range(n)) + " |", "|---|" + "---|" * n]
    for (arm, seed), r in sorted(runs.items()):
        if arm == "C":
            L.append(f"| {seed} | " + " | ".join(f"{s['bricks_now']['zarn']['acc']:.2f}/{s['bricks_now']['mip']['acc']:.2f}" for s in r["skills"]) + " |")
    L += ["", "## Kept at the end of the run (fresh 128, answer line)", ""]
    for (arm, seed), r in sorted(runs.items()):
        k = r.get("kept_at_end")
        if k:
            learnt = [s["fresh_acc"] for s in r["skills"]]
            now = [k[s["skill"]]["acc"] for s in r["skills"]]
            L.append(f"- {arm} {seed}: zarn {k['zarn']['acc']:.2f}, mip {k['mip']['acc']:.2f}; skills when learned mean {st.mean(learnt):.2f}, "
                     f"at the end mean {st.mean(now):.2f}, at or above 80%: {sum(x >= 0.8 for x in now)} of {len(now)}; "
                     + ", ".join(f"{s['skill']} {k[s['skill']]['acc']:.2f}" for s in r["skills"]))
    L += ["", "## Time", ""]
    for (arm, seed), r in sorted(runs.items()):
        secs = sum(x["seconds"] for s in r["skills"] for x in s["tries"]) + sum(b["seconds"] for b in r.get("bricks", []))
        L.append(f"- {arm} {seed}: {secs / 60:.0f} min in sleeps, {sum(len(s['tries']) for s in r['skills'])} tries")
    (HERE / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def make(section="main"):
    runs = load(section)
    if not runs:
        section, runs = "pilot", load("pilot")
    seeds = sorted({sd for _, sd in runs})
    cost_by_position(runs, seeds)
    cumulative(runs, seeds)
    summary(runs, seeds, section)
    (HERE / "results.json").write_text(json.dumps({section: {f"{a}-{s}": r for (a, s), r in sorted(runs.items())}}, indent=1))
    print(f"wrote cost_by_position.png, cumulative.png, summary.md, results.json from '{section}' ({len(runs)} runs)")


if __name__ == "__main__":
    make()
