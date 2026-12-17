# Experiment 02: the exchange rate (first reading, 3 seeds)

**Question.** In experiment 01, the model that first learned `zarn` and `mip` then learned `dovo` from 64 examples (69–93% on fresh sequences). A cold model given the same 64 examples scored 0–2%. How many `dovo` examples does the cold model need to match the in-order one?

**Answer.** **128.** At 128 examples the cold model scored 74%, 88% and 94% (seeds 0, 1, 2). Two of the three seeds pass arm A's median of 81%. So, as the brief defines it, **the prerequisites were worth about 2 times the data** (128 / 64).

![exchange rate](exchange_rate.png)

## Every run (arm B, cold, `dovo` only)

| drip | seed | outcome | steps | best wake | train acc | final `dovo` (4–5 words) | final 6–7 words |
|---|---|---|---|---|---|---|---|
| 64 (exp. 01) | 0 / 1 / 2 | set aside / set aside / set aside | 380 / 320 / 420 | 0.03 / 0.00 / 0.06 | 1.00 / 1.00 / 1.00 | 0.00 / 0.02 / 0.02 | 0.00 / 0.00 / 0.00 |
| 128 | 0 / 1 / 2 | set aside / set aside / woke | 560 / 520 / 640 | 0.81 / 0.88 / 0.91 | 1.00 / 1.00 / 1.00 | **0.74 / 0.88 / 0.94** | 0.00 / 0.00 / 0.00 |
| 256 | 0 / 1 / 2 | woke / woke / woke | 240 / 240 / 180 | 1.00 / 1.00 / 0.97 | 1.00 / 1.00 / 0.99 | 1.00 / 0.98 / 0.96 | 0.00 / 0.00 / 0.00 |
| 512 | 0 / 1 / 2 | woke / woke / woke | 260 / 220 / 180 | 0.97 / 1.00 / 1.00 | 0.99 / 1.00 / 0.99 | 0.98 / 0.97 / 0.98 | 0.00 / 0.03 / 0.00 |
| 1,024 | 0 / 1 / 2 | woke / woke / woke | 200 / 140 / 200 | 1.00 / 0.97 / 1.00 | 1.00 / 0.94 / 0.98 | 0.99 / 0.97 / 0.98 | 0.03 / 0.00 / 0.00 |
| 2,048 | 0 / 1 / 2 | woke / woke / woke | 220 / 200 / 140 | 0.97 / 0.97 / 1.00 | 0.94 / 0.98 / 0.96 | 0.95 / 1.00 / 0.95 | 0.00 / 0.00 / 0.00 |

The 64-example row is experiment 01's arm B for the same seeds, not rerun. Full table: [summary.md](summary.md). Raw: [results.json](results.json). Log: [run.log](run.log).

## What it means

- **The jump is sharp.** At 64 examples the cold model memorised its drill (100% on it) and could not do a single fresh one. At 128 it mostly could. At 256 and above it beat the in-order model (95–100%) and woke quickly. Only 64 and 128 were measured, so the true crossover lies somewhere between them. "2 times" is an upper bound.
- **Count all the data and the picture changes.** Arm A also saw 64 `zarn` and 64 `mip` examples before `dovo`, which is 192 outside examples in all. The cold model matched it with 128. So on this task, learning the earlier layers first did not save data overall. It changed which data was needed: smaller pieces first, then less of the whole. This first reading does not support "far less data", only "about half as much of the new skill's own data".
- **More data alone does not fix longer inputs.** At every size up to 2,048, the cold model scored 0–3% on 6–7-word sequences. It fails exactly as the in-order model did in experiment 01: its `mip` line starts from the input's 5th word instead of its last, so one word is lost. Example (2,048 examples, seed 0): wanted `mip: brown green red white blue grey`, got `mip: green red white blue grey`. Thirty-two times more data at the same lengths still gives a procedure tied to those lengths. This is the starting point for experiment 03.

## Settings and deviations

- Experiment 01's frozen settings ([config.json](config.json)): Qwen3-0.6B with a LoRA adapter (rank 16), learning rate 2e-4, batch 8, the same wake rule (90% on 32 fresh sequences at two checks in a row, checked every 20 steps) and the same patience rule (15 checks without a new best).
- **Deviation 1 (from the brief):** the step cap was raised from 1,500 to 4,000. No run came near it: the longest took 640 steps.
- **Deviation 2 (how the extra data was made):** each drip starts with experiment 01's 64 examples. The extra examples are new 4–5-word sequences, drawn so that none appears in any of 01's sets for that seed. The wake check, the fresh test and the 6–7-word test are experiment 01's own, unchanged, and were checked against 01 before the run.
- Not needed: 4,096 and 8,192 (2,048 was already above target).
- Run time: 21.8 minutes on an RTX 3080 (10 GB), 17 December 2026.

Three seeds is a first reading, not proof.
