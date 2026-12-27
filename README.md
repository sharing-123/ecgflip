<p align="center"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/banner.webp" width="100%" alt="ecgflip, a heart in a glass sphere between a field of garnets and two engraved sheets of glass"></a></p>

<h1 align="center">ecg<em>flip</em></h1>

<p align="center"><em>The machine wrote acute infarct. Would it write that again five minutes later?</em></p>

<p align="center">
  <a href="https://sharing-123.github.io/ecgflip/"><img src="https://img.shields.io/badge/Walk_it-in_3D-ff5f7d?style=for-the-badge&labelColor=14060b" alt="Open the 3D zoom"></a>
  <a href="https://colab.research.google.com/github/sharing-123/ecgflip/blob/main/ecgflip.ipynb"><img src="https://img.shields.io/badge/Open_in-Colab-e8a98f?style=for-the-badge&labelColor=14060b&logo=googlecolab&logoColor=e8a98f" alt="Open the notebook in Colab"></a>
  <a href="https://osf.io/dhv39"><img src="https://img.shields.io/badge/Protocol-OSF-f6ebdd?style=for-the-badge&labelColor=14060b" alt="The registered protocol"></a>
  <a href="https://doi.org/10.5281/zenodo.25680488"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25680488-e8a98f?style=for-the-badge&labelColor=14060b" alt="The archived release on Zenodo"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11+-8c4a52?style=for-the-badge&labelColor=14060b" alt="Python 3.11 or newer"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Licence-MIT-8c4a52?style=for-the-badge&labelColor=14060b" alt="MIT licence"></a>
</p>

<p align="center"><a href="#what-we-found">Findings</a> &nbsp;·&nbsp; <a href="https://sharing-123.github.io/ecgflip/">3D zoom</a> &nbsp;·&nbsp; <a href="https://colab.research.google.com/github/sharing-123/ecgflip/blob/main/ecgflip.ipynb">Notebook</a> &nbsp;·&nbsp; <a href="#try-it-on-your-own-ecgs">Use it</a> &nbsp;·&nbsp; <a href="#what-it-cannot-tell-you">Limits</a> &nbsp;·&nbsp; <a href="#repeat-the-study">Repeat it</a> &nbsp;·&nbsp; <a href="#cite">Cite</a></p>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
  <img src="assets/stats-dark.svg" width="100%" alt="616,694 ECGs, 536 patients whose first ECG named an acute infarct, 51% lost it within ten minutes, 33% lost it although the trace was clean and steady">
</picture>

<p align="center"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/journey.webp" width="100%" alt="One continuous zoom from an emergency bay through the electrodes, the heart and a sodium channel to the results"></a></p>
<p align="center"><sub>One zoom without a cut, from the bed to a sodium channel and on to the results. <a href="https://sharing-123.github.io/ecgflip/">Scroll through it yourself</a>, on a phone too.</sub></p>

```bash
pip install ecgflip
```

An ECG machine prints its own reading before a doctor sees the trace. `ecgflip` takes an archive of such readings, finds patients who were recorded again within minutes, and counts the statements that are gone on the second recording. It needs a CSV and nothing else.

## What we found

<p align="center"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/patients.webp" width="100%" alt="A round field of garnets, one for each patient. About half of them break into light dust"></a></p>

In 536 patients of a Boston hospital the first ECG named an acute infarct and another ECG followed within ten minutes. On that second ECG the statement was gone in 274 of them, 51.1% (46.8 to 55.4). We had written down beforehand that anything clearly above 25% would count as a real problem.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/forest-light.svg">
  <img src="assets/forest-dark.svg" width="100%" alt="Share of patients who lost the statement, for all patients, for cleaner pairs and for longer gaps">
</picture>

Cleaner recordings did better, though a third of the statements disappeared even when axis, rate and QRS width had not changed. The length of the wait made little difference during the first half hour.

We also measured the ST segment in the waveforms of 1,124 pairs. In 57% of the lost statements at least one lead had moved by a full small square or more, against 32% when the statement stayed and 10% in patients who never had one. Lost statements had also started lower, at 0.15 mV against 0.23 mV. So the machine was often reacting to a trace that really had changed, and we cannot tell whether the electrodes or the heart had moved.

<table><tr>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/fate.webp" width="100%" alt="Four glass jars filling with beads, one per patient"></a><br><sub>What the second ECG said instead. In 22% of patients it mentioned neither infarction nor ischaemia.</sub></td>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/checks.webp" width="100%" alt="Five columns of garnet rising past a pale shelf at 25 percent"></a><br><sub>The same count in cleaner pairs, on the same machine, and for the red banner alone.</sub></td>
</tr><tr>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/minutes.webp" width="100%" alt="Six columns, higher after longer gaps"></a><br><sub>After 2 to 24 hours the loss is 69%, but by then the heart itself may have changed.</sub></td>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/others.webp" width="100%" alt="Seven columns for seven kinds of statement, and a box that grades a typed sentence"></a><br><sub>Other statements vanish as well. The box on the page grades any sentence you type.</sub></td>
</tr></table>

