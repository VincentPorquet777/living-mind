# Living Mind: brief for experiment 02 (the exchange rate)

These follow experiment 01 (`experiments/01-sleep-time`) in the public `living-mind` repo. Read its `README.md`, `REPORT.md`, `config.json` and `run.py` first. Reuse its world, its data format, its scoring and its three arms (A in order, B cold, C unrelated warm-up) unless a brief below says otherwise.

Set up each experiment as its own folder, copy what you need from 01 and leave 01 untouched. Save this file's relevant half as `BRIEF.md` in each folder. Add a row to the experiments table on the front page when each one finishes, then commit and push. The repo is public: commit no model weights, no virtual environment and nothing containing keys or personal paths.

Run 02 first, then start 03 without waiting to be asked.

## Experiment 02: the exchange rate (`experiments/02-exchange-rate`)

### Why

In experiment 01, a model that learned the two earlier layers first then learned `dovo` from 64 examples (69–93% on fresh sequences). A cold model given the same 64 examples memorised them and scored 0–2%. Vincent's claim is that this kind of learning needs far less data. This experiment puts a number on it: how many examples does the cold model need before it matches the in-order one?

### What to run

This is a measurement. Nothing is tuned and nothing is retried.

- Use experiment 01's frozen settings exactly, changing only the number of `dovo` drip examples in arm B.
- Arm B (cold) at 128, 256, 512, 1,024 and 2,048 drip examples. Three seeds each, using seeds 0, 1 and 2 so they line up with experiment 01.
- Raise the step cap to 4,000 for these runs so larger drips get a fair chance, and record that as the one deviation. Keep the same wake rule and patience rule.
- If 2,048 is still below the target, add 4,096 and 8,192 and stop there.

### What to report

- For each drip size: final `dovo` accuracy on fresh sequences at trained lengths, on the long test, training accuracy, steps, and resolved or set aside, for every seed.
- The exchange rate: the smallest drip size at which cold `dovo` reaches the median of arm A in experiment 01 (81%) on fresh sequences in at least two of three seeds. State it as "the prerequisites were worth about N times the data", where N is that size divided by 64. If no size reaches it, say so and give the best size reached.
- One chart: final accuracy against drip size for arm B, with arm A's 64-example range drawn as a band.
- Whether more data alone fixes the long test. This matters for experiment 03.

Expected time: under an hour.
