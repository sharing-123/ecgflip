# Protocol: persistence of computer-generated acute infarction statements on a repeat ECG within 10 minutes
Version 1.0. Registration type: secondary data analysis. Guidelines: GRRAS and STROBE.

## Question
When an ECG machine prints a statement naming an acute infarct, how often is that statement absent from the patient's next ECG recorded within 10 minutes, and what separates statements that persist from those that do not?

## Data and what has already been seen
- MIMIC-IV-ECG v1.0 (doi 10.13026/4nqg-sb35, ODbL), `machine_measurements.csv`, 182,674,683 bytes, sorted by patient.
- **Seen (pilot, exploratory):** the first 42 MB, 183,302 ECGs of 36,929 patients after removing the truncated last patient. All definitions, the model and the ST method were built here. Pilot estimate: 60 of 152 patients, 39.5% (95% CI 31.6 to 47.4).
- **Locked (confirmatory):** every patient after subject 12305811. Not downloaded, opened or summarised at the time of registration. File size and public documentation are known.
- Pilot waveforms: downloading at the time of freezing; 22 pairs had been measured to check that the code runs.
- PTB-XL v1.0.3 with PTB-XL+ v1.0.1 12SL statements: the index was used only to count pairs (78 within 10 minutes). Statements not opened. Too few pairs for inference; descriptive only.
- Harvard-Emory ECG Database: not accessed. If credentialed access is granted it will be registered as a separate external validation with the same code.

## Definitions (code: `ecglib.py`)
Each printed statement is graded. 3 = names an acute infarct, including "consider", "possible" and "probable" (all 95 grade 3 pilot statements were read by hand). 2 = injury, recent infarct, acute ischaemia, or ST elevation with no benign reading. 1 = other infarct or ischaemia wording. 0 = none. An ECG is an **alarm** if any statement is grade 3. New wordings in the locked data are graded by the same code and never re-graded; a list is published.
Exact duplicates (same patient, time, text, measurements) are collapsed. ECGs without any machine analysis are removed before pairing. Times have one-minute resolution; same-minute pairs keep `study_id` order.
A pair is two consecutive analysed ECGs of one patient 0 to 10 minutes apart. One pair per patient: the earliest whose first ECG is an alarm.

## Primary outcome
Proportion of patients whose second ECG carries no grade 3 statement. 95% CI: percentile bootstrap over patients, 10,000 resamples, seed 20261227.
**H1 is supported if the lower limit exceeds 25%.** Expected n about 500.

## Secondary hypotheses (Holm-adjusted, family of four; two-sided alpha 0.05)
- S1. Among clean pairs with axis change below 15 degrees, rate change below 10/min and QRS change of at most 10 ms, more than 15% are lost (exact binomial).
- S2. Lost exceeds gained among discordant pairs, first discordant pair per patient (exact binomial, 0.5).
- S3. The frozen persistence model (`model_frozen.json`, pilot cross-validated AUC 0.557, apparent 0.681) has AUC above 0.5 (Mann-Whitney).
- S4. Maximal ST level on the first ECG is higher in persisting than in lost alarms (Mann-Whitney).

## Descriptive and sensitivity analyses
Fate of lost alarms (grade 2, 1, 0). Clean pairs, same cart, no same-minute pairs, banner statement only, 0-2, 3-5 and 6-10 minutes, all pairs with patient clustering, longer intervals. Persistence of atrial fibrillation, bundle branch block, long QT, old infarct and hypertrophy statements as references. QTc of 500 ms or more falling below 500. Return of a lost alarm on a third ECG.
Selection: the repeat rate after alarm and non-alarm ECGs, and the rate of new alarms after non-alarm and after normal ECGs.
Waveforms: median beat, ST at QRS end + 20 ms against the pre-QRS level (`s07_st.py`); change in ST in lost, persisting and randomly sampled no-alarm pairs; share of lost alarms with every lead changing by less than 0.1 mV.

## Limits accepted in advance
No final diagnosis is available, so a lost statement is called inconsistent, never false. Repeats are ordered by clinicians, not at random. Ischaemia can change in minutes. One hospital; vendor is not recorded per ECG.
## Rules
The locked file is opened once. No definition, threshold or model changes afterwards. Any deviation is logged in `AMANDEMEN.md`, stating whether results had been seen.
