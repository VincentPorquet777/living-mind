"""Charts and summary for experiment 05: by_arm.png, choices.png, summary.md."""
import json
import statistics as st
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
TESTS = [("short", "2-3 words"), ("test", "4-5 words\n(trained lengths)"), ("long", "6-7 words"), ("long89", "8-9 words")]
NAMES = {"start": "before dovo", "P": "P passive", "D": "D dreaming (unchecked)", "R": "R checked at random",
         "S": "S checked by choice", "R64": "R, 64 checks a round", "S64": "S, 64 checks a round"}
COLORS = {"start": "#cccccc", "P": "#4d4d4d", "D": "#9467bd", "R": "#1f77b4", "S": "#d62728",
          "R64": "#aec7e8", "S64": "#ff9896"}


def section():
    res = json.loads((HERE / "results.json").read_text())
    key = "main" if "main" in res else "pilot"
    return key, res[key]


def seeds_of(sec):
    return sorted({int(k.split("-")[1]) for k in sec["runs"]})


def arms_of(sec):
    order = ["P", "D", "R", "S", "R64", "S64"]
    have = {k.split("-")[0] for k in sec["runs"]}
    return [a for a in order if a in have]


def values(sec, arm, test, field="acc", rnd=None):
    out = []
    for s in seeds_of(sec):
        if arm == "start":
            out.append(sec["prereq"][str(s)]["dovo_before"][test][field])
            continue
        r = sec["runs"].get(f"{arm}-{s}")
        if r:
            ev = r["final"] if rnd is None else r["rounds"][rnd]["eval"]
            out.append(ev[test][field])
    return out


def by_arm(sec, seeds):
    arms = ["start"] + arms_of(sec)
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.4))
    w = 0.8 / len(arms)
    for ax, field, title in ((axes[0], "acc", "answer line"), (axes[1], "work_acc", "working line (mip: ...)")):
        for i, a in enumerate(arms):
            for j, (t, _) in enumerate(TESTS):
                v = values(sec, a, t, field)
                x = j + (i - (len(arms) - 1) / 2) * w
                ax.bar(x, st.mean(v), w * 0.92, color=COLORS[a], alpha=0.55 if a != "start" else 1,
                       hatch="//" if a.endswith("64") else None, edgecolor="white",
                       label=NAMES[a] if j == 0 else None)
                ax.scatter([x] * len(v), v, s=12, color=COLORS[a] if a != "start" else "#888", zorder=3)
        ax.set_xticks(range(len(TESTS)))
        ax.set_xticklabels([n for _, n in TESTS])
        ax.set_ylim(-0.02, 1.08)
        ax.set_ylabel("share correct")
        ax.set_title(f"dovo, {title}; seeds {', '.join(map(str, seeds))} (bar = mean, dot = one seed)", fontsize=10)
        ax.grid(axis="y", alpha=0.3)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(arms), frameon=False, fontsize=9)
    fig.suptitle("Experiment 05: what each kind of sleep leaves after 600 steps (same drip, same steps)", fontsize=12)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    fig.savefig(HERE / "by_arm.png", dpi=110)
    plt.close(fig)


