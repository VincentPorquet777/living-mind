# Experiment 05: active sleep — report

**Question.** With the same outside examples and the same amount of training, does a model learn more when it practises on problems it sets itself, when the world checks its answers, and when it chooses the problems it is least sure of?

**Setup.** This uses experiment 01's world, format and recipe: Qwen3-0.6B with a LoRA adapter, the 64-example `dovo` drip, batch 8 and lr 2e-4. Each seed first learns `zarn` and then `mip`, exactly as 01's arm A did. All six arms start from that adapter and train on `dovo` for exactly 600 steps, in 4 rounds of 150. Before each round, 256 fresh candidate inputs of 2–5 words are drawn, none from any test set. The candidates are the same for every arm.

- **P (passive):** every batch is 6 drip examples plus 2 replayed `zarn`/`mip` examples, as in 01.
- **D, R and S:** each batch is 3 drip, 1 replay and 4 from a practice pool. Each round adds 16 problems to the pool:
  - **D (dreaming):** 16 random candidates with the model's own answers, unchecked.
  - **R (checked at random):** the same 16 random candidates, with the correct working and answer from the world.
  - **S (checked by choice):** the 16 candidates whose greedy answer the model is least sure of, measured as the lowest mean log-probability per token, corrected by the world.
- R and S each cost 64 world checks. As the second budget from the brief, **R64** and **S64** use 64 checks a round (256 in all).

The settings were frozen in `config.json` after the pilot on seed 59. Nothing was changed; the pilot only checked the plumbing and the timing. Main seeds: 50–54. All 30 runs are reported.

## Results (seeds 50–54, answer line, after 600 steps)

| arm | 2–3 words | 4–5 words (trained) | 6–7 words | 8–9 words | `mip` kept |
|---|---|---|---|---|---|
| before `dovo` | 20% | 0% | 2% | 0% | 95% |
| P passive | 8% | 80% | 0% | 0% | 98% |
| D dreaming | 7% | 66% | 0% | 0% | 88% |
| R checked at random | **98%** | **95%** | 0% | 0% | 89% |
| S checked by choice | **96%** | **96%** | 0% | 0% | 81% |
| R, 256 checks | 99% | 97% | 0% | 0% | 93% |
| S, 256 checks | 100% | 96% | 0% | 0% | 89% |

The working line scores within 2 points of the answer line everywhere, except D at 2–3 words (0%). `zarn` stays at 97–100% in every arm. Every per-seed number is in [summary.md](summary.md), and the chart is [by_arm.png](by_arm.png).

**How the scores grew** (4–5 words, mean after rounds 1 to 4):
- P: 68 → 75 → 76 → 80%.
- R: 65 → 88 → 89 → 95%.
- S: 59 → 78 → 84 → 96%.

At 2–3 words, S was ahead early (66% against 40% for R after round 1; 88% against 79% after round 2). It was level by the end.

**What S chose** ([choices.png](choices.png)):
- **Round 1:** before any `dovo` training, 52% of its picks were 2-word problems (13 of 16 on two seeds). The candidates are about 25% of each length.
- **Rounds 2–4:** it moved to 4–5-word problems.
- **Its picks were wrong much more often than the rest:** 83% against 34% in round 2, 66% against 13% in round 3, and 44% against 12% in round 4 (mean of 5 seeds).

**What D fed itself:** 98% of its unchecked answers were wrong in round 1, and 55–66% in rounds 2–4. No pool item broke the rule of at most 5 words per line.

## Reading, as the brief asked

- **S beats R? No, at this scale they come out level:** 96% against 95% at 4–5 words and 96% against 98% at 2–3. With 256 checks it is 96% against 97% and 100% against 99%. The model did find its own weak spots: what it chose was wrong 2 to 5 times as often as the rest, and its first picks were the short problems that separate "start at the end" from "start at position five". Early on, that bought it faster progress on short inputs. By 600 steps, random checks had caught up.
- **R beats P:** 95% against 80% at 4–5 words, and 98% against 8% at 2–3. Most of this is the value of 64 extra correct examples at lengths the drip never shows (experiment 02 measured the value of more data). The jump at 2–3 words is the brief's own point: the drip's 4–5-word examples taught P "start at position five" (8% at 2–3 words, worse than the 20% before any training). A few checked short examples fixed that in every seed.
- **D is worse than P:** 66% against 80% at 4–5 words, with a lower and wider spread (47–92%). Its pool was mostly its own wrong answers. Practising on unchecked output drifts: sleep needs a referee.
- **Nothing moves at 6–7 or 8–9 words in any arm:** 0% for every arm and seed. Short self-set problems fixed the rule *below* the trained lengths, not above them. Practising on 2–5 words did not make the model find "start at the end" in a way that carries to 6 words. Experiment 03 reached 6–7 words another way, by writing the working with position numbers.

**Why S did not beat R (likely, not measured):** 16 correct examples a round are enough to fix this one rule whichever 16 they are. Random candidates contain about 25% short problems, so R saw about 4 per round and that was enough. A harder skill, or fewer checks, would be needed to separate choosing from chance.

## Other observations

- **`mip` slipped in the practice arms:** to 81–93% at the end, against 98% for P. These arms replay 1 example per batch against P's 2, because half of each batch goes to practice. This is likely the cause.
- **Seed spread:** P at 4–5 words ranges from 66% to 96%, the same spread as 01's arm A (69–93%). Every checked arm is at 84% or above on every seed.

## Deviations from the brief

1. **8–9-word set:** experiment 03 built this set for its own seeds. Here it is generated with 03's recipe for seeds 50–54.
2. **Choices the brief left open** (listed in `config.json`):
   - D and R share the same random 16 per round;
   - confidence includes the end token;
   - D trains on its output up to its answer line;
   - candidates exclude every test set of every skill;
   - each arm gets a fresh optimiser at the start of `dovo`;
   - the drip-and-replay half of a batch keeps 01's 3:1 ratio.
3. **The second budget (64 checks a round) was run** on the same seeds, since there was time.
4. **Hardware:** the run used the local RTX 3080. The pilot took 16 minutes and the main run 82 minutes, with no rental.

## First reading

Five seeds is a first reading, not proof. Being checked by the world is what helped: checked practice took 2–3-word accuracy from 8% to about 97% and trained-length accuracy from 80% to about 95%. Unchecked dreaming hurt (66%). Choosing the least-sure problems found real weak spots and learned short inputs faster at first, but ended level with random checks. No kind of sleep moved the model past the lengths it practised: 6–9 words stayed at 0%.
