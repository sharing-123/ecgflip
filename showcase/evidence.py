"""Collects the numbers shown in the README, the site and the notebook into docs/evidence.json.

python showcase/evidence.py RESULTS_FOLDER [locked|pilot]
Only aggregates are written. No value is typed by hand.
"""
import json
import sys
from pathlib import Path

folder, part = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "locked"
r = json.loads((folder / f"results_{part}.json").read_text(encoding="utf-8"))
out = {"part": part, **{k: r[k] for k in ("n", "primary", "fate", "sens", "longer", "symmetry", "gain_rate",
       "gain_after_normal", "repeat_rate", "labels", "returns", "qtc", "model", "banner_lost_banner")}}
wave = folder / f"results_wave_{part}.json"
out["wave"] = json.loads(wave.read_text(encoding="utf-8")) if wave.exists() else None
summary = folder / f"summary_{part}.json"
if summary.exists():
    out["tests"] = json.loads(summary.read_text(encoding="utf-8"))
hist = folder / f"st_hist_{part}.json"
out["st"] = json.loads(hist.read_text(encoding="utf-8")) if hist.exists() else None
Path(__file__).resolve().parent.parent.joinpath("docs/evidence.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
print("docs/evidence.json", part, out["primary"])
