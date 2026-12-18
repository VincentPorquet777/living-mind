# Experiment 06: writing context into weights (first reading, 5 seeds + 1 seed for Part 2)

**Question.** A model with a new lesson in its context can use it. Of four ways to write the same lesson into the weights, which leaves the model able to reason with it once the lesson is gone? Where in the network does each put the change? And what happens when eight lessons are written one after another?

**Model and lessons.** Qwen3-4B (bf16, frozen), text completion. A fact lesson is a table of 8 invented pairings ("snib of black is teal ..."). A rule lesson is a procedure with three worked examples ("To mip a list, zarn each word..."). Each seed has its own names and pairings. The teacher is the same model with the lesson in context. Its answers and internal activity on 256 probe questions (direct and applied forms only) are the only targets.

**The four ways (all on the same probes):**
- **T:** train on the teacher's answers as text.
- **O:** match the teacher's next-token probabilities (top 64).
- **A:** match the teacher's internal states at every layer, plus a small O term (weight 0.015).

T, O and A use LoRA rank 16 on every MLP, 200 steps, learning rate 2e-4.

- **L:** no gradient descent. Layer by layer from the bottom, a ridge-regression change to each MLP's output matrix makes that layer's output on the probes match the teacher's. Ridge strength 0.1 was chosen on the pilot seed. The change is cut to rank 64.

## Part 1: one lesson, seeds 60–64 ([use_by_method.png](use_by_method.png), [summary.md](summary.md))

![use by method](use_by_method.png)

| fact lesson, mean of 5 seeds (rerun pass) | direct | applied | chained (steps written) | inverse, no swap pairs | chained in one step | unrelated kept | drift on neutral text (KL) |
|---|---|---|---|---|---|---|---|
| bare model (floor) | 0% | 0% | 5% | 3% | 20% | 100% | – |
| T text | 100% | 76% | 7% | 0% | 0% | 98% | 0.091 |
| O outputs | 100% | 72% | 78% | 0% | 0% | 97% | 0.045 |
| A internal states | 100% | 71% | 82% | 3% | 0% | 99% | 0.046 |
| L local, one step | 100% | 76% | 93% | 0% | 3% | 91% | 0.283 |
| lesson in context (ceiling) | 100% | 76% | 100% | 78% | 10% | – | – |

- **Every method recalls the fact perfectly and uses it inside a task as well as the model does in context** (applied 71–76% against a 76% ceiling).
- **Chaining separates them.** Asked "snib of the snib of black:", the model has to write two lookups. O, A and L do this on most seeds (78–93%; A scored 85% in the first pass). T almost never does (7%), even though T's direct recall is perfect. This holds on the words outside swap pairs too: T 13%, O 77%, A 83%, L 100%.
- **No method can read the fact backwards.** On words outside swap pairs, every method scores 0–3%, against 78% with the lesson in context. Nobody chains in one step, but the model barely does that in context either (10%).
- **Damage is small for T, O and A** (unrelated 97–99%). L costs more: 91% unrelated and six times the drift on neutral text.

The **rule lesson** does not separate the methods. On fresh lists at the lengths shown, all four score 85–87%, the same as the ceiling (86%). On 6-word lists, all score 4–8%, and so does the ceiling (5%): the model cannot apply this rule to longer lists even with it in view. L's rule write is costly: unrelated 80%, drift 1.20, and its change at layer 16 is larger than the layer's own weights.

**Where the change went ([where.png](where.png)).** T, O and A spread their change almost evenly over all 36 layers, on both lessons. T and O lean slightly towards the top (layers 25–33), A slightly towards the bottom and top. No method puts noticeably more in the middle layers. L's fact change is the most uneven, with peaks at layers 2, 15, 24, 29 and 32. Its rule change puts 23% into one layer (16).

![where](where.png)

## Part 2: eight fact lessons in a row, seed 60 ([retention.png](retention.png))

The two methods that chained best in Part 1, A and L, each wrote 8 fact lessons into the same model, one after another. Each lesson has its own name and pairings. After each write, every lesson so far was tested. This was done once without revisiting and once with self-replay: 64 probes from each earlier lesson, whose targets are the current model's own answers before the write.

| after 8 lessons (mean of direct, applied, chained, inverse) | lesson 1 | lessons 2–7 | lesson 8, just written | unrelated kept | drift (KL) |
|---|---|---|---|---|---|
| A, no replay | 13% | 10–22% | 29% | 94% | 0.23 |
| A, self-replay | 49% | 16–26% | 26% | 99% | 0.15 |
| L, no replay | 6% | 0–9% | 9% | **0%** | 3.0 |
| L, self-replay | 10% | 0–9% | 0% | **2%** | 10.2 |

For comparison, one lesson written alone scored 62% (A) and 67% (L) on this measure.

