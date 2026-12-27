"""Descriptive only: PTB-XL pairs within 10 minutes with 12SL statements from PTB-XL+. Alarm = code STEMI, or AC (acute) attached to an infarct."""
import pandas as pd,ast,json
a=pd.read_csv('data/ptbxl/12sl_statements.csv',usecols=['ecg_id','statements']);a['s']=a.statements.map(ast.literal_eval);a['alarm']=a.s.map(lambda s:'STEMI' in s or 'AC' in s)
d=pd.read_csv('data/ptbxl/ptb-xl_ptbxl_database.csv',usecols=['ecg_id','patient_id','recording_date']).merge(a,on='ecg_id');d['t']=pd.to_datetime(d.recording_date);d=d.sort_values(['patient_id','t','ecg_id'])
g=d.groupby('patient_id');d['t0']=g.t.shift();d['al0']=g.alarm.shift();P=d[(d.t-d.t0).dt.total_seconds().div(60).between(0,10)];A=P[P.al0==True].drop_duplicates('patient_id')
R=dict(ecg=len(d),alarm_ecg=int(d.alarm.sum()),pairs=len(P),pair_patients=int(P.patient_id.nunique()),alarm_first=len(A),lost=int((~A.alarm).sum()),gained=int((P[P.al0==False].alarm).sum()))
json.dump(R,open('hasil/results_ptbxl.json','w'));print(R)
