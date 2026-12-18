# Living Mind: brief for experiment 03 (a rule, not a length)

These follow experiment 01 (`experiments/01-sleep-time`) in the public `living-mind` repo. Read its `README.md`, `REPORT.md`, `config.json` and `run.py` first. Reuse its world, its data format, its scoring and its three arms (A in order, B cold, C unrelated warm-up) unless a brief below says otherwise.

Set up each experiment as its own folder, copy what you need from 01 and leave 01 untouched. Save this file's relevant half as `BRIEF.md` in each folder. Add a row to the experiments table on the front page when each one finishes, then commit and push. The repo is public: commit no model weights, no virtual environment and nothing containing keys or personal paths.

Run 02 first, then start 03 without waiting to be asked.

## Experiment 03: a rule, not a length (`experiments/03-rule-not-lengths`)

### Why

In experiment 01 every arm scored 0% on `dovo` at 6–7 words. The model learned a procedure tied to the 4–5-word lengths it practised. The raw results show where: `mip` (which adds the reversal) also scored 0% on longer sequences, while `zarn` scored 39–80%. So the reversal step is what became tied to length.

Vincent's design says sleep should end when the model has the rule, and a rule works at lengths it has never seen. This experiment has a goal instead of a fixed procedure.

### The goal

Find a way of teaching and sleeping under which the in-order model (arm A) learns `dovo` as a rule:

- at least 80% on fresh `dovo` sequences at trained lengths, and
- at least 70% on `dovo` at 6–7 words, lengths that never appear in anything it trains or rehearses on.

Also report 8–9 words, with no target, to see how far it stretches.

### How to work: explore freely, then confirm once

You may try as many approaches as the budget allows. To keep a result found by repeated trying honest, exploring and confirming are kept apart.

1. Explore on development seeds 10–14 only. Change whatever is on the allowed list. Use fewer seeds while searching if it saves time.
2. Log every attempt in `ATTEMPTS.md` as you go: what you changed, why you expected it to help, and the development result. Include every failure. Do not tidy the log afterwards.
3. Freeze the best recipe in `config.json`.
4. Confirm once on seeds 20–24, which must not be touched before this point. Run arms A, B and C with the frozen recipe. The goal is met if arm A reaches both targets in at least four of the five confirmation seeds.
5. If confirmation fails, report it as failed. You may run one more round of exploring, then confirm on seeds 30–34 and label it round 2. No third round.
6. Ablate the winner. On development seeds, remove the one change that mattered most and show the result drops. Report what made the difference.

Budget: 12 attempts or 3 hours of wall-clock time for exploring, whichever comes first. Then freeze the best attempt and confirm it, even if it has not reached the targets in development. Not reaching the goal is a valid result and must be reported plainly. Extending a learned procedure to longer inputs is a known weak spot of this kind of model.

### What you may change

- What is in the drip. The mix of sequence lengths within a training range of 2–5 words; the order of examples. Keep at most 64 outside examples per layer.
- Smaller bricks. Teach an extra layer first, for example reversal alone, so each layer adds one small step. Up to 64 examples for each extra layer.
- How the working is written. For example more intermediate lines, or marking positions, as long as the model writes all of it and the final `answer:` line is scored the same way as before.
- The sleep procedure. Rehearsing only what it currently gets wrong; rehearsing on practice problems the model makes up for itself; replay proportion; the wake rule.
- Checking against the world. Self-made practice problems may be checked against the script, which stands in for reality. Count how many checks are used and report that count as a cost alongside the 64 outside examples.
- The adapter and optimiser: rank, learning rate, which layers.
- The model, up to what trains on the 10 GB card. If you change it, say so and run the experiment 01 baseline recipe on the new model as well, so the comparison is fair.

### What you may not change

- No sequence of 6 words or more may appear in any drip, replay or self-made practice, as input or output. This is the point of the test.
- The tests, their sizes and the exact-match scoring stay as in experiment 01. Do not regenerate a test set after seeing results.
- The model must do the work itself: no tools, no code executing the operations on its behalf at test time.
- No confirmation seed may be used before the freeze.
- Report every seed. Drop nothing.

### What to hand back

- `ATTEMPTS.md`, `config.json`, code, `results.json`, logs.
- Charts: development accuracy at trained and long lengths for each attempt in order; confirmation results by arm.
- `REPORT.md`, one page: whether the goal was met at confirmation, the recipe, what made the difference according to the ablation, how arms B and C did under the same recipe, the 8–9-word result, the cost in outside examples and world checks, and every deviation.

How to read it, to be stated in the report as it falls out:

- A meets both targets and B and C do not: the right bricks plus this recipe give a rule. This is the result hoped for.
- A, B and C all meet the long-length target: the recipe produces the rule by itself and the bricks were not needed for it. Say so.
- A meets the trained-length target only: still a length-bound procedure. Report the best long-length score reached and what moved it most.

Keep the standing rules from the front page: a small number of seeds is a first reading, never proof.
