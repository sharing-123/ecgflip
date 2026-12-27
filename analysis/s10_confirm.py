"""All registered analyses except waveforms. usage: s10_confirm.py pilot|locked . Same code for both."""
import sys,json;sys.path.insert(0,'skrip')
from ecglib import *
from s06_model import feats
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score,brier_score_loss
tag=sys.argv[1];o=pd.read_parquet(f'hasil/{tag}_coded.parquet');R={}
def pr(x):p,l,h=boot(x);return dict(n=int(len(x)),k=int(np.sum(x)),p=round(p,4),lo=round(l,4),hi=round(h,4))
P=pairs(o);A=P[P.alarm1];N=P[~P.alarm1];F=first_per_patient(A)
R['n']=dict(ecg=len(o),patients=int(o.subject_id.nunique()),not_analysed=int(o.noan.sum()),alarm_ecg=int(o.alarm.sum()),pairs=len(P),pair_patients=int(P.subject_id.nunique()),alarm_pairs=len(A))
R['primary']=pr(~F.alarm2)
R['fate']={k:pr(F.g2==g) for g,k in((3,'kept'),(2,'injury_or_recent'),(1,'other_ischaemia_or_infarct'),(0,'none'))}
S={'clean':A[A.clean],'stable':A[A.stable],'same_cart':A[A.samecart],'exclude_same_minute':A[A.dt>0],'banner_first':A[A.banner1],'d0_2':A[A.dt<=2],'d3_5':A[A.dt.between(3,5)],'d6_10':A[A.dt>=6]}
R['sens']={k:pr(~first_per_patient(v).alarm2) for k,v in S.items()}
B=A[A.banner1];R['banner_lost_banner']=pr(~first_per_patient(B).banner2)
R['all_pairs_cluster']=dict(zip(('p','lo','hi'),(lambda g:(lambda b:(round(float(g['k'].sum()/g['n'].sum()),4),*np.percentile(b,[2.5,97.5]).round(4).tolist()))([(lambda i:g['k'].values[i].sum()/g['n'].values[i].sum())(np.random.default_rng(s).integers(0,len(g),len(g))) for s in range(5000)]))(A.assign(l=~A.alarm2).groupby('subject_id').l.agg(k='sum',n='size'))))
def sel(o,lo,hi):
    Q=pairs(o,lo,hi);Q=Q[Q.alarm1];return pr(~first_per_patient(Q).alarm2)
R['longer']={k:sel(o,a,b) for k,a,b in(('10_30min',10.5,30),('30_120min',30.5,120),('2_24h',120.5,1440))}
D=first_per_patient(P[P.alarm1!=P.alarm2]);k=int(D.alarm1.sum());R['symmetry']=dict(lost=k,gained=int(len(D)-k),p=binomtest(k,len(D)).pvalue)
R['gain_rate']=pr(first_per_patient(N).alarm2)
nm=N.text1.str.lower().str.contains('normal ecg')&~N.text1.str.lower().str.contains('abnormal ecg')
R['gain_after_normal']=pr(first_per_patient(N[nm]).alarm2)
# selection: how often is an alarm ECG repeated at all?
c=o[~o.noan].copy();key=set(P.study_id1);c['rep']=c.study_id.isin(key);R['repeat_rate']=dict(after_alarm=round(float(c.rep[c.alarm].mean()),4),after_no_alarm=round(float(c.rep[~c.alarm].mean()),4))
R['labels']={k:pr(~first_per_patient(P[P[k+'1']])[k+'2']) for k in LAB}
# flicker: after a lost alarm, does it come back on the next ECG within 10 min?
L=A[~A.alarm2][['subject_id','study_id2']];C=P[['study_id1','alarm2','t2']].rename(columns={'study_id1':'study_id2','alarm2':'back','t2':'t3'});L=L.merge(C,on='study_id2');R['returns']=pr(L.drop_duplicates('subject_id').back) if len(L) else None
q=P[P.qtc1.between(300,700)&P.qtc2.between(300,700)];h=first_per_patient(q[q.qtc1>=500]);R['qtc']=dict(median_abs_diff=round(float((q.qtc2-q.qtc1).abs().median()),1),p90=round(float((q.qtc2-q.qtc1).abs().quantile(.9)),1),below500=pr(h.qtc2<500))
M=json.load(open('hasil/model_frozen.json'));Z=(feats(F)-np.array(M['mean']))/np.array(M['sd']);p=1/(1+np.exp(-(Z.values@np.array(M['coef'])+M['intercept'])));y=F.alarm2.values.astype(int)
r=np.random.default_rng(20261227);b=[]
for _ in range(2000):
    i=r.integers(0,len(y),len(y))
    if 0<y[i].sum()<len(y):b.append(roc_auc_score(y[i],p[i]))
R['model']=dict(n=len(y),auc=round(float(roc_auc_score(y,p)),4),lo=round(float(np.percentile(b,2.5)),4),hi=round(float(np.percentile(b,97.5)),4),brier=round(float(brier_score_loss(y,p)),4),brier_ref=round(float(y.mean()*(1-y.mean())),4))
u=pd.Series([s for t in o.text.dropna().unique() for s in t.split(' | ')]).value_counts();g=u.index.map(grade);pd.DataFrame({'statement':u.index,'grade':g}).query('grade>0').sort_values('grade',ascending=False).to_csv(f'hasil/statement_grades_{tag}.csv',index=False)
json.dump(R,open(f'hasil/results_{tag}.json','w'),indent=1,default=float)
for k,v in R.items():print(k,json.dumps(v,default=float))
