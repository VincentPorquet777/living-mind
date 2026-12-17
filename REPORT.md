# Living Mind sleep-time experiment: first reading (5 seeds, 17 Dec 2026)

**Question.** Does learning the two prerequisites first (`zarn`, then `mip`) make the third layer, `dovo`, cheaper to learn than learning it cold?

**Answer (first reading only, 5 seeds).** The prerequisites did not make `dovo` *cheaper*; they made it *learnable at all*.
- **Arm A (prerequisites first):** reached 69–93% on fresh `dovo` sequences in all 5 seeds.
- **Arm B (cold) and arm C (unrelated warm-up):** never passed 6% in any seed. Both memorised their 64 training examples perfectly and stopped there.

The brief counts "A learns `dovo`, B is set aside without learning it" as the predicted effect in its strong form. That is what happened, but **only at the trained lengths**: no arm handles 6–7-word sequences.

## Settings (frozen in `config.json` after the pilot)
- **Model and adapter:** Qwen/Qwen3-0.6B with a LoRA adapter (rank 16, alpha 32) on q, k, v, o, gate, up and down.
- **Training:** learning rate 2e-4, batch size 8, 25% replay of earlier layers.
- **Checks and stopping:** a wake check every 20 steps; wake at ≥90% on two checks in a row; set aside after 15 checks with no gain or 1,500 steps.
- **World:** 12 colour words, trained on sequences of 4–5 words, long test at 6–7 words.
- **Data per layer:** 64 drip examples, 32 wake-check, 128 final test and 64 long test.
- **Seeds and hardware:** seeds 0–4, the same for every arm. RTX 3080. The full run took 38 minutes.
- **Base model, no adapter:** 0% on all six final tests (`zarn`, `mip` and `dovo`, each at trained and long lengths), so the world is unseen.

## The numbers (`dovo` sleep, every seed)

| Arm | Seed | Outcome | Steps | New examples | Best wake | Training acc | Final `dovo` | Long test | Before `dovo` |
|---|---|---|---|---|---|---|---|---|---|
| A | 0 | **woke** | 280 | 1,680 | 94% | 100% | **93%** | 0% | zarn 100, mip 95 |
| A | 1 | set aside | 660 | 3,960 | 88% | 100% | **86%** | 0% | zarn 97, mip 98 |
| A | 2 | set aside | 720 | 4,320 | 78% | 100% | **69%** | 0% | zarn 96, mip 89 |
| A | 3 | set aside | 500 | 3,000 | 75% | 100% | **81%** | 0% | zarn 100, mip 93 |
| A | 4 | set aside | 1,300 | 7,800 | 88% | 100% | **73%** | 0% | zarn 100, mip 98 |
| B | 0–4 | all set aside | 320–420 | 2,560–3,360 | 0–6% | 100% | 0–2% | 0% | none |
| C | 0–4 | all set aside | 400–520 | 2,400–3,120 | 3% | 100% | 0–2% | 0% | kesh 99–100, lub 99–100 |

Every row of B and C, and every check, is in `results.json` and `summary.md`. "Before `dovo`" is accuracy on the earlier layers just before the `dovo` sleep. In arm A, the scores on the `mip:` working line and the `answer:` line match almost exactly (for example, 0.93 and 0.93), so when A makes a mistake it is in the borrowed step, not in the new "move the first word to the end" step.

## Plain reading
- **The predicted effect, in its strong form, at trained lengths (measured).** A climbs past 50% within 60–160 steps of the `dovo` sleep. B and C stay near zero, with training accuracy at 100%. That is pure memorisation.
- **"Sleep time" alone is misleading here.** B and C show *fewer* steps only because the patience rule stopped them for making no progress. The third panel of `sleep_time.png` (best accuracy) is the real comparison.
- **Only one of A's five seeds formally woke.** The other four plateaued at 75–88%, just under the 90% bar. So the brief's ideal reading, "A much shorter than both B and C", is shown as "A learns and the others don't", not as a step-count saving.
- **The unrelated warm-up did not help, and probably hurt (likely).** C's surprise loss before `dovo` was 7.6–9.1, against 4.6–4.8 for B. Its `kesh` habit makes wrong guesses with confidence.
- **Earlier layers were kept (measured).** Before the `dovo` sleep, A was at zarn 96–100% and mip 89–98%. After it, A was at zarn 100% and mip 97–100%. Forgetting is not an issue.
- **No length transfer (measured).** On 6–7-word inputs, every arm scores 0% on `dovo` and `mip`; `zarn` scores 39–80%. The model drops a word, writing at most the 5 it was trained on. By the brief's last rule, A learned a rule for the lengths it practised, not a general one.
- **This is a first reading:** 5 seeds, one small model, one invented world. Don't claim more than that.

## Deviations from the brief
1. **Harder world, as the pilot rule asks.** With 8 words, `zarn` woke in 40 steps. With 12 words (adding purple, orange, brown and silver, each checked as a single token) and sequences one word longer (4–5 trained, 6–7 long), it woke at 60. That is at the floor, below the rough 100–800 range. I stopped there because cold `dovo` was already unlearnable, and a harder world risked "no arm learns" (inconclusive). Pilot seed 999 is not reused.
2. **Base-model check.** It was first run on the 8-word world, then repeated on the frozen 12-word world. Both gave 0%.
3. **Training details the brief left open:**
   - A fresh AdamW optimizer for each sleep (the adapter carries over) and a single end-of-text token after each answer.
   - bf16 autocast over fp32 weights, and LoRA alpha 32 with no dropout.
   - The `kesh` mapping was made to disagree with `zarn` on every word.
4. **Hub kernels switched off.** Transformers 5.27 tries to load optional "hub kernels", which need Triton, and Triton isn't available on Windows. I switched them off (`USE_HUB_KERNELS=0`). This doesn't change the maths.

## Files
- **Results:** `results.json` (everything, including the pilot and base check) and `summary.md` (the full per-seed table).
- **Plots:** `sleep_time.png` and `wake_curves.png`.
- **Code and environment:** `run.py`, `report.py`, `config.json` and `requirements.txt` (torch 2.11.0+cu128, transformers 5.27.1, peft 0.22.0).
- **Logs:** `pilot.log`, `pilot2.log`, `quick.log` and `full.log`.
