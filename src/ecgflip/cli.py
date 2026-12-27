from __future__ import annotations

import argparse
import json
import math
import sys

from .core import LABELS, persistence, read_csv


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ecgflip", description="Which ECG machine statements vanish on the next recording?")
    p.add_argument("csv", help="one row per ECG")
    p.add_argument("--patient", default="subject_id", help="patient column (default: %(default)s)")
    p.add_argument("--time", default="ecg_time", help="ISO time column (default: %(default)s)")
    p.add_argument("--text", default="report_", help="statement column, or the prefix of several (default: %(default)s)")
    p.add_argument("--within", type=float, default=10, metavar="MIN", help="longest gap in minutes (default: 10)")
    p.add_argument("--label", action="append", help=f"{', '.join(LABELS)}, or any regular expression; repeatable")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    a = p.parse_args(argv)
    try:
        ecgs = read_csv(a.csv, a.patient, a.time, a.text)
        res = [persistence(ecgs, k, a.within) for k in (a.label or LABELS)]
    except (OSError, ValueError) as e:
        print(f"ecgflip: {e}", file=sys.stderr)
        return 2
    if a.json:
        num = lambda x: None if math.isnan(x) else round(x, 4)
        print(json.dumps([{"label": r.label, "patients": r.patients, "lost": r.lost, "share": num(r.share),
                           "low": num(r.low), "high": num(r.high), "gained": r.gained, "without": r.without,
                           "lost_pairs": [[x.id, y.id] for x, y in r.lost_pairs]} for r in res], indent=2))
        return 0
    print(f"{len(ecgs)} ECGs, next recording within {a.within:g} minutes, one pair per patient\n")
    print(f"{'statement':<22}{'patients':>9}{'lost':>7}{'share':>8}   95% interval")
    for r in res:
        tail = f"{r.share:>8.1%}   {r.low:.1%} to {r.high:.1%}" if r.patients else f"{'-':>8}   no pairs"
        print(f"{r.label:<22}{r.patients:>9}{r.lost:>7}{tail}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
