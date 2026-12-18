# Experiment 04: do bricks pay back when they are reused?

## Why

Experiment 02 found that learning `zarn` and `mip` first saved no data overall: the in-order model used 192 outside examples to learn `dovo`, and a cold model managed with 128. But that built a single skill on top of the two earlier layers. A foundation used once cannot pay for itself. The claim being tested here is that it pays for itself when many skills are built on it.

Experiment 02 also never measured how few examples the in-order model needs for a new skill. It was only ever given 64. This experiment measures that directly.

## The question

When many skills share the same two bricks, how many outside examples does each new skill cost, and does the total fall below the cost of learning each skill from nothing?

## The world

Use experiment 01's frozen world and format (12 colour words, sequences of 4–5 words, one working line, then the `answer:` line). Read `experiments/01-sleep-time` first and reuse its code by copying it. Leave 01, 02 and 03 untouched.

The bricks are the same as before:

- `zarn`: replace each word using the fixed mapping.
- `mip`: `zarn`, then reverse the order.

Build a family of skills. Each is one brick followed by one small final step:

| Final step | on `zarn` | on `mip` |
|---|---|---|
| move the first word to the end | skill | skill (this one is `dovo`) |
| move the last word to the front | skill | skill |
| swap the first two words | skill | skill |
| swap the last two words | skill | skill |
| swap the first and last words | skill | skill |
| repeat the first word at the end | skill | skill |

That gives 12 skills. Give each an invented name, checked not to collide with any other name. If the time estimate allows, add four more final steps (repeat the last word at the front, drop the first word, drop the last word, move the first two words to the end) to reach 20.

Each example shows the brick's result as its working line, exactly as `dovo` did in experiment 01:

```
<skill name>: red blue green gold
mip: <result of mip>
answer: <result after the final step>
```

## What a skill costs

The cost of a skill is the smallest number of outside examples from which the model learns it.

- Try drip sizes 8, 16, 32, 64 and 128, in that order. Stop at the first size that succeeds.
- Each try is one sleep: experiment 01's recipe, with a minimum of 300 steps before the wake rule can end it (experiment 03 found that waking at the first pass was too early) and a cap of 1,500.
- A try succeeds if the model scores at least 80% on 128 fresh sequences of that skill.
- Every try at a skill starts from the same saved state, the one the model was in before it met that skill. Only the successful try is carried forward.
- If 128 fails, record the cost as "more than 128", carry forward the 128 attempt, and go on.

## The three arms

- **A, bricks first:** learn `zarn` then `mip` (64 examples each, as in 01), then the skills one after another on the same adapter, with 25% replay from everything learned so far.
- **B, cold:** every skill learned alone, on a fresh adapter each time.
- **C, no bricks taught:** the skills one after another on the same adapter, with replay, but `zarn` and `mip` are never taught as lessons of their own. This shows whether the bricks have to be taught, or whether the model picks them up from the skills.

Use seeds 40, 41 and 42. A seed sets the mapping, the sequences and a random order for the skills. Arms A and C use the same order within a seed.

## Budget

Run a pilot on seed 49 only: one skill in each arm, to check the plumbing and time a sleep. Then estimate the whole run.

The whole run should fit in 6 hours. If the estimate is higher, cut in this order until it fits, and record what was cut. Do not stop to ask.

1. Measure arm B on seeds 40 and 41 only.
2. Drop drip size 16 (leaving 8, 32, 64, 128).
3. Reduce to 10 skills by removing one final step on both bricks.

Freeze the settings in `config.json` after the pilot. Change nothing afterwards.

## What to measure

For every skill, in every arm and seed:

- its cost, and every try made on the way to it (size, steps, fresh accuracy, training accuracy);
- its position in the order;
- accuracy on the working line and on the answer line separately.

At the end of each run in arms A and C:

- accuracy on every skill learned earlier, and in arm A on `zarn` and `mip`, to see what was kept;
- in arm C, working-line accuracy across the run, which shows whether it built the bricks for itself.

## What to hand back

- `results.json`, code, `config.json`, logs.
- `cost_by_position.png`: cost of each skill against its position in the order, for arms A and C, with arm B's cold cost for the same skill shown alongside.
- `cumulative.png`: running total of outside examples against number of skills learned, one line per arm. Arm A's line starts at 128 because of the two bricks.
- `REPORT.md`, one page, giving:
  - the typical cost of a skill in each arm;
  - whether arm A's cost falls as more skills are learned;
  - **the break-even point:** after how many skills arm A's running total drops below arm B's, or that it never does in this run;
  - what arm C did;
  - what was kept at the end;
  - every deviation.

How to read it, to be stated as it falls out:

- **Arm A's skills cost far less than arm B's, and its total crosses below B's during the run:** bricks pay back through reuse. This is the predicted result.
- **Arm C's cost also falls after the first few skills:** the model extracts the bricks from the skills without being taught them. Teaching them separately is then a convenience and not a requirement. Report how many skills it took.
- **Arm A's cost stays close to arm B's:** no compounding at this scale.
- **Costs fall but earlier skills are lost:** say so, with the numbers.

Three seeds is a first reading, not proof.
