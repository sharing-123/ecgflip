"""Collects the numbers shown in the README, the site and the notebook into docs/evidence.json.

python showcase/evidence.py RESULTS_FOLDER [locked|pilot]
Only aggregates are written. No value is typed by hand.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from ecgflip import core  # noqa: E402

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
(ROOT / "docs/evidence.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
print("docs/evidence.json", part, out["primary"])

# The page grades sentences with the patterns of the package itself.
rules = {k: getattr(core, k).pattern for k in ("_ACUTE", "_SUB", "_BENIGN", "_OTHER")}
(ROOT / "docs/grade.js").write_text(f"""// Written by showcase/evidence.py from src/ecgflip/core.py.
const R = Object.fromEntries(Object.entries({json.dumps(rules)}).map(([k, v]) => [k, new RegExp(v)]));
export const grade = text => {{ const s = text.toLowerCase().trim(); return R._ACUTE.test(s) ? 3 : R._SUB.test(s) && !R._BENIGN.test(s) ? 2 : R._OTHER.test(s) ? 1 : 0; }};
""", encoding="utf-8")
