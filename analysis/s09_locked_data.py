"""Opens the locked part. Run once, only after the OSF registration is submitted."""
import sys;sys.path.insert(0,'skrip')
from ecglib import *
assert sys.argv[1:]==['--osf-submitted']
d=pd.read_csv('data/machine_measurements.csv',dtype=str,encoding_errors='replace',on_bad_lines='skip');p=pd.read_csv(PILOT,usecols=['subject_id'],dtype=str,encoding_errors='replace',on_bad_lines='skip').subject_id
L=d[~d.subject_id.isin(set(p))].reset_index(drop=True);assert L.subject_id.astype(int).min()>12305811
o=code(L);o.to_parquet('hasil/locked_coded.parquet');print('locked ECG',len(o),'patients',o.subject_id.nunique())
