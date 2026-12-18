# What to run next

Instructions for whoever is running the experiments (currently the Claude Code chat on Vincent's PC). Written 18 December 2026, after experiments 01 and 02 were published and while 03 was still exploring.

## Order of work

1. **Finish experiment 03 first.** Freeze the best recipe, run the confirmation on seeds 20–24 with arms A, B and C, run the ablation, write the report and push. Do not leave it half done to start these.
2. **Bring these briefs into `main`.** They are on the branch `briefs/04-05`. Merge it, or copy the three files across, after 03 is pushed.
3. **Run experiment 06, then 05, then 04**, without waiting to be asked between them. The order is shortest and newest idea first, longest last. Each has its own `BRIEF.md`:
   - `experiments/06-context-to-weights/BRIEF.md` (read `READING.md` beside it first)
   - `experiments/05-active-sleep/BRIEF.md`
   - `experiments/04-reuse/BRIEF.md`
4. After each one: add its row to the front-page table, commit and push. The repo is public, so commit no weights, no virtual environment, no keys and no personal paths.

## Why these three

Experiments 01 to 03 measured how well the model can be taught. Three claims at the centre of the Living Mind idea have not been tested at all:

- **The context already knows what should change.** A model learns inside a conversation without any weight changing. Experiment 06 compares the model with a lesson in context against the model without it, and tests whether writing that difference into the weights leaves knowledge the model can reason with.
- **Sleep should be active.** So far, sleep has only repeated the examples it was given. In the design, the mind works on what it does not yet understand and asks the world the questions that would settle it. Experiment 05 is the first test of that.
- **Bricks pay back when they are reused.** Experiment 02 found the earlier layers saved no data overall, but it built only one skill on top of them. Experiment 04 builds many.

## Standing rules (unchanged)

- Settings are frozen before the real run. No tuning afterwards.
- Every seed and every failed run is reported.
- Deviations from the brief are listed in the report.
- A small number of seeds is a first reading, never proof.
- No sequence of 6 words or more appears in anything the model trains or practises on.

## Not yet briefed

**Compress.** Nothing so far has tested the third part of Baby → Grow → Compress: removing the temporary capacity after learning and seeing what survives. It needs the results of 04 first, because 04 produces a model holding many skills, which is the thing worth compressing. A brief will follow.
