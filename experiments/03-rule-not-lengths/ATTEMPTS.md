# Experiment 03: attempt log

Written as the work happened. Each entry was written before its run (what and why), and its result was added after. Nothing has been removed or tidied.

Development seeds: 10–14. Attempts are screened on seeds 10 and 11 to save time, and the best is run on all five before freezing.
Targets for arm A: `dovo` at least 80% at trained lengths (4–5 words) and at least 70% at 6–7 words.
Budget: 12 attempts or 3 hours of exploring, whichever comes first.

What experiment 01 showed, before any attempt: on 6–7-word inputs the in-order model wrote a `mip` line that began at the input's **5th** word instead of its last. It then reversed correctly from there, and the rotation into the `answer:` line was right. So it had learned "start at word 5", the longest length it practised, instead of "start at the last word". Example (01, seed 0): input of 6 words, wanted `mip: brown green red white blue grey`, got `mip: green red white blue grey`.

Fixed before any attempt, in every recipe:
- `lub` (arm C) practises on 4-word inputs only. Its output is one word longer than its input, so 5-word inputs would produce 6-word outputs, which the brief forbids. Experiment 01 used 4–5.
- New 8–9-word test: 64 sequences per seed, made with its own fixed random stream. It was created with the code, before any result.
- Every training text passes a guard that refuses any line holding 6 or more colour words.

---

## a01 baseline: experiment 01's recipe

**Changed:** nothing (lengths 4–5, 01's working format, 01's sleep).
**Why:** a reference point on the development seeds. Expect about 80–90% at trained lengths and 0% at 6–7, as in 01.
**Result (seeds 10, 11):** `dovo` 87% and 74% at 4–5 words; **0% and 0% at 6–7**; 0% at 8–9. `mip` 99% at 4–5, 0% at 6–7. As expected: the length failure shows up on the development seeds too. Run time 8 minutes.

## a02 lengths 2–5

**Changed:** every drip and wake check uses lengths 2, 3, 4 and 5 (equal shares) instead of 4–5. The drips are still 64 examples per layer.
**Why:** with only 4–5, "count to word 5 from the front" and "start at the last word" fit the practice data almost equally well. With lengths 2–5, the last word sits at four different places, so counting from the front no longer works and starting from the end becomes the simpler rule. It may still be tied to lengths up to 5.
**Result (seeds 10, 11):** worse. `dovo` 37% and 70% at 4–5 words (`dovo` set aside both times); 0% and 0% at 6–7; 0% at 8–9. `mip` 97% and 90% at 4–5, 0% and 8% at 6–7. On long inputs the `mip` line still loses a word or repeats one (for example, 6-word input, got `mip: green gold black black red`). Half the drip is now 2–3-word sequences, so there is less practice at 4–5, and the rule still did not stretch. Lengths alone are not enough. Run time 7 minutes.

## a03 numbered working

**Changed:** lengths 2–5 (as a02), plus a new way of writing the working. The model first copies the input with a position number before each word (`pos: 25 silver 26 orange`), starting from a random number between 1 and 60 that changes each time an example is shown. Every later line keeps those numbers: `zarn` (each word mapped), `mip` (reversed), `dovo` (rotated), then the plain `answer:` line, scored exactly as before. The earlier layers use the same style, so each layer adds one line: `zarn` writes pos and zarn, `mip` adds mip, `dovo` adds dovo.
**Why:** 01 failed by losing track of where the input ends. With numbers, every step after the first is a look-up by number rather than by position: start at the highest number, go down one at a time, stop at the first number on the line. None of that depends on how long the sequence is. The random start means numbers above 6 are routine, so 6, 7 or 9 items need no number it has never seen. The only step left that is not a look-up is the first plain copy, which pretrained language models are already good at.
**Risk:** the working is about four times longer, so there are more places to make a mistake. The cold arm may also find this easy, because the mapping is now written out.
**Result (seeds 10, 11):** a big step. `dovo` 95% and 91% at 4–5 words; **80% and 53% at 6–7**; 27% and 3% at 8–9. `mip` 6–7: 58% and 61%. `dovo` woke after only 20 steps in both seeds (its wake check was already 97–100% before training: the earlier layers had taught almost every line of its working). The remaining errors all involve repeated colours. The model sometimes follows the words instead of the numbers. It drops a repeated word in the first copy (`white white red` became `white red`), maps a word wrongly late in a long line, looks up the wrong item in the reversal, or loops back in the final plain copy (`answer: silver gold green white white silver`). Run time 3 minutes for seed 10. Seed 11 was first slowed to a crawl: generating 64 long answers at once filled the 10 GB card and spilled into system memory. It was stopped and rerun with generation in batches of 16 (7 minutes); results are not affected.

