# Experiment 03: a rule, not a length (first reading, 10 confirmation seeds)

**Question.** In experiment 01, every arm scored 0% on `dovo` at 6–7 words: the model learned a procedure tied to the 4–5-word lengths it practised. Can a change in teaching or sleeping make the in-order model (arm A) learn `dovo` as a rule? The targets: at least 80% at trained lengths and at least 70% at 6–7 words, which never appear in anything it trains on. The bar is both targets in at least 4 of 5 fresh seeds.

**Answer: round 1 failed, round 2 met the goal, with the same frozen recipe.**
- **Round 1 (seeds 20–24):** arm A reached 70% at 6–7 words on only 2 of 5 seeds (67, 91, 66, 39, 89%).
- **Round 2 (seeds 30–34):** A reached it on all 5 (84, 97, 97, 91, 89%).
- **Trained lengths:** 98–100% on every seed.

By the brief's rules, round 2 is the result: **goal met in round 2.** Since the recipe never changed, the fair summary is that arm A passes on **7 of 10 fresh seeds**, averaging 81% at 6–7 words, up from 0% in experiments 01 and 02. Arms B (cold) and C (unrelated warm-up) do about as well: 7 of 10 and 9 of 10. **What did it is the way the working is written, not the bricks learned first.**

![confirmation](confirmation.png)

## The recipe (frozen in [config.json](config.json))

Three changes from experiment 01, all on the training side:

1. **Numbered working.** The model first copies the input with a number on each word (`pos: 28 purple 29 red ...`, starting from a random number from 1 to 60, drawn fresh each time). Each later line keeps each word's number, so reversing and rotating become look-ups by number.
2. **Drips of 2–5 words** instead of 4–5, still 64 examples per layer.
3. **A minimum sleep of 600 training steps.** Before this change, the numbered `dovo` sleep woke after 20 steps and barely practised.

Tests, exact-match scoring of the `answer:` line, the model (Qwen3-0.6B), the adapter (LoRA, rank 16), the learning rate, the replay share and the wake rule are all as in experiment 01.

## How it was found ([ATTEMPTS.md](ATTEMPTS.md), [attempts.png](attempts.png))

![attempts](attempts.png)

Five attempts in the 3-hour budget, on development seeds 10–14:

- **a01**, 01's recipe: 0% at 6–7 words.
- **a02**, 2–5-word drips alone: still 0%, and worse at trained lengths.
- **a03**, numbered working: 80% and 53% at 6–7 words (2 seeds), but the sleep ended after 20 steps.
- **a04** and **a05**, a minimum sleep of 300 and 600 steps: averages of 82% and 88% at 6–7 words over all five development seeds. a05 was frozen.

On fresh seeds, a05's arm A averaged 70% in round 1 and 92% in round 2. The recipe was chosen for scoring best on the development seeds, so development scores overstate it a little. The two rounds show how far one recipe can swing between seed sets.

## What made the difference: the ablation

The frozen recipe without the numbered working (2–5-word drips and long sleeps kept), on development seeds 10–14: **0% at 6–7 words on all five seeds**, against 70–100% with it. Trained-length accuracy also fell, to 41–70%. The numbered working carries the whole effect. The other two changes help only on top of it.

## Arms B and C, and the 8–9-word test

| arm (64 outside examples per layer) | trained lengths | 6–7 words, round 1 (seeds 20–24) | 6–7 words, round 2 (seeds 30–34) | passes both, of 10 | 6–7 mean | 8–9 mean |
|---|---|---|---|---|---|---|
| A in order (`zarn`, `mip`, `dovo`) | 98–100% | 67, 91, 66, 39, 89 | 84, 97, 97, 91, 89 | 7 | 81% | 38% |
| B cold (`dovo` only) | 95–100% | 88, 69, 70, 77, 78 | 78, 66, 86, 67, 83 | 7 | 76% | 31% |
| C unrelated warm-up (`kesh`, `lub`, `dovo`) | 98–100% | 86, 75, 78, 80, 80 | 88, 62, 83, 70, 92 | 9 | 79% | 35% |

The arms differ by a few points. The same arm differs by up to 58 points from seed to seed, so 10 seeds cannot rank them. At 8–9 words, with no target, the scores run from 3% to 59%. Accuracy falls with length, so what was learned stretches but is not yet a clean rule.

Where it breaks (measured from the wrong answers): almost always a plain copying slip on long inputs with repeated colours. The model drops one of two identical words, maps a word wrongly late in a line, or miscounts the reversal's numbers. The worst run (A, seed 23, 39%) counted down `8 7 6 4 5 3` instead of `8 7 6 5 4 3` on every 6-word input.

## How to read it (the brief's three readings)

The second reading fits best: **the recipe produces the stretch by itself, and the bricks were not needed for it.** Over 10 seeds, B and C reached the 6–7-word target about as often as A (7 and 9 times, against A's 7). It also fits the third reading in part: no arm extends cleanly to 8–9 words. This differs from experiment 01, where learning in order was what made `dovo` learnable at all with 64 examples. With numbered working, the cold model learns `dovo` from the same 64 examples.

## Cost

- **Outside examples:** 64 per layer, as in 01 (A and C: 192 across three layers; B: 64).
- **World checks:** 0. Self-made practice checked against the script was never used in the frozen recipe.
- **Compute:** about 2 minutes of training and checks per sleep, about 11 minutes per three-layer run on an RTX 3080 (10 GB). Round-1 exploring took 153 minutes, round-2 exploring 26, the ablation 34, and the two confirmations 137 and 138.

## Deviations and notes

- **`lub` limited to 4-word inputs.** Its output is one word longer, and no line may hold 6 colour words.
- **A new 8–9-word test** of 64 sequences, made once from its own random stream before any training. The 4–5 and 6–7 tests are experiment 01's own; 1,344 examples were checked identical before the runs.
- **A guard** refuses any training line with 6 or more colour words. It ran on every batch and never triggered.
- **Screening on fewer seeds.** Attempts a01–a03 were screened on seeds 10 and 11; a05 first ran on 13 and 14. a04 and a05 were then run on all five development seeds before the freeze.
- **The model picks its own starting number at test time.** Only the `answer:` line is scored, exactly as in 01. The generation budget is larger, to fit the longer working.
- **Memory fix.** Answers are generated in batches of 16 instead of 64, after one run spilled out of GPU memory. The a03 seed-11 run was stopped and rerun; results are not affected.
- **Speed-only option.** With the minimum sleep, wake checks before step 580 are skipped. They could neither end the sleep nor count towards patience.

## Round 2

The brief allows one more round of exploring after a failed confirmation, then a confirmation on seeds 30–34. Round 2 tried one change, a06: a line of position numbers counting down before each reversal, aimed at the miscount above. It did not beat the frozen recipe on seeds 13 and 14: 83% and 67% at 6–7 words, against 70% and 91%. The countdown was now right, but the model often counted past the first word's number. With the seed spread this large, two screening seeds could not show a smaller gain, so exploring stopped after that one attempt. `config.json` was left as frozen. The round-2 confirmation therefore ran the **same recipe** on seeds 30–34, and the goal was met there (5 of 5).

Ten seeds per arm is still a first reading, not proof.
