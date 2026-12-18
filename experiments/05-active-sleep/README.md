# Experiment 05: active sleep

Part of [Living Mind](../../README.md).

In experiments 01 to 03, sleep only repeated the examples the model was given. Here the model practises on problems it sets itself. It either keeps its own answers unchecked (D), has the world check 16 random ones a round (R), or has the world check the 16 it is least sure of (S). The same drip and the same 600 steps go to every arm, and passive sleep (P) is the baseline.

**Result (Qwen3-0.6B, seeds 50–54), a first reading:**
- **Checking helped.** With checked practice, 2–3-word inputs went from 8% (P) to about 97%, and the trained 4–5 words from 80% to about 95%.
- **Dreaming hurt.** Unchecked practice dropped to 66%, because most of its own answers were wrong.
- **Choosing did not beat chance.** The model found its real weak spots: its picks were wrong 2–5× as often as the rest, and its first picks were the short problems. That made it learn short inputs faster at first, but by the end it was level with random checks (96% against 95%).
- **Longer inputs did not move.** No arm moved at 6–9 words (0% everywhere).

- [REPORT.md](REPORT.md): one-page report, with deviations from the brief
- [BRIEF.md](BRIEF.md): the brief it was run against
- [config.json](config.json): the frozen settings and the choices the brief left open
- [by_arm.png](by_arm.png), [choices.png](choices.png): charts
- [summary.md](summary.md), [results.json](results.json): every number, per seed and per round, including what S chose and D's own answers
- `pilot.log` (seed 59), `main.log` (seeds 50–54): the full logs

## Reproduce

Needs a CUDA GPU with about 5 GB free. It was run on an RTX 3080 at about 16 minutes per seed for all six arms.

```
cd experiments/05-active-sleep
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
python run.py pilot             # seed 59, all six arms
python run.py main              # seeds 50-54, arms P D R S R64 S64 (uses config.json)
python run.py plots             # by_arm.png, choices.png, summary.md
```

`sleeplib.py` is an unchanged copy of experiment 01's `run.py`, and `world01.json` an unchanged copy of 01's frozen config. `run.py` imports both, so the world, the format and the `zarn` → `mip` recipe are exactly 01's.

## Licence

MIT. See [LICENSE](../../LICENSE).