## a04 numbered working, longer sleep

**Changed:** as a03, but no sleep may end before 300 training steps. The patience count also starts only after step 300.
**Why:** in a03 `dovo` woke after 20 steps, so it barely practised. Its errors look like a lookup-by-number habit that is not yet firm: it slips back to following the words wherever colours repeat. More practice at 2–5 words should firm up the habit without showing it anything longer. Risk: more practice at short lengths could also tie it more tightly to those lengths.
**Result (seeds 10, 11):** both targets met on both seeds. `dovo` 100% and 95% at 4–5 words; **91% and 94% at 6–7**; 61% and 62% at 8–9. `mip` at 6–7: 94% and 84%. Every sleep woke at 280 steps, the first moment allowed. The errors left on long inputs are the same kinds as in a03, only rarer: a dropped repeated word in the first copy (`orange orange` became `orange` once), and occasionally a wrong map late in a long line. At 8–9 words, most errors are a single slip in one of the four lines. Run time 27 minutes for two seeds (each sleep about 3–4 minutes, mostly the wake checks writing long working).

**Next:** run a04 on the other development seeds (12, 13, 14) before freezing, to see whether seeds 10 and 11 were lucky.
**Result (seeds 12, 13, 14):** `dovo` 100%, 96%, 100% at 4–5 words; **84%, 73%, 69% at 6–7**; 42%, 38%, 50% at 8–9. `mip` at 6–7: 92%, 86%, 80%. Over all five development seeds: 4–5 words 95–100% in 5 of 5; 6–7 words at or above 70% in 4 of 5 (seed 14 missed by one sentence: 69%). That would meet the goal, but only just. Errors on the 6–7 test across the five seeds, by the first line that goes wrong (numbers ignored, words only): pos copy 10, zarn map 7, final answer copy 6, mip reversal 3, dovo rotation 2. So the error is spread over every line, mostly in plain copying of repeated colours, not in the rule itself.

## a05 numbered working, sleep twice as long

**Changed:** as a04, but no sleep may end before 600 steps (instead of 300). To keep it fast, the wake checks before step 580 are skipped. They could not end the sleep or count towards patience anyway, so the only effect is speed.
**Why:** going from about 20 to 300 steps (a03 to a04) lifted 6–7 words from 80%/53% to 91%/94% on seeds 10 and 11, and every line's slips became rarer. If that trend continues, more practice should cut the remaining copying slips. Screened on seeds 13 and 14, the two weakest a04 seeds, so the comparison with a04 is direct. Risk: tying the habit more tightly to 2–5 words.
**Result (seeds 13, 14):** `dovo` 100% and 100% at 4–5 words; 6–7 words **70% and 91%** (a04: 73% and 69%); 8–9 words 47% and 64% (a04: 38% and 50%). `mip` at 6–7: 75% and 94% (a04: 86% and 80%). Mixed: a big gain on seed 14 and a small loss on seed 13. Both seeds now pass, but seed 13 sits exactly on the 70% line. Each seed took about 11 minutes.

**Next:** run a05 on seeds 10, 11 and 12 too, then choose between a04 and a05 on all five development seeds.
**Result (seeds 10, 11, 12):** `dovo` 100%, 98%, 100% at 4–5 words; **91%, 100%, 88% at 6–7**; 45%, 88%, 52% at 8–9. `mip` at 6–7: 75%, 95%, 92%.

## Choice and freeze (00:49, end of the 3-hour exploring budget; 5 of 12 attempts used)

a04 and a05 on all five development seeds (10–14), `dovo` at 6–7 words:
- a04 (300-step minimum sleep): 91, 94, 84, 73, 69. Mean 82%; 4 of 5 at or above 70%.
- a05 (600-step minimum sleep): 91, 100, 88, 70, 91. Mean 88%; 5 of 5 at or above 70%.

At 8–9 words: a04 mean 51%, a05 mean 59%. At 4–5 words both are 95–100% on every seed.

**Frozen:** a05, written to `config.json`. The changes from experiment 01's recipe, all on the training side:
1. Drips use sequences of 2–5 words, instead of 4–5. `lub`'s inputs are still capped at 4, because its output is one word longer.
2. Working is written as numbered lines. A `pos:` line first numbers the input words, starting from a random number between 1 and 60, drawn fresh each time a line is shown. Every later line carries each word's number.
3. No sleep may end before 600 training steps.

Tests, scoring, model, LoRA settings, learning rate, replay share and the wake rule are unchanged from 01. Confirmation runs once on seeds 20–24, arms A, B and C.

