# Experiment 04: do bricks pay back when they are reused?

**Question.** Experiment 01 showed that teaching `zarn` then `mip` first makes `dovo` (mip, then move the first word to the end) learnable. Here 12 skills all use the same two bricks. Does a model that learned the bricks first (A) pay fewer outside examples per new skill than one learning each skill cold (B)? Does its cost keep falling, and when has it earned back the 128 examples the bricks took? Arm C learns the same skills in the same order with replay, but zarn and mip are never taught on their own.

**Setup.** This uses 01's world, format, model (Qwen3-0.6B + LoRA) and sleep recipe. `sleeplib.py` and `world01.json` are unchanged copies of 01's files.

- **Skills:** 12 skills = 6 final steps × 2 bricks, each with an invented name.
- **Format:** `<name>: words`, then a working line (`zarn: …` or `mip: …`), then `answer: …`.
- **Cost of a skill:** try drip sizes 8, 16, 32, 64 and 128 in that order, each as one sleep from the same saved state. A sleep has at least 300 steps and at most 1,500, and wakes after two checks in a row at 90% or more.
  - A try succeeds at ≥ 80% on 128 fresh sequences.
  - The cost is the first size that succeeds; that try is carried forward.
- **Arms:**
  - A and C replay 25% from everything learned before.
  - B starts every skill on a fresh adapter.
- **Seeds:** 40, 41 and 42, each with its own mapping, sequences and skill order (A and C share the order).

## Result (3 seeds, 36 skills per arm)

| arm | median cost per skill | mean cost | failed at 128 | outside examples for all 12 (incl. bricks) |
|---|---|---|---|---|
| A bricks first | **16** | 21 | 0 | 392 / 360 / 376 |
| B cold | **128** | 98 | 2 | 1,152 / 1,216 / 1,152 |
| C no bricks taught | **16** | 31 | 0 | 392 / 344 / 384 |

![cost by position](cost_by_position.png)
![cumulative](cumulative.png)

1. **Reuse pays a lot. Most of it comes from learning skills in sequence, not from teaching the bricks.**
   - Cold, a skill costs 64–128 examples every time. B's mip skills cost 128 every time (two of them failed even at 128).
   - A's first two skills cost 32–64. After that most cost 8–16, with no further steady fall from position 4 to 12.
   - C starts like B (mean 107 and 96 at positions 1–2) and drops to 8–16 from about the 4th skill.
2. **Break-even against B: after the 2nd or 3rd skill.** A's 128 brick examples plus its skill costs fall below B's running total by skill 3 (seed 42: skill 2). After 12 skills A has used about a third of B's examples.
3. **A against C: a draw.** Teaching the bricks made the first skill on each brick cheaper (mean 37 against 83 for C). But C learned the brick from inside its first skills, and its later skills cost about the same as A's (median 8 against 16). After 12 skills the totals are level: 376 against 373, mean of 3 seeds. The 128 brick examples bought nothing that sequence plus replay did not give for free by the end.
4. **What C did.**
   - C never learned zarn or mip as tasks of their own: 0–30% throughout, and 0–9% at the end.
   - It did learn to write the right working line. Before training on a new skill whose brick it had met in an earlier skill, its working line was already ≥ 80% correct in 14 of 30 cases (A: 15 of 30), and the answer line was ≈ 0%.
   - So what transfers is "write the brick's result in this format". The new final step is the only new thing, and it costs 8–16 examples.
5. **Kept at the end (fresh 128, answer line).**
   - A kept both bricks (zarn 98–100%, mip 94–99%).
   - Its skills fell from about 91% when learned to 58%, 77% and 82% (mean per seed). That is 3, 8 and 8 of 12 skills still at ≥ 80%.
   - C kept less: 71%, 64% and 64%, with 6, 5 and 5 of 12 still at ≥ 80%.
   - Replay at 25% from a pool that grows with every skill does not hold all of them. The worst losses were near-total (hask 11% in A seed 40, vimo 5% in C seed 42). Which skills sank was not measured against similarity to later skills.
6. **Working line against answer line.** When a skill was learned, the working line was 98–99% right in A and C and 91% in B. Answer lines were 91–92%. The final step, not the brick, is where the remaining errors sit.

**Reading.** On this toy world, bricks are reusable: a model that has met a brick, directly or inside earlier skills, learns a new skill on top of it from about an eighth of the cold cost. That's 8–16 examples instead of 64–128. It earns back its start-up cost within two or three skills.

Teaching the bricks separately was not what made the difference, though. Learning the skills one after another with replay got to the same place by skill 4 and the same total by skill 12. The bricks mainly help the first skill that uses each one, and they are the only setup that can still run zarn and mip on their own. This is three seeds, a first reading: per-skill costs swing by a factor of 2–4 between seeds and positions.

## Deviations and choices the brief left open

- **Hardware.** The pilot (seed 49) ran on the local RTX 3080. The main run moved to RunPod RTX 5090s at Vincent's instruction, 5 runs at a time, $2.41 in all.
  - Two RTX 4090 pods landed on a host whose GPU could not start CUDA; they were ended within minutes.
  - The first 5090's GPU failed after 60 minutes. Arm C had finished all three seeds. B seeds 40 and 41 had finished 5 skills each, and the A runs crashed on start.
  - On a second 5090, B resumed after its last finished skill. This is exact, because each B skill starts from a fresh adapter. Every A run started from scratch.
  - Results are cost counts, so hardware changes only numerical noise, not the measure. All logs are kept: `logs/pod1/` for the first pod and `logs/` for the second.
- **First pilot attempt.** Three pilot arms were started at once with a 3.2 GB memory cap each and ran out of memory before training (`logs-failed/`). They were rerun one at a time (`pilot.log`).
- **No cuts.** The 6-hour estimate fitted with parallel runs, so all 3 arms × 3 seeds × 12 skills ran.
- **12 skills, not 20.** The four optional final steps were not added: extra rented GPU time was not worth it for a first reading.
- **Bricks** use exactly 01's recipe (64 examples each, no minimum steps, 1,500-step cap). The 300-step minimum applies to skills only.
- **Lengths.** Skills train on 4–5 words. The one skill that grows the sequence (repeat the first word) trains on 4 words only, so no trained line has 6 or more colour words. A guard checks every training batch.
- **Replay pool:** A and C replay from the bricks' 64 examples and each earlier skill's carried drip.
- **Fresh state for each sleep:**
  - Every sleep starts a fresh AdamW.
  - Every try at a skill restores the adapter saved before that skill.
  - B's fresh adapter is the same seeded initialisation each time.
- **Cost counting.** Cost is the size of the successful try. In the running total, each skill adds the drip carried forward, and a skill that failed at 128 adds 128. A starts at 128 for its bricks.
- **Names:** pelk, vimo, tursa, gonif, hask, brelo (zarn), and dovo, sefin, kluma, rufen, jopa, nidel (mip). dovo is 01's dovo. Names checked against every word in the world.
- **Speed only:** checks before step 280 are skipped (they cannot end a sleep).
