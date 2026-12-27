"""Pairing, labelling and counting. Standard library only."""
from __future__ import annotations

import csv
import math
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from functools import cached_property, lru_cache

_ACUTE = re.compile(
    r"consider acute st elevation mi"
    r"|(?:consider|possible|probable|probably|possibly|suggests?|^|\*\*\* ?)\s*acute\b[a-z/ +]*\binfarct"
    r"|\binfarct(?:ion)?\b.*\bacute\b|\bacute (?:mi|stemi)\b|\bstemi\b|st elevation mi\b"
)
_SUB = re.compile(r"\binjury\b|\brecent\b|acute ischemia|st elev")
_BENIGN = re.compile(r"repol|normal variant|pericarditis|due to lvh|minimal st|borderline st")
_OTHER = re.compile(r"infarct|ischemi")
_NO_ANALYSIS = re.compile(
    r"unsuitable for analysis - please|all 12 leads are missing|no further analysis"
    r"|technically unsatisfactory|analysis (?:not|error)|no ecg analysis"
)

#: Ready-made labels. The key is the name used by ``persistence`` and by ``--label``.
LABELS: dict[str, str] = {
    "acute-infarct": "",  # graded, see grade()
    "atrial-fibrillation": r"atrial fib",
    "lbbb": r"(?<!incomplete )(?:left bundle branch block|\blbbb\b)",
    "rbbb": r"(?<!incomplete )(?:right bundle branch block|\brbbb\b)",
    "long-qt": r"prolonged qt|long qtc",
}


@lru_cache(maxsize=65536)  # machines reuse a few thousand sentences
def grade(statement: str) -> int:
    """3 names an acute infarct, 2 injury or unexplained ST elevation, 1 other ischaemia, 0 none."""
    s = statement.lower().strip()
    if _ACUTE.search(s):
        return 3
    if _SUB.search(s) and not _BENIGN.search(s):
        return 2
    return 1 if _OTHER.search(s) else 0


@lru_cache(maxsize=65536)
def _unread(statement: str) -> bool:
    return bool(_NO_ANALYSIS.search(statement.lower()))


@lru_cache(maxsize=65536)
def _matches(label: str, statement: str) -> bool:
    if label == "acute-infarct":
        return grade(statement) == 3
    return bool(re.search(LABELS.get(label) or label, statement, re.I))


@dataclass(frozen=True)
class Ecg:
    patient: str
    time: datetime
    statements: tuple[str, ...]
    id: str = ""

    @cached_property
    def analysed(self) -> bool:
        """False when the machine printed nothing, or said that it could not read the trace."""
        return bool(self.statements) and not any(map(_unread, self.statements))

    def has(self, label: str) -> bool:
        return any(_matches(label, s) for s in self.statements)


@dataclass(frozen=True)
class Result:
    """What happened to one label on the next ECG. One pair per patient."""
    label: str
    patients: int
    lost: int
    low: float
    high: float
    gained: int
    without: int
    lost_pairs: tuple[tuple[Ecg, Ecg], ...] = field(default=(), repr=False)

    @property
    def share(self) -> float:
        return self.lost / self.patients if self.patients else math.nan


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score interval for k of n."""
    if not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n, got k={k}, n={n}")
    if n == 0:
        return math.nan, math.nan
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def pairs(ecgs: Iterable[Ecg], within: float = 10) -> list[tuple[Ecg, Ecg]]:
    """Consecutive analysed ECGs of one patient, at most ``within`` minutes apart.

    Exact copies (same patient, time and statements) count as one recording. ECGs of the same
    minute are ordered by ``id``, because the clock cannot order them.
    """
    if not within >= 0:
        raise ValueError("within must be 0 or more minutes")
    seen: dict[tuple, Ecg] = {}
    for e in ecgs:
        if e.analysed:
            seen.setdefault((e.patient, e.time, e.statements), e)
    rows = sorted(seen.values(), key=lambda e: (e.patient, e.time, e.id))
    return [(a, b) for a, b in zip(rows, rows[1:])
            if a.patient == b.patient and (b.time - a.time).total_seconds() <= within * 60]


def persistence(ecgs: Iterable[Ecg], label: str = "acute-infarct", within: float = 10) -> Result:
    """Count patients whose label is gone on the next ECG, using the first eligible pair of each."""
    first_with: dict[str, tuple[Ecg, Ecg]] = {}
    first_without: dict[str, tuple[Ecg, Ecg]] = {}
    for a, b in pairs(ecgs, within):
        (first_with if a.has(label) else first_without).setdefault(a.patient, (a, b))
    lost = tuple(p for p in first_with.values() if not p[1].has(label))
    gained = sum(b.has(label) for _, b in first_without.values())
    return Result(label, len(first_with), len(lost), *wilson(len(lost), len(first_with)), gained, len(first_without), lost)


def read_csv(path: str, patient: str = "subject_id", time: str = "ecg_time", text: str = "report_",
             id: str = "study_id", sep: str = "|") -> list[Ecg]:
    """Read ECG rows. ``text`` is one column, split at ``sep``, or the shared prefix of several columns."""
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        r = csv.DictReader(f)
        names = r.fieldnames or []
        cols = [text] if text in names else [c for c in names if c.startswith(text)]
        missing = [c for c in (patient, time) if c not in names] + ([] if cols else [text])
        if missing:
            raise ValueError(f"column not found: {', '.join(missing)}. The file has: {', '.join(names)}")
        return [_row(row, n, patient, time, cols, id, sep) for n, row in enumerate(r, 2)]


def _row(row: Mapping[str, str], n: int, patient: str, time: str, cols: list[str], id: str, sep: str) -> Ecg:
    try:
        t = datetime.fromisoformat((row[time] or "").strip())
    except ValueError:
        raise ValueError(f"line {n}: cannot read the time {row[time]!r}, expected 2026-01-31 14:05") from None
    st = tuple(s.strip() for c in cols for s in (row[c] or "").split(sep) if s.strip())
    return Ecg((row[patient] or "").strip(), t, st, (row.get(id) or "").strip())
