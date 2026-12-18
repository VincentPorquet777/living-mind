# Experiment 06: writing context into weights

Part of [Living Mind](../../README.md).

A model given a new lesson in its context can use it, and loses it when the context ends. This experiment writes the lesson into the weights in four ways, using the model-with-the-lesson-in-context as the teacher:

- **T:** train on the teacher's answers as text.
- **O:** match its next-token probabilities.
- **A:** match its internal states at every layer.
- **L:** a one-step, layer-by-layer ridge-regression change with no gradient descent.

It then checks what the model can still do without the lesson in view, where each change sits, and what happens when eight lessons are written in a row.

**Result (Qwen3-4B, 5 seeds; 1 seed for Part 2), a first reading:**
- **Recall:** every method recalls a written fact perfectly and uses it in a task as well as the model does in context.
- **Chaining:** only O, A and L can chain it (78–93%, against 7% for text training).
- **Reading backwards:** no method can (0–3%, against 78% in context).
- **Rules:** a rule lesson is written equally well by all four methods.
- **Where the change sits:** spread across all layers, not gathered in the middle.
- **Eight facts in a row:** writing them one after another collapses without replay. Self-replay keeps A's most-replayed lesson at about half strength. L, stacked eight times, destroys the model's general answers.

- [REPORT.md](REPORT.md): one-page report, with deviations from the brief
- [BRIEF.md](BRIEF.md): the brief it was run against; [READING.md](READING.md): notes on the published work
- [config.json](config.json): the frozen settings and what the pilot chose
- [use_by_method.png](use_by_method.png), [where.png](where.png), [retention.png](retention.png): charts
- [summary.md](summary.md), [results.json](results.json): every number. `pod/` holds the raw results files from the two rented cards before merging.
- Logs:
  - `formats-*.log`: the 7 wording rounds for the ceiling check;
  - `pilot-*.log`: the pilots and the ridge-strength sweep;
  - `part1-a.log`, `part1-b.log`: Part 1;
  - `part1fix-*.log`: the fact-lesson rerun with the swap-pair-free tests;
  - `part2-A.log`, `part2-L.log`: Part 2.

## Reproduce

Needs a CUDA GPU with about 10 GB free; 24 GB is comfortable. On a 10 GB card the 4B model spills into system memory and runs several times slower.

```
cd experiments/06-context-to-weights
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
python formats.py Qwen/Qwen3-4B frame7              # one wording round: in-context scores per question form
python run.py ceiling --seed 69                     # floor and ceiling on the pilot seed
python run.py pilot --seed 69 --methods L --kinds fact --set ridge_alpha=0.1
python run.py part1 --seeds 60,61,62,63,64          # all four methods, fact and rule lessons
python run.py part1fix --seeds 60,61,62,63,64       # fact lesson again, with the swap-pair-free tests
python run.py part2 --seeds 60 --methods A,L        # eight lessons, without and with self-replay
python report.py                                    # charts and summary.md
```

`run.py` reads `config.json` when it exists. `lessons.py` builds the lessons, probes and tests. `general.py` builds the unrelated question set, and `general_kept_Qwen3-4B.json` caches the 100 questions the bare model answers correctly. `setup06.sh` is the setup used on the rented Linux cards. `merge_pods.py` merges their results files. One fact-and-rule pass over the four methods takes about 25 minutes on an RTX 3090.

## Licence

MIT. See [LICENSE](../../LICENSE).