- **Without replay, both collapse.** After the second write the first lesson falls from 62–67% to 16–23%. Each new lesson also goes in worse than the one before: the newest scores 45%, then 34%, 27% and so on for A. Its direct recall stays at 62–100%, but its applied and chained use fall to near 0.
- **Self-replay keeps what was already there, for A.** The first lesson, replayed in every later write, holds at 45–62% against 11–23% without replay. Damage is lower too (unrelated 99%). But replay cannot rescue a lesson that went in weakly: lessons 2–7 stay at about the level they reached on arrival, and new lessons still go in badly.
- **L breaks the model when stacked.** Eight one-step L changes, with or without replay, leave it answering 0–2% of the unrelated questions it got right before. Its drift on neutral text is 3.0 and 10.2, against 0.29 for one L lesson. Replay makes it worse. The reason was not measured; a guess is that each replayed write fits L's change to answers the model already gets wrong.

A likely reason new lessons go in badly (not measured): the teacher is the current, already-edited model with the new lesson in context. After earlier writes on the same colour words, its own in-context answers are probably worse, so the targets are worse. The in-context ceiling was not re-measured between writes.

![retention](retention.png)

## How to read it (the brief's readings)

- **"A or L beats T on chained and inverse at similar direct recall, and their change sits more in the middle layers":** only the first half, and only for chaining. A and L chain far better than T at the same 100% recall, but neither can invert, and their change is not concentrated in the middle layers. O chains almost as well as A, so most of the gain comes from matching the teacher's whole output distribution, not from its internal states.
- **"O does as well as A":** close. A 82–85% (two passes) against O 78% on chaining, inside the seed-to-seed spread (O scored 12% on one seed and 100% on three). Five seeds cannot separate them.
- **"Every method recalls and none can chain or invert":** true of inversion (0–3% against a 78% ceiling) and of one-step chaining. Not true of written-out chaining, where O, A and L come within 7–22 points of the ceiling.
- **"L comes close to A":** yes. A change computed locally, one layer at a time, without gradient descent through the network, matches or beats A on every fact test. It costs more damage, though, and on the rule lesson far more.
- **"The fact lesson changes few layers and the rule lesson many":** no. T, O and A spread both lessons across every layer. L does the opposite: it concentrates the rule change in one layer.
- **Part 2, "collapses without replay and holds with it":** half. Both methods collapse without replay. With self-replay, A holds the lesson it replays most at about half strength and keeps damage down. But it does not hold the rest, and new lessons still go in badly.
- **Part 2, "collapses either way":** true for L, which also destroys the model's general answers. Neither method gets near the single-lesson scores after eight writes.

## Deviations from the brief

1. **Model and card.** Qwen3-1.7B failed the ceiling check with every wording tried, so 4B was used. 4B does not fit the 10 GB RTX 3080 without spilling into system memory, so everything after the pilot ran on two rented 24 GB cards (RunPod): seeds 60–62 and the Part 2 A runs on an RTX 3090, seeds 63–64 and the Part 2 L runs on an RTX 3090 Ti.
2. **Ceiling below 85%.** In context, the 4B model scores 76% on applied, 78% on inverse (words outside swap pairs) and 10% on one-step chaining. Seven wording rounds ([formats.py](formats.py), `formats-*.log`) fixed the forms with the best in-context scores, and these were used for every run:
   - applied as a short story ("A blue cup was painted in its snib. Now the cup is");
   - chained with the steps written ("snib of the snib of black:");
   - inverse as "teal is the snib of".

   A fixed preamble showing these forms on a made-up "next" lesson opens every prompt, with or without the lesson. One-step chaining was kept as an extra test. The brief's rule says to simplify until the ceiling passes: 4–5-word lessons did not raise inverse, so the 8-word lessons were kept and the shortfall is reported here.
3. **Inverse test flaw, found after Part 1 began.** In some tables two words map to each other (a swap pair). For those, the inverse question is answered by a forward lookup, so every method got the same inverse score within a seed. The fact lesson was rerun on all five seeds with the same frozen settings, adding `inverse_ns` and `chained_ns`, which skip swap-pair words. Their scores are the ones shown above. The rerun reproduced the first pass exactly on 75 of 80 scores. All five differences are on seed 60, the only seed whose two passes ran on different cards (3090 first, then 3090 Ti). They are listed in [summary.md](summary.md). The tables and charts use the rerun for the fact lesson.
4. **Rule lesson tests.** "Longer lengths" is 6-word lists. The ceiling there is 5%, so this test cannot show a difference.
5. **H (Doc-to-LoRA)** was not attempted.
6. **L's form.** L changes only each MLP's output matrix (`down_proj`), fitted on at most 4096 token positions per layer and cut to rank 64. T, O and A change all three MLP matrices. "Size of change" is the change's norm divided by the norm of all of that layer's linear weights.
7. **Budget.** About 4.9 card-hours after the pilot, run in about 2.5 hours on two cards. The rental cost $1.48 in all. That is over the 4-hour budget counted in card-hours and within it counted in wall-clock time. No cuts were made: 5 seeds, 8 Part 2 lessons. Part 2 used one seed (60), because the brief sets no seed count for it.
8. **Bookkeeping.** A pilot run saved its partial results over `results.json`, which erased the local ceiling-check entries. Those numbers are kept in `pilot-1.log` and in this report's notes. No scored number was lost.

Five seeds on one small model, and one seed for Part 2, is a first reading, not proof.