## Confirmation, round 1 (seeds 20–24, frozen a05): FAILED

`dovo` at 6–7 words, seeds 20 / 21 / 22 / 23 / 24:
- **A in order:** 67, 91, 66, 39, 89. Only 2 of 5 at or above 70%, so **the goal is not met** (it needs 4 of 5).
- B cold: 88, 69, 70, 77, 78 (4 of 5).
- C unrelated warm-up: 86, 75, 78, 80, 80 (5 of 5).

At trained lengths (4–5 words), every run of every arm scored 97–100%. At 8–9 words: A 20, 47, 20, 8, 52; B 52, 20, 38, 16, 53; C 58, 33, 11, 42, 14.

In development, a05's arm A averaged 88% at 6–7 words; on fresh seeds it averaged 70%. Part of that gap is selection: a05 was picked because it scored best on those same seeds. The worst run, A seed 23 (39%), has one clear failure: the reversal's countdown skips a number and puts it back later. The model numbered from 3, so a 6-word reversal should run 8 7 6 5 4 3. It wrote `mip: 8 orange 7 orange 6 purple 4 green 5 brown 3 white`, then carried the mistake through to the answer. Every wrong example shown for that run has this same pattern.

## Ablation (development seeds 10–14): the frozen recipe without the numbered working

Same as a05 (2–5-word drips, 600-step minimum sleep), but with experiment 01's working format: one plain line, no numbers. `dovo` at 4–5 words: 41, 44, 52, 70, 50%. **At 6–7 words: 0% on all five seeds**, and 0% at 8–9. `mip` at 6–7: 0, 5, 0, 0, 23%. So the numbered working is what made the difference; the other two changes do nothing without it. Without it, even trained-length accuracy falls from 98–100% to about half, which matches a02 (lengths 2–5 alone: 37% and 70%).

# Round 2 (allowed once by the brief): explore again, then confirm on seeds 30–34

Budget for this round: the same as round 1 (12 attempts or 3 hours of exploring). The clock starts when a06 starts, after the ablation (see explore.log for the time).

## a06 countdown line (round 2)

**Changed:** as a05 (the frozen recipe), plus one extra working line before each reversal. The line holds only the position numbers, counting down, for example `back: 8 7 6 5 4 3`. The reversal line (`mip:`) then writes the words in that order.
**Why:** the reversal is still where long inputs break (seed 23 above). Counting down a list of plain numbers is a simpler step than reversing words, many of which repeat. Once the numbers are written out, the reversal becomes a look-up for each number. No colour words are added, so the 6-word rule is untouched. Screened on seeds 13 and 14, as a05 was.
**Result (seeds 13, 14):** `dovo` 99% and 100% at 4–5 words; 6–7 words **83% and 67%** (a05: 70% and 91%); 8–9 words 11% and 41% (a05: 47% and 64%). `mip` at 6–7: 72% and 53% (a05: 75% and 94%). The countdown fixed the skipped-number error but brought a new one. The model often does not stop counting at the first word's number: it starts at 2 and counts `8 7 6 5 4 3 2 1`, or runs on to 0. It then adds an extra word to the reversal. Some plain mapping slips remain as before. Not better than a05, and worse at 8–9 words.

## End of round 2 exploring (04:08, one attempt)

No round-2 attempt beat the frozen recipe. The remaining errors are scattered copying slips, and the seed-to-seed spread (66–100% for one recipe) is larger than any gain two screening seeds could show. So round 2 stops here. `config.json` stays as frozen at 00:49 (a05), unchanged. The single round-2 confirmation runs that same recipe on seeds 30–34, arms A, B and C. This is a second, independent reading of the round-1 result, not a test of a new recipe.


## Confirmation, round 2 (seeds 30–34, the same frozen a05): goal met

`dovo` at 6–7 words, seeds 30 / 31 / 32 / 33 / 34:
- **A in order:** 84, 97, 97, 91, 89. 5 of 5 at or above 70%, and 99–100% at 4–5 words. **The goal is met in round 2.**
- B cold: 78, 66, 86, 67, 83 (3 of 5).
- C unrelated warm-up: 88, 62, 83, 70, 92 (4 of 5).

At 8–9 words: A 34, 59, 36, 55, 47; B 48, 12, 30, 3, 42; C 45, 27, 38, 42, 42.

The recipe was the same as in round 1, so the two rounds differ only in their seeds. Over all 10 confirmation seeds, at 6–7 words:
- A passes on 7 of 10 (mean 81%);
- B passes on 7 of 10 (mean 76%);
- C passes on 9 of 10 (mean 79%).

The arms are within a few points of each other, and the spread between seeds is much larger than the spread between arms.
