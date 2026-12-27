"""Registered waveform analyses. usage: s11_wave_confirm.py TAG (after s07_st.py TAG)"""
import sys,json;sys.path.insert(0,'skrip')
from ecglib import *
from scipy.stats import mannwhitneyu
W=pd.read_parquet(f'hasil/wave_{sys.argv[1]}.parquet');n0=len(W);W=W[W.ok];A=W[W.grp=='alarm'];K=A[A.alarm2];L=A[~A.alarm2];N=W[W.grp=='none'];R={'pairs':n0,'measurable':len(W)}
def cmp(a,b):
    a,b=np.asarray(a),np.asarray(b);r=np.random.default_rng(20261227);d=[np.median(r.choice(a,len(a)))-np.median(r.choice(b,len(b))) for _ in range(5000)]
    t=mannwhitneyu(a,b);return dict(n=[len(a),len(b)],median=[float(np.median(a)),float(np.median(b))],diff=float(np.median(a)-np.median(b)),lo=float(np.percentile(d,2.5)),hi=float(np.percentile(d,97.5)),auc=float(t.statistic/len(a)/len(b)),p=float(t.pvalue))
R['S4_first_ST_kept_vs_lost']=cmp(K.st1,L.st1);R['dmax_lost_vs_none']=cmp(L.dmax,N.dmax);R['dmax_lost_vs_kept']=cmp(L.dmax,K.dmax)
for k,v in(('lost',L),('kept',K),('none',N)):
    p,l,h=boot(v.dmax<.1);R['share_dmax_below_0.1mV_'+k]=dict(n=len(v),p=p,lo=l,hi=h)
json.dump(R,open(f'hasil/results_wave_{sys.argv[1]}.json','w'),indent=1);print(json.dumps(R,indent=0))
