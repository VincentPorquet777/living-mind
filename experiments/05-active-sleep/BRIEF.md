# Experiment 05: active sleep

## Why

In experiments 01 to 03, sleep only repeated the examples the model had been given. In the Living Mind design, sleep is active: the mind finds what it does not yet understand and works on that, and when it wakes it asks the world the question that would settle its doubt.

The raw data from experiment 01 shows why this could matter. In 35 of 36 stored cases, the model began its reversal from the fifth word. It had learned "start at position five" where the rule was "start at the end". On the 4–5-word sequences it practised, those two rules agree almost always. A single 3-word problem would have told them apart, and the model was never in a position to ask for one.

This experiment gives it that position, and compares four kinds of sleep.

## The question

Given the same outside examples and the same amount of training, does a model learn more when it practises on problems it sets itself, when the world checks its answers, and when it chooses the problems it is least sure of?

## Setup

Use experiment 01's frozen world, format and recipe. Read `experiments/01-sleep-time` first and reuse its code by copying it. Leave earlier experiments untouched.

Each seed starts the same way: learn `zarn`, then `mip`, exactly as arm A did in experiment 01. Save that adapter. All four arms for that seed start from the saved adapter and then learn `dovo`.

Every arm gets experiment 01's 64-example `dovo` drip and exactly 600 training steps, split into 4 rounds of 150. There is no wake rule here: the amount of sleep is fixed so the arms can be compared.

Before each round, draw 256 candidate inputs: random sequences of 2 to 5 words from the vocabulary, none of them in any test set. The model may pick practice problems only from these.

## The four arms

- **P, passive:** every batch comes from the drip and replay, as in experiment 01. No practice problems.
- **D, dreaming:** each round, take 16 candidates at random. The model answers them, and those answers are added to the practice pool unchecked. It trains on its own output.
- **R, checked at random:** each round, take 16 candidates at random. The model answers them, then the world gives the correct working and answer for each. The corrected versions join the practice pool.
- **S, checked by choice:** each round, the model answers all 256 candidates. Take the 16 it is least confident about, measured as the lowest average log-probability per token of its own greedy output. The world gives the correct working and answer for those 16, and they join the practice pool.

In arms D, R and S, half of each batch comes from the drip and replay and half from the practice pool, which grows across the four rounds. Arms R and S each use 64 world checks in total. Report that as their cost.

Use seeds 50 to 54. Run a pilot on seed 59 only, to check the plumbing and the timing, then freeze `config.json`. Change nothing afterwards.

If time allows after the main run, repeat arms R and S with 64 checks per round (256 in total) on the same seeds, and report it as a second budget.

## Tests

Fix all of these before the run and never draw practice candidates from them:

- `dovo` on 128 fresh sequences of 4–5 words (experiment 01's set).
- `dovo` on 64 fresh sequences of 2–3 words (new).
- `dovo` on 64 sequences of 6–7 words (experiment 01's set).
- `dovo` on 64 sequences of 8–9 words (experiment 03's set, if it exists by then).

Score the working line and the answer line separately, as before.

## What else to record

- For arm S: the lengths of the problems it chose each round, and how often its own answer to a chosen problem was wrong, compared with its error rate on the other candidates. This shows whether it finds its own weak spots.
- For arm D: how many of its unchecked answers were wrong when they went into the pool.
- For every arm: accuracy on `zarn` and `mip` at the end.

## What to hand back

- `results.json`, code, `config.json`, logs.
- `by_arm.png`: `dovo` accuracy at each of the four lengths, by arm, with a dot per seed.
- `choices.png`: for arm S, what it chose and how often it was wrong on those, round by round.
- `REPORT.md`, one page.

How to read it, to be stated as it falls out:

- **S beats R:** choosing its own questions carried more information than random ones for the same number of checks. This is the main test of the idea.
- **R beats P but S is level with R:** being checked helped and choosing did not, at this scale. Note that R and S also had 64 more correct examples than P, so P against R mostly shows the value of more data. Experiment 02 already measured that.
- **D is worse than P:** practising on unchecked answers drifts. Sleep needs a referee.
- **D is level with or better than P:** unchecked self-practice did no harm or helped. Report how accurate its own answers were, since that decides how to read it.
- **The 6–7-word score moves in any arm:** short self-set problems helped the model find the rule and not the position. Compare with experiment 03's numbered recipe, which reached this another way.
- **Nothing moves at 6–7 words:** short practice does not fix the position rule. Say so plainly.

Five seeds is a first reading, not proof.
