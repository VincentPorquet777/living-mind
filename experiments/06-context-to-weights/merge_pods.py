"""Merge the results.json files copied back from the two rented cards into one results.json."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def deep(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            deep(dst[k], v)
        elif k in dst and dst[k] != v:
            raise SystemExit(f"clash at {k}")
        else:
            dst[k] = v


out = {}
for arg in sys.argv[1:]:
    # "file" merges as is; "file=tag" files hold a stopped pilot saved as {"p": ...} and go under pilot[tag]
    f, _, tag = arg.partition("=")
    r = json.loads(Path(f).read_text())
    deep(out, {"pilot": {tag: r["p"]}} if tag else r)
(HERE / "results.json").write_text(json.dumps(out))
print({k: sorted(v) if isinstance(v, dict) else v for k, v in out.items()})
