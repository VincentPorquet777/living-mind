# Experiment 04: reuse

Part of [Living Mind](../../README.md).

Experiment 01 taught two bricks, `zarn` (a word mapping) and `mip` (zarn, then reverse), and showed they make a third step learnable. Here 12 skills are built on the same two bricks: 6 final steps (move, swap, repeat a word) × 2 bricks. A skill's cost is the fewest outside examples (8, 16, 32, 64 or 128) after which one sleep gets it right 80% of the time on fresh inputs. Three arms:

- **A:** learns the bricks first.
- **B:** learns each skill cold.
- **C:** learns the skills in sequence with replay, but is never taught the bricks.

**Result (Qwen3-0.6B, seeds 40–42), a first reading:**
- **Reuse pays.** A typical new skill costs 16 examples when built on known bricks, against 128 cold. A has earned back its 128 brick examples by the 2nd or 3rd skill. After 12 skills it has used about a third of B's examples (376 against 1,173, mean of 3 seeds).
- **Teaching the bricks first was not what did it.** C, which never saw the bricks on their own, starts like cold learning. From about the 4th skill it costs the same 8–16 as A, and after 12 skills its total is level with A's (373 against 376). What carries over is writing the brick's working line. C never learns zarn or mip as tasks of their own.
- **Forgetting.** At the end, 3–8 of A's 12 skills and 5–6 of C's are still at 80% or more. A keeps both bricks (94–100%).

- [REPORT.md](REPORT.md): one-page report, with deviations from the brief
- [BRIEF.md](BRIEF.md): the brief it was run against
- [config.json](config.json): the frozen settings and the skill names
- [cost_by_position.png](cost_by_position.png), [cumulative.png](cumulative.png): charts
- [summary.md](summary.md), [results.json](results.json): every try of every skill, retention, and arm C's brick checks
- `runs/`: one results file per arm and seed (`pilot-*` = seed 49)
- Logs: `pilot.log` (seed 49), `logs/pod1/` and `logs/` (main run, first and second rented GPU), `logs-failed/` (first pilot attempt, out of memory; the local folder path in its tracebacks is replaced by `<repo>`)

## Reproduce

Needs a CUDA GPU with about 5 GB free per run. Arms and seeds are independent processes, so they can run side by side. The main run used 5 at a time on an RTX 5090 (about 1 hour for each A or C seed, 2 hours for each B seed).

```
cd experiments/04-reuse
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
python run.py pilot --arm A      # seed 49, one skill (also --arm B, --arm C)
python run.py run --arm A --seeds 40,41,42    # likewise B and C (uses config.json)
python run.py plots              # cost_by_position.png, cumulative.png, summary.md, results.json
```

`pod/` holds the scripts used on the rented GPUs (setup, and the run queues). A run that stops resumes after its last finished skill.

`sleeplib.py` is an unchanged copy of experiment 01's `run.py`, and `world01.json` an unchanged copy of 01's frozen config. `run.py` imports both, so the world, the format and the brick recipe are exactly 01's.

## Licence

MIT. See [LICENSE](../../LICENSE).