def choices(sec, seeds):
    arms = [a for a in ("S", "S64") if a in arms_of(sec)]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    ax = axes[0]
    lens = [2, 3, 4, 5]
    shades = ["#fdd0a2", "#fd8d3c", "#d94801", "#7f2704"]
    a = "S"
    for rnd in range(4):
        counts = {n: 0 for n in lens}
        tot = 0
        for s in seeds:
            r = sec["runs"].get(f"{a}-{s}")
            for n in r["rounds"][rnd]["chosen_lens"]:
                counts[n] += 1
                tot += 1
        bottom = 0
        for n, c in zip(lens, shades):
            v = counts[n] / tot
            ax.bar(rnd + 1, v, 0.6, bottom=bottom, color=c, label=f"{n} words" if rnd == 0 else None)
            if v > 0.06:
                ax.text(rnd + 1, bottom + v / 2, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if n >= 4 else "black")
            bottom += v
    ax.axhline(0.25, ls=":", color="k", lw=0.8)
    ax.set_title("S: lengths of the 16 problems it chose\n(candidates: about 25% of each length)", fontsize=10)
    ax.set_xlabel("round")
    ax.set_ylabel("share of chosen problems")
    ax.set_xticks([1, 2, 3, 4])
    ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))

    ax = axes[1]
    for a, mk in zip(arms, ("o", "s")):
        for key, col, lab in (("chosen_wrong", COLORS[a], "chosen"), ("others_wrong", "#555", "not chosen")):
            per = [[sec["runs"][f"{a}-{s}"]["rounds"][rnd][key] for s in seeds] for rnd in range(4)]
            ax.plot([1, 2, 3, 4], [st.mean(p) for p in per], marker=mk, color=col,
                    ls="-" if a == "S" else "--", label=f"{NAMES[a].split(',')[0] if a == 'S' else 'S64'}: {lab}")
            for rnd, p in enumerate(per):
                ax.scatter([rnd + 1] * len(p), p, s=8, color=col, alpha=0.5)
    ax.set_ylim(-0.02, 1.05)
    ax.set_title("S: how often its own answer was wrong\n(on the problems it chose vs the rest of the 256)", fontsize=10)
    ax.set_xlabel("round (answers before that round's training)")
    ax.set_xticks([1, 2, 3, 4])
    ax.legend(fontsize=8)

    ax = axes[2]
    per = [[sec["runs"][f"D-{s}"]["rounds"][rnd]["own_wrong"] for s in seeds] for rnd in range(4)]
    ax.plot([1, 2, 3, 4], [st.mean(p) for p in per], marker="o", color=COLORS["D"], label="D: answer wrong")
    perw = [[sec["runs"][f"D-{s}"]["rounds"][rnd]["own_work_wrong"] for s in seeds] for rnd in range(4)]
    ax.plot([1, 2, 3, 4], [st.mean(p) for p in perw], marker="s", ls="--", color=COLORS["D"], alpha=0.6,
            label="D: working line wrong")
    for rnd, p in enumerate(per):
        ax.scatter([rnd + 1] * len(p), p, s=8, color=COLORS["D"], alpha=0.5)
    ax.set_ylim(-0.02, 1.05)
    ax.set_title("D: share of its unchecked answers that were wrong\nwhen they went into the practice pool", fontsize=10)
    ax.set_xlabel("round")
    ax.set_xticks([1, 2, 3, 4])
    ax.legend(fontsize=8)
    fig.suptitle(f"Experiment 05: what the model chose to have checked, and what dreaming fed it (seeds {', '.join(map(str, seeds))})", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(HERE / "choices.png", dpi=110)
    plt.close(fig)


def pct(v):
    return f"{st.mean(v) * 100:.0f}%"


def summary(key, sec, seeds):
    arms = arms_of(sec)
    L = [f"# Experiment 05 summary ({key}, seeds {', '.join(map(str, seeds))})", ""]
    L += ["## Prerequisites (01's arm A recipe) and dovo before sleep", "",
          "| seed | zarn steps | mip steps | zarn | mip | dovo 2-3 / 4-5 / 6-7 / 8-9 before |", "|---|---|---|---|---|---|"]
    for s in seeds:
        p = sec["prereq"][str(s)]
        sl = p["sleeps"]
        b = p["dovo_before"]
        L.append(f"| {s} | {sl[0]['outcome']} at {sl[0]['sleep_steps']} | {sl[1]['outcome']} at {sl[1]['sleep_steps']} | "
                 f"{p['acc']['zarn']:.2f} | {p['acc']['mip']:.2f} | " + " / ".join(f"{b[t]['acc']:.2f}" for t, _ in TESTS) + " |")
    for field, title in (("acc", "answer line"), ("work_acc", "working line")):
        L += ["", f"## dovo after 600 steps, {title} (mean; per seed in brackets)", "",
              "| arm | " + " | ".join(n.split("\n")[0] for _, n in TESTS) + " |", "|---|" + "---|" * len(TESTS)]
        for a in ["start"] + arms:
            row = []
            for t, _ in TESTS:
                v = values(sec, a, t, field)
                row.append(f"{pct(v)} ({', '.join(f'{x:.2f}' for x in v)})")
            L.append(f"| {NAMES[a]} | " + " | ".join(row) + " |")
    L += ["", "## dovo 4-5 words, answer line, after each round (mean over seeds)", "",
          "| arm | round 1 | round 2 | round 3 | round 4 |", "|---|---|---|---|---|"]
    for a in arms:
        L.append(f"| {NAMES[a]} | " + " | ".join(pct(values(sec, a, "test", rnd=r)) for r in range(4)) + " |")
    L += ["", "## dovo 2-3 words, answer line, after each round", "",
          "| arm | round 1 | round 2 | round 3 | round 4 |", "|---|---|---|---|---|"]
    for a in arms:
        L.append(f"| {NAMES[a]} | " + " | ".join(pct(values(sec, a, "short", rnd=r)) for r in range(4)) + " |")
    L += ["", "## zarn and mip at the end (4-5 words; before dovo in the first row)", "",
          "| arm | zarn | mip |", "|---|---|---|"]
    L.append("| before dovo | " + pct([sec["prereq"][str(s)]["acc"]["zarn"] for s in seeds]) + " | "
             + pct([sec["prereq"][str(s)]["acc"]["mip"] for s in seeds]) + " |")
    for a in arms:
        rs = [sec["runs"][f"{a}-{s}"] for s in seeds]
        L.append(f"| {NAMES[a]} | {pct([r['prereqs_final']['zarn'] for r in rs])} | {pct([r['prereqs_final']['mip'] for r in rs])} |")
    for a in [x for x in ("S", "S64") if x in arms]:
        L += ["", f"## {NAMES[a]}: what it chose, round by round", "",
              "| seed | round | lengths chosen (2/3/4/5) | its answer wrong: chosen | rest | working wrong: chosen | rest |",
              "|---|---|---|---|---|---|---|"]
        for s in seeds:
            for rec in sec["runs"][f"{a}-{s}"]["rounds"]:
                c = rec["chosen_lens"]
                L.append(f"| {s} | {rec['round']} | {'/'.join(str(c.count(n)) for n in (2, 3, 4, 5))} | "
                         f"{rec['chosen_wrong']:.2f} | {rec['others_wrong']:.2f} | {rec['chosen_work_wrong']:.2f} | {rec['others_work_wrong']:.2f} |")
    if "D" in arms:
        L += ["", "## D dreaming: its own answers going into the pool", "",
              "| seed | round 1 | round 2 | round 3 | round 4 | refused by the length guard |", "|---|---|---|---|---|---|"]
        for s in seeds:
            rs = sec["runs"][f"D-{s}"]["rounds"]
            L.append(f"| {s} | " + " | ".join(f"{r['own_wrong']:.2f}" for r in rs) + f" | {sum(r['refused_by_guard'] for r in rs)} |")
    L += ["", "## Cost and time", ""]
    for a in arms:
        r0 = sec["runs"][f"{a}-{seeds[0]}"]
        secs = [sec["runs"][f"{a}-{s}"]["seconds"] for s in seeds]
        L.append(f"- {NAMES[a]}: batch {r0['batch']}, world checks {r0['checks_per_round'] * 4}, "
                 f"{st.mean(secs) / 60:.1f} min per seed")
    (HERE / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def make():
    key, sec = section()
    seeds = seeds_of(sec)
    by_arm(sec, seeds)
    if "S" in arms_of(sec) and "D" in arms_of(sec):
        choices(sec, seeds)
    summary(key, sec, seeds)
    print(f"wrote by_arm.png, choices.png, summary.md from '{key}' ({len(seeds)} seeds)")


if __name__ == "__main__":
    make()
