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
