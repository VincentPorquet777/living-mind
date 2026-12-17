# Experiment 01: sleep time

Part of [Living Mind](../../README.md). A first test of two ideas from Living Mind, a design for an AI that learns the way a mind does. It takes in a small amount of new material (a "drip"), then "sleeps" on it, training until it can work out fresh examples by itself, and only then wakes for the next drip.

1. **Sleep time measures understanding.** If sleep ends only when the model can derive new examples, its length shows how new the drip was.
2. **Bricks compound.** A skill should be cheaper to learn once the skills it is built from are already learned.

The full brief is in [BRIEF.md](BRIEF.md) and the one-page result in [REPORT.md](REPORT.md).

## Result (first reading: 5 seeds, one small model, one invented world)

A small model (Qwen3-0.6B with a LoRA adapter) learns a three-layer skill in an invented colour world:
- `zarn` swaps each colour for another;
- `mip` is `zarn`, then reverse the order;
- `dovo` is `mip`, then move the first word to the end.

| Arm | What it learned before `dovo` | `dovo` on fresh sequences (final test) | Best wake check |
|---|---|---|---|
| **A, in order** | `zarn`, then `mip` | **69–93%** (all 5 seeds) | 75–94% |
| **B, cold** | nothing | 0–2% | 0–6% |
| **C, unrelated warm-up** | `kesh`, then `lub` (different mapping) | 0–2% | 3% |

- **The prerequisites made `dovo` learnable, not just cheaper.** B and C memorised their 64 training examples perfectly (100% training accuracy) but never found the rule. A found it in every seed, although only 1 of 5 seeds crossed the strict 90%-twice wake bar.
- **Unrelated warm-up did not help.** C started `dovo` *more* confidently wrong than B: surprise loss 7.6–9.1 against 4.6–4.8.
- **Nothing was forgotten.** A kept `zarn` (96–100%) and `mip` (89–98%) through the later sleeps.
- **No length transfer.** On 6–7-word sequences every arm scores 0% on `dovo`. The model drops a word, so the rule it learned is tied to the 4–5-word lengths it practised.

![dovo sleep by arm](sleep_time.png)
![dovo wake curves](wake_curves.png)

The base model with no adapter scores 0% on every test, so the world is unseen. Every seed and every check is in [results.json](results.json), and the per-seed table is in [summary.md](summary.md).

## Reproduce

These steps were tested on Windows 11 with an RTX 3080 (10 GB) and Python 3.12. The full run takes about 40 minutes.

```
cd experiments/01-sleep-time
python -m venv .venv
.venv/Scripts/pip install torch --index-url https://download.pytorch.org/whl/cu128
.venv/Scripts/pip install -r requirements.txt
python run.py base     # base model, no adapter (expect 0%)
python run.py pilot --vocab 12 --lens 4,5 --long 6,7   # pilot seed 999
python run.py quick    # arms A and B, seed 0
python run.py full     # arm C and seeds 1-4 for every arm
python run.py plots    # sleep_time.png, wake_curves.png, summary.md
```

The frozen settings are in [config.json](config.json). Results are appended to `results.json`, so delete or rename it first if you want a clean run.

- `run.py` builds the world and runs the sleep loop, wake checks, replay and measurements.
- `report.py` makes the plots and the table.
- The logs of the original run are `pilot.log`, `pilot2.log`, `quick.log` and `full.log`.

## Licence

MIT. See [LICENSE](../../LICENSE).
