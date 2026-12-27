import sys;sys.path.insert(0,'skrip')
from ecglib import *
tag,src=sys.argv[1],sys.argv[2]
P=first_pairs=pairs(pd.read_parquet(src))
A=first_per_patient(P[P.alarm1]);G=first_per_patient(P[~P.alarm1&P.alarm2]);G=G[~G.subject_id.isin(A.subject_id)]
N=first_per_patient(P[~P.alarm1&~P.alarm2]);N=N[~N.subject_id.isin(set(A.subject_id)|set(G.subject_id))].sample(len(A),random_state=20261227)
W=pd.concat([A.assign(grp='alarm'),G.assign(grp='gained'),N.assign(grp='none')]).drop(columns=['text1','text2'])
W.to_parquet(f'hasil/wavepairs_{tag}.parquet');print(W.grp.value_counts().to_dict())
