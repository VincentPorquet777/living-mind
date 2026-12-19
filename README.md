# Living Mind

Living Mind is a research project on **AI that learns the way a mind does**: continuously, a little at a time, building new skills on the ones it already has, without forgetting the old ones.

The working design:
- **Drip:** the AI takes in a small amount of new material at a time.
- **Sleep:** it trains on that material until it can work out *fresh* examples by itself, not just repeat the ones it saw.
- **Wake:** only then does it take the next drip.

Each idea in that design is tested by a small, honest experiment. Experiments are kept here with their code, settings, raw results and a plain-English report, including the ones that fail.

## Experiments

| # | Experiment | Question | First reading |
|---|---|---|---|
| 01 | [Sleep time](experiments/01-sleep-time/) | Is a skill easier to learn once the skills it builds on are learned? | Yes, strongly, at trained lengths: with the prerequisites learned first the model learned the new skill (69–93%); cold or after unrelated training it only memorised (0–2%). It did not carry over to longer sequences. |
| 02 | [Exchange rate](experiments/02-exchange-rate/) | How much more data does a cold model need to match the in-order one? | About 2× the new skill's own data (128 examples against 64). Counting the earlier layers' examples too, the in-order model saw more in all (192). More data never helped on longer sequences (0–3% at 6–7 words, even with 2,048 examples). |
| 03 | [A rule, not a length](experiments/03-rule-not-lengths/) | Can a better way of teaching and sleeping make the in-order model's skill work on longer inputs (6–7 words) it never trains on? | Yes in round 2, not in round 1, with the same recipe: 7 of 10 fresh seeds at or above 70% (mean 81%, from 0%). The key is writing the working with position numbers; without them, 0%. Cold and warm-up models did about as well, so the earlier layers were not needed. 8–9 words: 3–59%. |
| 04 | [Reuse](experiments/04-reuse/) | Twelve skills are built on the same two bricks. Does learning the bricks first make each new skill cheaper, how fast does it pay back, and what if the bricks are never taught on their own? | A new skill on known bricks costs 16 examples against 128 cold, and the bricks pay back by the 2nd or 3rd skill (about a third of the cold total after 12). Learning the skills in sequence without ever teaching the bricks got to the same cost by skill 4 and the same total by skill 12: what carries over is writing the working line. A keeps the bricks; 3–8 of 12 skills stay above 80%. 3 seeds. |
| 05 | [Active sleep](experiments/05-active-sleep/) | With the same examples and steps, does the model learn more when it practises on problems it sets itself, has them checked by the world, and picks the ones it is least sure of? | Being checked is what helped: 2–3 words from 8% to about 97%, trained lengths from 80% to about 95%. Unchecked dreaming hurt (66%). Choosing its least-sure problems found real weak spots and learned faster at first, but ended level with random checks. Nothing moved at 6–9 words (0%). 5 seeds. |
| 06 | [Writing context into weights](experiments/06-context-to-weights/) | The model with a lesson in context teaches the model without it: by text (T), output probabilities (O), internal states (A) or a one-step layer-by-layer change (L). Which leaves the lesson usable, where does the change sit, and do eight lessons in a row hold? | All four recall a fact perfectly. O, A and L can chain it (78–93%), text training cannot (7%), and none can read it backwards (0–3% against 78% in context). The change spreads over all layers, not the middle. Eight lessons in a row collapse; self-replay keeps A's most-replayed lesson at about half strength, and stacked L changes wreck the model. Qwen3-4B, 5 seeds. |

## How this repo is organised

```
experiments/
  01-sleep-time/      one folder per experiment
    README.md         what it tests, the result, how to rerun it
    BRIEF.md          the brief it was run against
    REPORT.md         one-page report
    run.py ...        code, settings (config.json), raw results, plots, logs
```

The rules every experiment follows:
- Settings are frozen before the real run. No tuning afterwards.
- Every seed and every failed run is reported.
- Deviations from the brief are listed in the report.
- A small number of seeds is called a first reading, never proof.

New experiments get the next number: `02-...`, `03-...`.

## Licence

MIT. See [LICENSE](LICENSE).
