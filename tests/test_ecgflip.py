import json
import math
from datetime import datetime, timedelta

import pytest

from ecgflip import Ecg, grade, pairs, persistence, read_csv, wilson
from ecgflip.cli import main

T0 = datetime(2026, 1, 1, 12)
MI, OK = "*** CONSIDER ACUTE ST ELEVATION MI ***", "Normal ECG"


def e(pt, minute, *st):
    return Ecg(pt, T0 + timedelta(minutes=minute), st, f"{pt}{minute}")


@pytest.mark.parametrize("text,want", [
    (MI, 3), ("Inferior infarct, acute", 3), ("Lateral ST elevation, CONSIDER ACUTE INFARCT", 3),
    ("*** ANTERIOR INFARCT - POSSIBLY ACUTE ***", 3), ("Acute septal infarct", 3),
    ("Probable inferior infarct, recent", 2), ("ST elevation, consider inferior injury", 2),
    ("Tall T waves - consider acute ischemia or hyperkalemia", 2),
    ("Inferior infarct - age undetermined", 1), ("Lateral ST-T changes may be due to myocardial ischemia", 1),
    ("ST elevation suggests acute pericarditis", 0), ("ST elev, probable normal early repol pattern", 0), (OK, 0),
])
def test_grade(text, want):
    assert grade(text) == want


def test_lost_and_kept():
    r = persistence([e("a", 0, MI), e("a", 5, OK), e("b", 0, MI), e("b", 5, MI)])
    assert (r.patients, r.lost, r.share) == (2, 1, 0.5)
    assert r.lost_pairs[0][0].id == "a0"


def test_gained():
    r = persistence([e("a", 0, OK), e("a", 5, MI)])
    assert (r.patients, r.gained, r.without) == (0, 1, 1) and math.isnan(r.share)


def test_quiet_when_nothing_changes():
    r = persistence([e(p, m, MI) for p in "abc" for m in (0, 4)])
    assert (r.patients, r.lost, r.gained) == (3, 0, 0)


def test_window_is_inclusive_and_patients_do_not_mix():
    assert len(pairs([e("a", 0, OK), e("a", 10, MI)])) == 1
    assert pairs([e("a", 0, OK), e("a", 11, MI)]) == []
    assert pairs([e("a", 0, OK), e("b", 1, MI)]) == []


def test_copies_and_unread_traces_are_not_pairs():
    assert pairs([e("a", 0, MI), e("a", 0, MI)]) == []
    assert pairs([e("a", 0, MI), e("a", 3, "--- Recording unsuitable for analysis - please repeat ---")]) == []
    assert pairs([e("a", 0, MI), e("a", 3)]) == []


def test_one_pair_per_patient_and_order_free():
    rows = [e("a", 0, MI), e("a", 3, MI), e("a", 6, OK)]
    assert persistence(rows).lost == persistence(rows[::-1]).lost == 0


def test_incomplete_block_is_not_a_block():
    assert not e("a", 0, "Incomplete left bundle branch block").has("lbbb")
    assert e("a", 0, "Left bundle branch block").has("lbbb")


def test_wilson_matches_reference():
    # Newcombe 1998, Stat Med 17:857, table I: 81/263 and 15/148
    assert wilson(81, 263) == pytest.approx((0.2553, 0.3662), abs=5e-5)
    assert wilson(15, 148) == pytest.approx((0.0624, 0.1605), abs=5e-5)
    assert wilson(0, 20)[0] == 0
    with pytest.raises(ValueError):
        wilson(3, 2)


def test_known_answer_simulation():
    import random
    rng = random.Random(7)
    rows = [x for i in range(20000) for x in (e(str(i), 0, MI), e(str(i), 4, OK if rng.random() < 0.3 else MI))]
    r = persistence(rows)
    assert r.low < 0.3 < r.high and r.high - r.low < 0.014


@pytest.fixture
def csv(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text(f"subject_id,study_id,ecg_time,report_0,report_1\n1,10,2026-01-01 10:00:00,Sinus rhythm,{MI}\n"
                 "1,11,2026-01-01 10:06:00,Sinus rhythm,\n", encoding="utf-8")
    return f


def test_cli(csv, capsys):
    assert main([str(csv), "--json", "--label", "acute-infarct"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out[0]["lost"] == 1 and out[0]["lost_pairs"] == [["10", "11"]]
    assert main([str(csv)]) == 0 and "acute-infarct" in capsys.readouterr().out


def test_bad_input_is_named(csv, capsys):
    assert main([str(csv), "--patient", "mrn"]) == 2 and "mrn" in capsys.readouterr().err
    csv.write_text("subject_id,ecg_time,report_0\n1,yesterday,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        read_csv(str(csv))


def test_same_minute_is_ordered_by_id():
    a, b = Ecg("a", T0, (MI,), "1"), Ecg("a", T0, (OK,), "2")
    assert persistence([a, b]).lost == persistence([b, a]).lost == 1
