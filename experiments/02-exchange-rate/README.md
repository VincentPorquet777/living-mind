# Experiment 02: the exchange rate

Part of [Living Mind](../../README.md). Follows [experiment 01](../01-sleep-time/).

In experiment 01, a model that had first learned the two earlier layers learned `dovo` from 64 examples. A cold model given the same 64 only memorised them. This experiment measures how many examples the cold model needs to catch up.

**Result (first reading, 3 seeds):** 128. The prerequisites were worth about 2 times the new skill's own data. Counting everything the in-order model was shown (192 examples across three layers), the cold model needed less. More data never helped on longer sequences: 0–3% at 6–7 words, even with 2,048 examples.

- [REPORT.md](REPORT.md): one-page report
- [BRIEF.md](BRIEF.md): the brief it was run against
- [exchange_rate.png](exchange_rate.png): accuracy against number of examples
- [summary.md](summary.md), [results.json](results.json), [run.log](run.log): every number

## Reproduce

```
cd experiments/02-exchange-rate
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
python run.py run 128 256 512 1024 2048
python run.py plots
```

`sleeplib.py` is an unchanged copy of experiment 01's `run.py`. It provides the world, the training and the scoring. `run.py` only enlarges the `dovo` drip. It needs a CUDA GPU with about 6 GB free and takes about 22 minutes on an RTX 3080.

## Licence

MIT. See [LICENSE](../../LICENSE).
