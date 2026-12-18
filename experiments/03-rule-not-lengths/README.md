# Experiment 03: a rule, not a length

Part of [Living Mind](../../README.md). Follows [experiment 01](../01-sleep-time/) and [experiment 02](../02-exchange-rate/).

In experiments 01 and 02, the model learned `dovo` at the 4–5-word lengths it practised and scored 0% at 6–7 words, however much data it had. This experiment had a goal instead of a fixed procedure. The task was to find a way of teaching and sleeping that makes `dovo` a rule. That meant exploring freely on development seeds, freezing the best recipe, then confirming once on fresh seeds.

**Result (10 fresh seeds, two confirmation rounds of the same frozen recipe):** round 1 failed and round 2 met the goal. The in-order model reached 70% at 6–7 words on 2 of 5 seeds, then on 5 of 5: 7 of 10 in all, averaging 81%, against 0% before. The key was numbered working: each word carries a position number, so reversing becomes a look-up. Without the numbers it fell back to 0% (ablation). The cold and warm-up arms did about as well (7 and 9 of 10), so the earlier layers were not needed. At 8–9 words: 3–59%.

- [REPORT.md](REPORT.md): one-page report
- [ATTEMPTS.md](ATTEMPTS.md): every attempt, logged as it happened, failures included
- [BRIEF.md](BRIEF.md): the brief it was run against
- [config.json](config.json): the frozen recipe; [recipes.json](recipes.json): every attempt's settings
- [attempts.png](attempts.png), [confirmation.png](confirmation.png): charts
- [summary.md](summary.md), [results.json](results.json), [explore.log](explore.log), [confirm.log](confirm.log), [confirm2.log](confirm2.log), [ablate.log](ablate.log): every number, including wrong answers

## Reproduce

```
cd experiments/03-rule-not-lengths
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
python run.py check a05-numbered-600                       # print one training example per layer
python run.py explore a05-numbered-600 --seeds 10,11 --arms A
python run.py confirm --round 1                            # frozen config.json, seeds 20-24, arms A B C
python run.py confirm --round 2                            # the same, seeds 30-34
python run.py ablate ablate-no-numbers --seeds 10,11,12,13,14
python run.py plots
```

`sleeplib.py` is an unchanged copy of experiment 01's `run.py`, and `world01.json` is 01's `config.json`. Together they provide the world, the tests and the training loop. `run.py` adds the recipe options: drip lengths, working formats, the minimum sleep, and focus and self-practice options (not used in the frozen recipe). It also adds the 8–9-word test and a guard that refuses any training line with 6 or more colour words. It needs a CUDA GPU with about 6 GB free. One three-layer run takes about 11 minutes on an RTX 3080.

## Licence

MIT. See [LICENSE](../../LICENSE).
