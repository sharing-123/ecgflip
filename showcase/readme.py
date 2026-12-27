"""Writes README.md. Every result in it is read from docs/evidence.json."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = json.loads((ROOT / "docs/evidence.json").read_text(encoding="utf-8"))
DOI = os.environ.get("ZENODO_DOI", "10.5281/zenodo.25680488")
n, p, s, g, f, L, W = E["n"], E["primary"], E["sens"], E["longer"], E["fate"], E["labels"], E["wave"]
pc = lambda e: f'{100 * e["p"]:.0f}%'
ci = lambda e: f'{100 * e["p"]:.1f}% ({100 * e["lo"]:.1f} to {100 * e["hi"]:.1f})'
row = lambda name, e: f'| {name} | {e["k"]:,} of {e["n"]:,} | {ci(e)} |'
SITE, REPO = "https://sharing-123.github.io/ecgflip/", "https://github.com/sharing-123/ecgflip"
COLAB = "https://colab.research.google.com/github/sharing-123/ecgflip/blob/main/ecgflip.ipynb"
badge = lambda left, right, colour, alt, link, extra="": f'  <a href="{link}"><img src="https://img.shields.io/badge/{left}-{right}-{colour}?style=for-the-badge&labelColor=14060b{extra}" alt="{alt}"></a>'
clip = lambda name, alt: f'<p align="center"><a href="{SITE}"><img src="assets/{name}.webp" width="100%" alt="{alt}"></a></p>'
half = lambda name, alt, words: f'<td width="50%"><a href="{SITE}"><img src="assets/{name}.webp" width="100%" alt="{alt}"></a><br><sub>{words}</sub></td>'
plate = lambda name, alt: f'<picture>\n  <source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">\n  <img src="assets/{name}-dark.svg" width="100%" alt="{alt}">\n</picture>'
wave = ""
if W:
    share = lambda group: f'{100 - round(100 * W["share_dmax_below_0.1mV_" + group]["p"])}%'
    kept, lost = (f"{v:.2f} mV" for v in W["S4_first_ST_kept_vs_lost"]["median"])
    wave = f'\n\nWe also measured the ST segment in the waveforms of {W["measurable"]:,} pairs. In {share("lost")} of the lost statements at least one lead had moved by a full small square or more, against {share("kept")} when the statement stayed and {share("none")} in patients who never had one. Lost statements had also started lower, at {lost} against {kept}. So the machine was often reacting to a trace that really had changed, and we cannot tell whether the electrodes or the heart had moved.'
badges = "\n".join([badge("Walk_it", "in_3D", "ff5f7d", "Open the 3D zoom", SITE), badge("Open_in", "Colab", "e8a98f", "Open the notebook in Colab", COLAB, "&logo=googlecolab&logoColor=e8a98f"),
                    badge("Protocol", "OSF", "f6ebdd", "The registered protocol", "https://osf.io/dhv39"), badge("DOI", DOI.replace("/", "%2F"), "e8a98f", "The archived release on Zenodo", f"https://doi.org/{DOI}"), badge("Python", "3.11+", "8c4a52", "Python 3.11 or newer", "pyproject.toml"), badge("Licence", "MIT", "8c4a52", "MIT licence", "LICENSE")])
cite_doi = f" https://doi.org/{DOI}" if DOI else ""

text = f'''<p align="center"><a href="{SITE}"><img src="assets/banner.webp" width="100%" alt="ecgflip, a heart in a glass sphere between a field of garnets and two engraved sheets of glass"></a></p>

<h1 align="center">ecg<em>flip</em></h1>

<p align="center"><em>The machine wrote acute infarct. Would it write that again five minutes later?</em></p>

<p align="center">
{badges}
</p>

<p align="center"><a href="#what-we-found">Findings</a> &nbsp;·&nbsp; <a href="{SITE}">3D zoom</a> &nbsp;·&nbsp; <a href="{COLAB}">Notebook</a> &nbsp;·&nbsp; <a href="#try-it-on-your-own-ecgs">Use it</a> &nbsp;·&nbsp; <a href="#what-it-cannot-tell-you">Limits</a> &nbsp;·&nbsp; <a href="#repeat-the-study">Repeat it</a> &nbsp;·&nbsp; <a href="#cite">Cite</a></p>

{plate("stats", f"{n['ecg']:,} ECGs, {p['n']} patients whose first ECG named an acute infarct, {pc(p)} lost it within ten minutes, {pc(s['stable'])} lost it although the trace was clean and steady")}

{clip("journey", "One continuous zoom from an emergency bay through the electrodes, the heart and a sodium channel to the results")}
<p align="center"><sub>One zoom without a cut, from the bed to a sodium channel and on to the results. <a href="{SITE}">Scroll through it yourself</a>, on a phone too.</sub></p>

```bash
pip install ecgflip
```

An ECG machine prints its own reading before a doctor sees the trace. `ecgflip` takes an archive of such readings, finds patients who were recorded again within minutes, and counts the statements that are gone on the second recording. It needs a CSV and nothing else.

## What we found

{clip("patients", "A round field of garnets, one for each patient. About half of them break into light dust")}

In {p["n"]} patients of a Boston hospital the first ECG named an acute infarct and another ECG followed within ten minutes. On that second ECG the statement was gone in {p["k"]} of them, {ci(p)}. We had written down beforehand that anything clearly above 25% would count as a real problem.

{plate("forest", "Share of patients who lost the statement, for all patients, for cleaner pairs and for longer gaps")}

Cleaner recordings did better, though a third of the statements disappeared even when axis, rate and QRS width had not changed. The length of the wait made little difference during the first half hour.{wave}

<table><tr>
{half("fate", "Four glass jars filling with beads, one per patient", f"What the second ECG said instead. In {pc(f['none'])} of patients it mentioned neither infarction nor ischaemia.")}
{half("checks", "Five columns of garnet rising past a pale shelf at 25 percent", "The same count in cleaner pairs, on the same machine, and for the red banner alone.")}
</tr><tr>
{half("minutes", "Six columns, higher after longer gaps", f"After 2 to 24 hours the loss is {pc(g['2_24h'])}, but by then the heart itself may have changed.")}
{half("others", "Seven columns for seven kinds of statement, and a box that grades a typed sentence", "Other statements vanish as well. The box on the page grades any sentence you type.")}
</tr></table>

| Statement on the first ECG | Lost on the next | Share and 95% interval |
|:--|--:|:--|
{row("Acute infarct", p)}
{row("Prolonged QT", L["longqt"])}
{row("Atrial fibrillation", L["af"])}
{row("Left ventricular hypertrophy", L["lvh"])}
{row("Old infarct", L["oldmi"])}
{row("Right bundle branch block", L["rbbb"])}
{row("Left bundle branch block", L["lbbb"])}

Two results were weaker than we had hoped. A model built on what the machine printed on the first ECG could barely tell which statements would last (AUC {E["model"]["auc"]:.2f}). And a smaller pilot, on which all the rules were built, had shown a loss of 39.5%, so expect the figure to differ between places.

## Why a sentence can flip

<table><tr>
{half("chest", "A glass figure with ten electrodes, pulses running along the wires", "Ten electrodes are stuck on by hand, and a small shift changes the trace.")}
{half("heart", "A heart inside a glass sphere, crossed by a wave of light", "The machine measures the segment that follows each wave of excitation.")}
</tr><tr>
{half("channel", "A sodium channel in a cell membrane with ions passing through", "The signal starts with sodium entering through channels like this one.")}
{half("sheets", "Two engraved sheets of glass sliding over each other", "A fixed limit turns a smooth measurement into a yes or a no.")}
</tr></table>

## Try it on your own ECGs

One row per ECG is enough. Statements may sit in one column, separated by `|`, or in several columns that share a prefix.

```bash
ecgflip my_ecgs.csv --patient mrn --time recorded_at --text statement_ --within 10
```

```python
import ecgflip

ecgs = ecgflip.read_csv("my_ecgs.csv", patient="mrn", time="recorded_at", text="statement_")
r = ecgflip.persistence(ecgs, "acute-infarct")   # or lbbb, long-qt, or any regular expression
print(r.lost, "of", r.patients, r.low, r.high)
r.lost_pairs                                      # the ECGs to pull and look at
```

Ready-made labels are `acute-infarct`, `atrial-fibrillation`, `lbbb`, `rbbb` and `long-qt`. Anything else is read as a regular expression, so a misspelt label simply finds no patients.

```mermaid
%%{{init: {{"theme": "base", "themeVariables": {{"primaryColor": "#3a0d1b", "primaryTextColor": "#f6ebdd", "primaryBorderColor": "#e8a98f", "lineColor": "#c98a72", "fontFamily": "Georgia"}}}}}}%%
flowchart LR
  A[CSV of ECGs] --> B[Drop copies and<br>unread traces]
  B --> C[Pair each ECG with<br>the next within 10 min]
  C --> D[Grade every<br>statement 0 to 3]
  D --> E[Keep the earliest<br>pair per patient]
  E --> F[Count what was lost,<br>with a 95% interval]
```

## What it cannot tell you

There is no final diagnosis in these data. A lost statement is inconsistent, and it may still have been right, because ischaemia can come and go in minutes. Doctors decided who was recorded again, and only {100 * E["repeat_rate"]["after_alarm"]:.0f}% of ECGs with such a statement were repeated within ten minutes. All patients come from one hospital, and the archive does not say which make of machine recorded which ECG. The rules read English statements from Burdick, Spacelabs, Philips and GE machines and have not been checked on others.

This is a research tool. It gives no advice about any patient, and a missing line on a second ECG does not rule out an infarct.

## Repeat the study

The protocol, the code and the model were hashed and [submitted to OSF](https://osf.io/dhv39) before the confirmatory data were downloaded. [`analysis`](analysis) holds those scripts byte for byte, and [`results`](results) every aggregate they produced, including the list of all graded sentences. The [notebook]({COLAB}) redraws the results and runs the package on a second open archive.

```bash
git clone {REPO}
cd ecgflip
pip install -e ".[test]"
pytest
```

<p align="center"><a href="{SITE}"><img src="assets/phone.webp" width="300" alt="The same zoom on a phone"></a></p>

## Cite

Rafi MA. *ecgflip: ECG machine statements that vanish on the next recording.* Version 0.1.0, 2026.{cite_doi} GitHub turns [CITATION.cff](CITATION.cff) into other formats.

The ECGs are from [MIMIC-IV-ECG](https://doi.org/10.13026/4nqg-sb35) by Gow and colleagues, under the Open Database License. The files in [`results`](results) derive from it and carry the same licence. The body and the heart come from the [HuBMAP Human Reference Atlas](https://humanatlas.io/3d-reference-library), CC BY 4.0, recoloured. The code is under the [MIT licence](LICENSE).
'''
(ROOT / "README.md").write_text(text, encoding="utf-8", newline="\n")
print("README.md", len(text))
