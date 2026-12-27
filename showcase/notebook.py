"""Builds ecgflip.ipynb and runs it, so that the saved outputs are real.

pip install nbformat nbclient ipykernel matplotlib pandas
python showcase/notebook.py [FOLDER]   # a local copy of the two PTB-XL files, to skip the download
"""
import os
import sys
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/sharing-123/ecgflip/main/"
clip = lambda name, alt: f'<p align="center"><img src="{RAW}assets/{name}.webp" width="100%" alt="{alt}"></p>'
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

cells = [
    md(f"""{clip("banner", "ecgflip, a heart in a glass sphere between a field of garnets and two engraved sheets of glass")}

# ecgflip

An ECG machine writes that the patient has an acute infarct. Minutes later the next ECG is taken, and the line may be gone. This notebook counts how often, with a small tool you can point at your own archive.

[3D site](https://sharing-123.github.io/ecgflip/) · [Code](https://github.com/sharing-123/ecgflip) · [Registered protocol](https://osf.io/dhv39)

Everything below has already been run, so you can simply read. To run it again choose *Runtime*, *Run all*. It takes under two minutes."""),
    md("## 1. Set up\n\nThe package has no dependencies. The study results are stored as aggregates, with no row per patient."),
    code("""import importlib.util, json, pathlib, subprocess, sys, urllib.request
if importlib.util.find_spec("ecgflip") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "git+https://github.com/sharing-123/ecgflip"], check=True)
import ecgflip, matplotlib.pyplot as plt, pandas as pd

here = pathlib.Path("docs/evidence.json")
source = "https://raw.githubusercontent.com/sharing-123/ecgflip/main/docs/evidence.json"
E = json.loads(here.read_text() if here.exists() else urllib.request.urlopen(source).read())
print("ecgflip", ecgflip.__version__, "with results from", f"{E['n']['ecg']:,}", "ECGs")"""),
    code("""INK, RUBY, ROSE, IVORY, SMOKE = "#14060b", "#ff5f7d", "#e8a98f", "#f6ebdd", "#c9a9a6"
plt.rcParams.update({"figure.facecolor": INK, "axes.facecolor": INK, "savefig.facecolor": INK, "text.color": IVORY, "axes.labelcolor": SMOKE,
    "xtick.color": SMOKE, "ytick.color": IVORY, "axes.edgecolor": "#5a2a35", "axes.spines.top": False, "axes.spines.right": False,
    "font.family": "serif", "font.size": 12, "axes.titlesize": 17, "axes.titlelocation": "left", "axes.titlepad": 16, "figure.dpi": 110})

def shares(rows, title, note, bar=None):
    fig, ax = plt.subplots(figsize=(10, 0.55 * len(rows) + 1.7))
    for i, (name, e, colour) in enumerate(rows):
        ax.plot([100 * e["lo"], 100 * e["hi"]], [-i, -i], color=colour, lw=9, alpha=.22, solid_capstyle="round")
        ax.plot([100 * e["lo"], 100 * e["hi"]], [-i, -i], color=colour, lw=2)
        ax.plot(100 * e["p"], -i, "o", color=colour, ms=9)
        ax.annotate(f"{100 * e['p']:.0f}%  ({e['k']:,} of {e['n']:,})", (1.02, -i), xycoords=("axes fraction", "data"), va="center", color=SMOKE)
    if bar: ax.axvline(bar, color=ROSE, ls=(0, (5, 4)), lw=1)
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows]); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.set_xlim(left=0); ax.set_ylim(-len(rows) + .4, .6); ax.set_title(title); ax.set_xlabel(note); plt.show()"""),
    md(f"""## 2. The tool on three patients

{clip("sheets", "Two sheets of glass engraved with an ECG, sliding over each other")}

These six ECGs are invented, to show what goes in and what comes out."""),
    code('''toy = """subject_id,study_id,ecg_time,report_0,report_1
A,1,2026-01-01 10:00,Sinus rhythm,*** CONSIDER ACUTE ST ELEVATION MI ***
A,2,2026-01-01 10:04,Sinus rhythm,Nonspecific ST abnormality
B,3,2026-01-02 08:30,Sinus tachycardia,Consider acute inferior infarct
B,4,2026-01-02 08:33,Sinus tachycardia,Consider acute inferior infarct
C,5,2026-01-03 21:10,Atrial fibrillation,
C,6,2026-01-03 21:15,Sinus rhythm,
"""
pathlib.Path("toy.csv").write_text(toy)
ecgs = ecgflip.read_csv("toy.csv")
for label in ("acute-infarct", "atrial-fibrillation"):
    r = ecgflip.persistence(ecgs, label)
    print(f"{label:20} {r.lost} of {r.patients} lost, 95% interval {r.low:.0%} to {r.high:.0%}")
pathlib.Path("toy.csv").unlink()'''),
    md("""## 3. The tool on real ECGs

[PTB-XL](https://physionet.org/content/ptb-xl/) is a German archive from 1989 to 1996, and [PTB-XL+](https://physionet.org/content/ptb-xl-plus/) adds the codes of the Marquette 12SL program (both CC BY 4.0). Repeats within ten minutes are rare there, so the intervals are wide. The label can be any regular expression, which lets us use the program's own codes."""),
    code("""base = "https://physionet-open.s3.amazonaws.com/"
who = pd.read_csv(base + "ptb-xl/1.0.3/ptbxl_database.csv", usecols=["ecg_id", "patient_id", "recording_date"])
said = pd.read_csv(base + "ptb-xl-plus/1.0.1/labels/12sl_statements.csv", usecols=["ecg_id", "statements"])
ptb = who.merge(said, on="ecg_id").rename(columns={"patient_id": "subject_id", "ecg_id": "study_id", "recording_date": "ecg_time", "statements": "report_0"})
ptb.to_csv("ptb.csv", index=False)
real = ecgflip.read_csv("ptb.csv"); pathlib.Path("ptb.csv").unlink()
rows = []
for name, pattern in {"Sinus bradycardia": r"'SBRAD'", "Inferior infarct": r"'IMI'", "Atrial fibrillation": r"'AFIB'", "Right bundle branch block": r"'RBBB'", "Normal ECG": r"'NML'"}.items():
    r = ecgflip.persistence(real, pattern)
    rows.append({"code": name, "patients": r.patients, "lost": r.lost, "share": f"{r.share:.0%}" if r.patients else "", "95% interval": f"{r.low:.0%} to {r.high:.0%}" if r.patients else ""})
print(f"{len(real):,} ECGs"); pd.DataFrame(rows).set_index("code")"""),
    md(f"""## 4. The answer

{clip("patients", "A round field of garnets, one per patient. Some break into light dust")}

MIMIC-IV-ECG holds the machine statements of a hospital in Boston. The rules were registered before these patients were opened. The dashed line is the bar we had set, 25%."""),
    code("""n = E["n"]
display(pd.DataFrame({"count": {"ECGs": n["ecg"], "patients": n["patients"], "pairs within ten minutes": n["pairs"], "patients whose first ECG named an acute infarct": E["primary"]["n"], "of whom lost the statement": E["primary"]["k"]}}).style.format("{:,}"))
s, g = E["sens"], E["longer"]
shares([("All patients", E["primary"], RUBY), ("No quality remark", s["clean"], ROSE), ("Clean and steady", s["stable"], ROSE), ("Same machine", s["same_cart"], ROSE), ("Red banner", s["banner_first"], ROSE),
        ("10 to 30 minutes", g["10_30min"], IVORY), ("30 minutes to 2 hours", g["30_120min"], IVORY), ("2 to 24 hours", g["2_24h"], IVORY)], "How often the statement was gone", "patients, %", 25)"""),
    md(f"""## 5. Where it went

{clip("fate", "Four glass jars filling with beads, one bead per patient")}"""),
    code("""f = E["fate"]
shares([("Still an acute infarct", f["kept"], RUBY), ("Injury or recent infarct", f["injury_or_recent"], ROSE), ("Older infarct or ischaemia", f["other_ischaemia_or_infarct"], ROSE), ("None of these", f["none"], IVORY)], "What the second ECG said", "patients, %")"""),
    md(f"""## 6. Other statements

{clip("others", "Seven glass columns filled to the share of patients who lost each statement")}"""),
    code("""names = {"af": "Atrial fibrillation", "lbbb": "Left bundle branch block", "rbbb": "Right bundle branch block", "longqt": "Prolonged QT", "oldmi": "Old infarct", "lvh": "Left ventricular hypertrophy"}
rows = [("Acute infarct", E["primary"], RUBY)] + [(v, E["labels"][k], ROSE) for k, v in names.items()]
shares(sorted(rows, key=lambda r: -r[1]["p"]), "Every kind of line can vanish", "patients who lost the statement, %")"""),
    md("## 7. Did the heart change, or only the reading?\n\nWe measured the ST level in the waveforms themselves. One small square on ECG paper is 100 µV."),
    code("""W, H = E["wave"], E["st"]
if W and H:
    edges = [1000 * x for x in H["edges_mV"]] + [640]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for g, name, c in (("none", "no statement on either ECG", SMOKE), ("kept", "statement kept", ROSE), ("lost", "statement lost", RUBY)):
        total, run = H[g]["n"], [0]
        for x in H[g]["dmax"]: run.append(run[-1] + 100 * x / total)
        ax.step(edges, run, where="post", color=c, lw=2.4, label=f"{name}, {total:,} patients")
    ax.axvline(100, color=IVORY, ls=(0, (5, 4)), lw=1); ax.set(xlabel="largest ST change in any lead, µV", ylabel="patients, %", ylim=(0, 101), xlim=(0, 620)); ax.legend(frameon=False, labelcolor=IVORY, loc="lower right")
    ax.set_title("How far the ST segment moved between the two ECGs"); plt.show()
    k = W["share_dmax_below_0.1mV_lost"]; print(f"{100 * k['p']:.0f}% of lost statements came with no lead moving by a small square (95% interval {100 * k['lo']:.0f} to {100 * k['hi']:.0f})")"""),
    md("""## 8. Your own archive

A CSV with one row per ECG is enough. Change the column names if yours differ.

```bash
pip install ecgflip
ecgflip my_ecgs.csv --patient mrn --time recorded_at --text statement_
```

A lost statement is inconsistent. It was not necessarily wrong, because these data hold no final diagnosis and ischaemia can come and go within minutes. This is a research tool and gives no advice on patients.

MIMIC-IV-ECG is by Gow and colleagues, ODbL 1.0, [doi 10.13026/4nqg-sb35](https://doi.org/10.13026/4nqg-sb35)."""),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"colab": {"provenance": [], "toc_visible": True}, "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}})
for i, c in enumerate(nb.cells):
    c["id"] = f"ecgflip-{i:02d}"
    if c.cell_type == "code" and "def shares" in c.source:
        c.metadata["cellView"] = "form"
        c.source = "#@title Colours and one chart function\n" + c.source
os.environ["PYTHONPATH"] = str(ROOT / "src")
links = {}
if len(sys.argv) > 1:  # read local copies during this run only, the saved cells keep the public addresses
    folder = Path(sys.argv[1]).resolve().as_posix()
    links = {'base + "ptb-xl/1.0.3/ptbxl_database.csv"': f'"{folder}/ptb-xl_ptbxl_database.csv"', 'base + "ptb-xl-plus/1.0.1/labels/12sl_statements.csv"': f'"{folder}/12sl_statements.csv"'}
    for c in nb.cells:
        for a, b in links.items():
            c.source = c.source.replace(a, b)
NotebookClient(nb, timeout=240, resources={"metadata": {"path": str(ROOT)}}).execute()
for c in nb.cells:
    c.metadata.pop("execution", None)
    for a, b in links.items():
        c.source = c.source.replace(b, a)
text = nbf.writes(nb)
assert "C:\\\\" not in text and "Users" not in text, "a local path leaked into the notebook"
(ROOT / "ecgflip.ipynb").write_text(text + "\n", encoding="utf-8")
print("ecgflip.ipynb", f"{len(text) / 1e6:.1f} MB", sum(len(c.get("outputs", [])) for c in nb.cells), "outputs")