| Statement on the first ECG | Lost on the next | Share and 95% interval |
|:--|--:|:--|
| Acute infarct | 274 of 536 | 51.1% (46.8 to 55.4) |
| Prolonged QT | 242 of 552 | 43.8% (39.7 to 48.0) |
| Atrial fibrillation | 608 of 1,545 | 39.4% (37.0 to 41.8) |
| Left ventricular hypertrophy | 274 of 1,005 | 27.3% (24.5 to 30.0) |
| Old infarct | 451 of 2,012 | 22.4% (20.6 to 24.2) |
| Right bundle branch block | 171 of 810 | 21.1% (18.3 to 23.9) |
| Left bundle branch block | 61 of 293 | 20.8% (16.4 to 25.6) |

Two results were weaker than we had hoped. A model built on what the machine printed on the first ECG could barely tell which statements would last (AUC 0.56). And a smaller pilot, on which all the rules were built, had shown a loss of 39.5%, so expect the figure to differ between places.

## Why a sentence can flip

<table><tr>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/chest.webp" width="100%" alt="A glass figure with ten electrodes, pulses running along the wires"></a><br><sub>Ten electrodes are stuck on by hand, and a small shift changes the trace.</sub></td>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/heart.webp" width="100%" alt="A heart inside a glass sphere, crossed by a wave of light"></a><br><sub>The machine measures the segment that follows each wave of excitation.</sub></td>
</tr><tr>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/channel.webp" width="100%" alt="A sodium channel in a cell membrane with ions passing through"></a><br><sub>The signal starts with sodium entering through channels like this one.</sub></td>
<td width="50%"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/sheets.webp" width="100%" alt="Two engraved sheets of glass sliding over each other"></a><br><sub>A fixed limit turns a smooth measurement into a yes or a no.</sub></td>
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
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#3a0d1b", "primaryTextColor": "#f6ebdd", "primaryBorderColor": "#e8a98f", "lineColor": "#c98a72", "fontFamily": "Georgia"}}}%%
flowchart LR
  A[CSV of ECGs] --> B[Drop copies and<br>unread traces]
  B --> C[Pair each ECG with<br>the next within 10 min]
  C --> D[Grade every<br>statement 0 to 3]
  D --> E[Keep the earliest<br>pair per patient]
  E --> F[Count what was lost,<br>with a 95% interval]
```

## What it cannot tell you

There is no final diagnosis in these data. A lost statement is inconsistent, and it may still have been right, because ischaemia can come and go in minutes. Doctors decided who was recorded again, and only 6% of ECGs with such a statement were repeated within ten minutes. All patients come from one hospital, and the archive does not say which make of machine recorded which ECG. The rules read English statements from Burdick, Spacelabs, Philips and GE machines and have not been checked on others.

This is a research tool. It gives no advice about any patient, and a missing line on a second ECG does not rule out an infarct.

## Repeat the study

The protocol, the code and the model were hashed and [submitted to OSF](https://osf.io/dhv39) before the confirmatory data were downloaded. [`analysis`](analysis) holds those scripts byte for byte, and [`results`](results) every aggregate they produced, including the list of all graded sentences. The [notebook](https://colab.research.google.com/github/sharing-123/ecgflip/blob/main/ecgflip.ipynb) redraws the results and runs the package on a second open archive.

```bash
git clone https://github.com/sharing-123/ecgflip
cd ecgflip
pip install -e ".[test]"
pytest
```

<p align="center"><a href="https://sharing-123.github.io/ecgflip/"><img src="assets/phone.webp" width="300" alt="The same zoom on a phone"></a></p>

## Cite

Rafi MA. *ecgflip: ECG machine statements that vanish on the next recording.* Version 0.1.0, 2026. https://doi.org/10.5281/zenodo.25680488 GitHub turns [CITATION.cff](CITATION.cff) into other formats.

The ECGs are from [MIMIC-IV-ECG](https://doi.org/10.13026/4nqg-sb35) by Gow and colleagues, under the Open Database License. The files in [`results`](results) derive from it and carry the same licence. The body and the heart come from the [HuBMAP Human Reference Atlas](https://humanatlas.io/3d-reference-library), CC BY 4.0, recoloured. The code is under the [MIT licence](LICENSE).
