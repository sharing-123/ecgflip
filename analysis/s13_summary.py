"""Exact tests for S1-S4 with Holm, characteristics and ST aggregates. usage: s13_summary.py TAG . Definitions come from the frozen code."""
import sys,json,os;sys.path.insert(0,'skrip')
from ecglib import *
from s06_model import feats
from scipy.stats import binomtest,mannwhitneyu
tag=sys.argv[1];R=json.load(open(f'hasil/results_{tag}.json'));o=pd.read_parquet(f'hasil/{tag}_coded.parquet');P=pairs(o);A=P[P.alarm1];F=first_per_patient(A);l=~F.alarm2
s=R['sens']['stable'];T={'S1':binomtest(s['k'],s['n'],.15).pvalue,'S2':R['symmetry']['p']}
M=json.load(open('hasil/model_frozen.json'));p=((feats(F)-np.array(M['mean']))/np.array(M['sd'])).values@np.array(M['coef'])+M['intercept']
u=mannwhitneyu(p[F.alarm2.values],p[l.values]);T['S3']=float(u.pvalue);auc=float(u.statistic/F.alarm2.sum()/l.sum());assert abs(auc-R['model']['auc'])<1e-3
w=f'hasil/results_wave_{tag}.json';W=json.load(open(w)) if os.path.exists(w) else None
if W:T['S4']=W['S4_first_ST_kept_vs_lost']['p']
q=sorted(T,key=T.get);h={};m=0
for i,k in enumerate(q):m=max(m,min(1,(4-i)*T[k]));h[k]=m   # family of four even while S4 is missing
def row(f,name,k=0):
    a,b=[f[x].dropna() for x in(F.alarm2,l)];return dict(name=name,kept=[round(float(x),k) for x in a.quantile([.5,.25,.75])],lost=[round(float(x),k) for x in b.quantile([.5,.25,.75])])
def cnt(f,name):return dict(name=name,kept=[int(f[F.alarm2].sum()),int(F.alarm2.sum())],lost=[int(f[l].sum()),int(l.sum())])
C=[row(F.dt,'Minutes between the two ECGs'),row(F.hr1,'Heart rate, beats/min'),row(F.qrsd1,'QRS duration, ms'),row(F.qtc1,'QTc, ms')]+[cnt(F[c].astype(bool),n) for c,n in(('banner1','Banner statement naming acute MI'),('samecart','Same ECG cart for both recordings'),('clean','No quality remark on either ECG'),('stable','Stable pair (clean, axis, rate and QRS unchanged)'),('af1','Atrial fibrillation or flutter'),('lbbb1','Left bundle branch block'),('rbbb1','Right bundle branch block'),('lvh1','Left ventricular hypertrophy'))]
json.dump(dict(p=T,holm=h,characteristics=C,first=str(o.ecg_time.min())[:4],last=str(o.ecg_time.max())[:4]),open(f'hasil/summary_{tag}.json','w'),indent=1)
if W:
    V=pd.read_parquet(f'hasil/wave_{tag}.parquet');V=V[V.ok];V['g']=np.where(V.grp=='alarm',np.where(V.alarm2,'kept','lost'),V.grp);b=np.arange(0,.62,.02);H={'edges_mV':b.round(2).tolist()}
    for g,x in V.groupby('g'):H[g]=dict(n=len(x),dmax=np.histogram(x.dmax.clip(upper=.619),np.r_[b,.64])[0].tolist(),st1=np.histogram(x.st1.clip(-.1,.619),np.r_[-.1:.0:.02,b,.64])[0].tolist(),dmax_q=x.dmax.quantile([.25,.5,.75]).round(4).tolist(),st1_q=x.st1.quantile([.25,.5,.75]).round(4).tolist())
    json.dump(H,open(f'hasil/st_hist_{tag}.json','w'))
print(tag,'p',{k:f'{v:.3g}' for k,v in T.items()},'holm',{k:f'{v:.3g}' for k,v in h.items()},'auc',round(auc,3))
