"""Charts and numbers summary for experiment 06 (reads results.json)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
METHODS = ["T", "O", "A", "L"]
MCOL = {"T": "#1f77b4", "O": "#ff7f0e", "A": "#2ca02c", "L": "#d62728"}
MNAME = {"T": "T text", "O": "O output probabilities", "A": "A internal states", "L": "L local one-step"}
FACT_TESTS = ["direct", "applied", "chained", "inverse"]
# the fact panel and Part 2 use inverse_ns: the inverse question on words outside swap pairs only
# (in a swap pair, Z[Z[w]] == w, so the inverse is answered by a forward lookup; found 18 Dec, see REPORT.md)
FACT_PLOT = ["direct", "applied", "chained", "inverse_ns"]
RULE_TESTS = ["rule_shown", "rule_longer", "fact_direct"]
FOUR = FACT_PLOT
LABEL = {"inverse_ns": "inverse\n(no swap pairs)", "rule_shown": "rule, lengths shown",
         "rule_longer": "rule, 6 words", "fact_direct": "fact in lesson"}


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def seeds_of(part1):
    return sorted(part1, key=int)


def use_by_method(res):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw={"width_ratios": [4, 3]})
    for ax, kind, tests in ((axes[0], "fact", FACT_PLOT), (axes[1], "rule", RULE_TESTS)):
        p1 = res["part1_fix"] if kind == "fact" and res.get("part1_fix") else res["part1"]
        seeds = seeds_of(p1)
        groups = ["floor"] + METHODS + ["ceiling"]
        w = 0.8 / len(groups)
        for gi, g in enumerate(groups):
            for ti, test in enumerate(tests):
                if g in ("floor", "ceiling"):
                    vals = [p1[s][kind][g][test] for s in seeds if kind in p1[s] and test in p1[s][kind][g]]
                    col = "#999999" if g == "floor" else "#444444"
                else:
                    vals = [p1[s][kind][g][test] for s in seeds if test in p1[s].get(kind, {}).get(g, {})]
                    col = MCOL[g]
                if not vals:
                    continue
                x = ti + (gi - (len(groups) - 1) / 2) * w
                ax.bar(x, mean(vals), width=w, color=col, alpha=0.45,
                       label=(MNAME.get(g, g) if ti == 0 else None))
                ax.plot([x] * len(vals), vals, "o", color=col, ms=3)
        ax.set_xticks(range(len(tests)), [LABEL.get(x, x) for x in tests])
        ax.set_ylim(-0.02, 1.12)
        ax.set_ylabel("share correct")
        ax.set_title(f"{kind} lesson, seeds {', '.join(seeds)} (bar = mean, dot = one seed)", fontsize=10)
    axes[0].legend(fontsize=8, ncol=6, loc="upper center", bbox_to_anchor=(0.5, -0.16), frameon=False)
    fig.suptitle("Experiment 06: what each way of writing the lesson into the weights can do afterwards, without the lesson in view",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(HERE / "use_by_method.png", dpi=130)
    plt.close(fig)


def where(res):
    p1 = res["part1"]
    seeds = seeds_of(p1)
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), sharey="row")
    for col, kind in enumerate(("fact", "rule")):
        for m in METHODS:
            rows = [p1[s][kind][m]["change_by_layer"] for s in seeds if m in p1[s].get(kind, {})]
            if not rows:
                continue
            n = len(rows[0])
            ys = [mean(r[i] for r in rows) for i in range(n)]
            axes[0, col].plot(range(n), ys, "-o", ms=3, color=MCOL[m], label=MNAME[m])
            tot = sum(ys)
            axes[1, col].plot(range(n), [y / tot for y in ys], "-o", ms=3, color=MCOL[m], label=MNAME[m])
        axes[0, col].set_yscale("log")
        axes[0, col].set_ylabel("size of change / size of the layer's weights")
        axes[0, col].set_title(f"{kind} lesson: size of the change at each layer (mean over seeds)", fontsize=10)
        axes[1, col].set_ylabel("share of the method's change")
        axes[1, col].set_title(f"{kind} lesson: the same, as each method's share per layer", fontsize=10)
        for ax in axes[:, col]:
            ax.set_xlabel("layer (0 = bottom)")
            ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(HERE / "where.png", dpi=130)
    plt.close(fig)


def four(sc):
    return mean(sc.get(t, sc["inverse"] if t == "inverse_ns" else 0) for t in FOUR)


def retention(res):
    p2 = res.get("part2", {})
    if not p2:
        return
    keys = sorted(p2)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
    for key in keys:
        m, rp = key.split("|")
        ls = "-" if rp == "replay" else "--"
        runs = [r for r in p2[key].values() if r.get("matrix")]
        if not runs:
            continue
        K = min(len(r["matrix"]) for r in runs)
        newest = [mean(four(r["matrix"][k][k]) for r in runs) for k in range(K)]
        older = [mean(mean(four(r["matrix"][k][j]) for j in range(k)) for r in runs) if k else float("nan")
                 for k in range(K)]
        first = [mean(four(r["matrix"][k][0]) for r in runs) for k in range(K)]
        axes[0].plot(range(1, K + 1), newest, ls, marker="o", ms=3, color=MCOL[m], label=f"{m}, {rp}")
        axes[1].plot(range(1, K + 1), older, ls, marker="o", ms=3, color=MCOL[m], label=f"{m}, {rp}: all earlier")
        axes[1].plot(range(1, K + 1), first, ls, marker="x", ms=4, color=MCOL[m], alpha=0.5,
                     label=f"{m}, {rp}: lesson 1 only")
    axes[0].set_title("the lesson just written", fontsize=10)
    axes[1].set_title("lessons written before it", fontsize=10)
    for ax in axes:
        ax.set_xlabel("lessons written so far")
        ax.set_ylim(-0.02, 1.05)
        ax.legend(fontsize=7, frameon=False)
    axes[0].set_ylabel("mean of direct, applied, chained, inverse (no swap pairs)")
    fig.suptitle("Part 2: eight fact lessons written one after another (solid = with self-replay, dashed = without)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(HERE / "retention.png", dpi=130)
    plt.close(fig)


def summary(res):
    out = ["# Experiment 06 numbers (from results.json)", ""]
    blocks = [("part1", "fact", FACT_TESTS + ["chained_1step"], "first pass"),
              ("part1_fix", "fact", FACT_TESTS + ["chained_ns", "inverse_ns", "chained_1step"],
               "rerun with the same frozen settings, adding the tests without swap pairs"),
              ("part1", "rule", RULE_TESTS, "")]
    for part, kind, tests, note in blocks:
        p1 = res.get(part, {})
        seeds = seeds_of(p1)
        if not seeds:
            continue
        out += [f"## Part 1, {kind} lesson, {note} (`{part}`; mean over seeds {', '.join(seeds)}; per seed in brackets)", "",
                "| | " + " | ".join(tests) + " | unrelated | neutral KL | total change |",
                "|---" * (len(tests) + 4) + "|"]
        for g in ["floor"] + METHODS + ["ceiling"]:
            cells = []
            for t in tests:
                vals = [p1[s][kind][g][t] for s in seeds if g in p1[s].get(kind, {}) and t in p1[s][kind][g]]
                cells.append(f"{mean(vals):.2f} ({' '.join(f'{v:.2f}' for v in vals)})" if vals else "")
            extra = []
            for k, f in (("unrelated", "{:.2f}"), ("neutral_kl", "{:.3f}"), ("change_total", "{:.4f}")):
                vals = [p1[s][kind][g][k] for s in seeds if g in p1[s].get(kind, {}) and k in p1[s][kind][g]]
                extra.append(f.format(mean(vals)) if vals else "")
            out.append(f"| {g} | " + " | ".join(cells) + " | " + " | ".join(extra) + " |")
        out.append("")
        if part == "part1":
            ts = [str(round(p1[s][kind]["teacher_seconds"])) for s in seeds if "teacher_seconds" in p1[s].get(kind, {})]
            ws = {m: [str(round(p1[s][kind][m]["write_seconds"])) for s in seeds if m in p1[s].get(kind, {})] for m in METHODS}
            out += [f"Seconds per write ({kind}): " + "; ".join(f"{m} {' '.join(v)}" for m, v in ws.items())
                    + f". Teacher pass: {' '.join(ts)}.", ""]
    a, b = res.get("part1", {}), res.get("part1_fix", {})
    same = [(s, m, t, a[s]["fact"][m][t], b[s]["fact"][m][t]) for s in b if s in a for m in METHODS
            if m in b[s].get("fact", {}) and m in a[s].get("fact", {}) for t in FACT_TESTS]
    if same:
        diff = [x for x in same if abs(x[3] - x[4]) > 1e-9]
        out += ["## Repeatability: first pass against the rerun, fact lesson", "",
                f"{len(same) - len(diff)} of {len(same)} scores identical. Differences (seed, method, test, first, rerun): "
                + ("; ".join(f"{s} {m} {t} {x:.2f}->{y:.2f}" for s, m, t, x, y in diff) or "none") + ".", ""]
    p2 = res.get("part2", {})
    if p2:
        out += ["## Part 2 (mean of the four tests; rows = after writing lesson k)", ""]
        for key in sorted(p2):
            for s, r in sorted(p2[key].items()):
                out.append(f"### {key}, seed {s}")
                for k, row in enumerate(r.get("matrix", [])):
                    out.append(f"- after lesson {k + 1}: " + " ".join(f"{four(x):.2f}" for x in row)
                               + "  (newest: " + ", ".join(f"{t} {row[-1].get(t, float('nan')):.2f}" for t in FOUR) + ")")
                if r.get("done"):
                    out.append(f"- end: unrelated {r['unrelated_end']:.2f}, neutral KL {r['neutral_kl_end']:.3f}, "
                               f"total change {r['change_total_end']:.4f}")
                out.append("")
    (HERE / "summary.md").write_text("\n".join(out), encoding="utf-8")


def main():
    res = json.loads((HERE / "results.json").read_text())
    if res.get("part1"):
        use_by_method(res)
        where(res)
    retention(res)
    summary(res)
    print("charts written")


if __name__ == "__main__":
    main()
