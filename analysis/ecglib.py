"""Shared definitions for Topic 3. Frozen with the protocol; do not edit afterwards."""
import re, numpy as np, pandas as pd
ROOT=r'D:\Project\riset-emergensi-kardio'
PILOT=ROOT+r'\data\mimic\mm_22persen_pertama.csv'
# --- grade 3: the machine names an acute infarct
ACUTE=re.compile(r"consider acute st elevation mi|(?:consider|possible|probable|probably|possibly|suggests?|^|\*\*\* ?)\s*acute\b[a-z/ +]*\binfarct|\binfarct(?:ion)?\b.*\bacute\b|\bacute (?:mi|stemi)\b|\bstemi\b|st elevation mi\b")
BANNER=re.compile(r"consider acute st elevation mi")
# --- grade 2: injury, recent infarct, acute ischaemia, or ST elevation without a benign reading
SUB=re.compile(r"\binjury\b|\brecent\b|acute ischemia|st elev")
BENIGN=re.compile(r"repol|normal variant|pericarditis|due to lvh|minimal st|borderline st")
# --- grade 1: any other infarct or ischaemia wording
OTHER=re.compile(r"infarct|ischemi")
NOANALYSIS=re.compile(r"unsuitable for analysis - please|all 12 leads are missing|no further analysis|technically unsatisfactory|analysis (?:not|error)|no ecg analysis")
QUALITY=re.compile(r"data quality|unsuitable for analysis|reversal|reversed|artifact|missing|measurement error|unsatisfactory|misplac|incomplete analysis")
def grade(s):
    s=s.lower().strip()
    if ACUTE.search(s): return 3
    if SUB.search(s) and not BENIGN.search(s): return 2
    if OTHER.search(s): return 1
    return 0
LAB={'af':r"atrial fibrillation|atrial fib",'lbbb':r"(?<!incomplete )left bundle branch block|(?<!incomplete )\blbbb\b",'rbbb':r"(?<!incomplete )right bundle branch block|(?<!incomplete )\brbbb\b",'longqt':r"prolonged qt|long qtc",'oldmi':r"infarct.*age undetermined|infarct.*\bold\b|\bold\b.*infarct",'lvh':r"left ventricular hypertrophy|\blvh\b"}
LAB={k:re.compile(v) for k,v in LAB.items()}
def code(d):
    """Add one row of codes per ECG. Works on unique statements, so it is fast."""
    r=[c for c in d.columns if c.startswith('report_')]
    L=d[r].stack().dropna().str.strip(); L=L[L!='']
    u=pd.Series(L.unique()); low=u.str.lower()
    T=pd.DataFrame({'g':u.map(grade).values,'banner':low.map(lambda s:bool(BANNER.search(s))).values,
      'noan':low.map(lambda s:bool(NOANALYSIS.search(s))).values,'qual':low.map(lambda s:bool(QUALITY.search(s))).values,
      **{k:low.map(lambda s,v=v:bool(v.search(s))).values for k,v in LAB.items()}},index=u.values)
    M=T.loc[L.values].set_axis(L.index.get_level_values(0)).groupby(level=0).max()
    o=d.drop(columns=r).join(M); o['nst']=L.groupby(level=0).size(); o['nst']=o.nst.fillna(0)
    o['text']=L.groupby(level=0).agg(' | '.join)
    o['noan']=o.noan.fillna(True).astype(bool)|(o.nst==0)
    for k in ['banner','qual',*LAB]: o[k]=o[k].fillna(False).astype(bool)
    o['g']=o.g.fillna(0).astype(int); o['alarm']=o.g==3
    o['t']=pd.to_datetime(o.ecg_time,errors='coerce')
    for c in ['rr_interval','p_onset','p_end','qrs_onset','qrs_end','t_end','p_axis','qrs_axis','t_axis']:
        o[c]=pd.to_numeric(o[c],errors='coerce'); o.loc[~o[c].between(-400,5000),c]=np.nan
    o['hr']=(60000/o.rr_interval.where(o.rr_interval>0)); o['qrsd']=o.qrs_end-o.qrs_onset; o['qt']=o.t_end-o.qrs_onset
    o['qtc']=o.qt+154*(1-o.rr_interval/1000)
    return o
MEAS=['rr_interval','p_onset','p_end','qrs_onset','qrs_end','t_end','p_axis','qrs_axis','t_axis']
def load(path,drop_last=False):
    d=pd.read_csv(path,dtype=str,encoding_errors='replace',on_bad_lines='skip')
    if drop_last:   # truncated download: the last patient may be incomplete
        d=d.iloc[:-1]; d=d[d.subject_id!=d.subject_id.iloc[-1]]
    return code(d.reset_index(drop=True))
def pairs(o,lo=0,hi=10):
    """Adjacent ECG pairs of one patient, interval lo..hi minutes inclusive.
    Exact duplicates (same time, text and measurements) are one recording and are collapsed first.
    ECGs that the machine did not analyse are removed before pairing."""
    o=o.dropna(subset=['t'])
    o=o[~o.duplicated(['subject_id','t','text',*MEAS])]
    o=o[~o.noan].sort_values(['subject_id','t','study_id'],kind='stable')
    g=o.groupby('subject_id'); a=g.shift(); 
    P=o.add_suffix('2').join(a.drop(columns=['subject_id'],errors='ignore').add_suffix('1')).rename(columns={'subject_id2':'subject_id'})
    P['dt']=(P.t2-P.t1).dt.total_seconds()/60
    P=P[P.dt.between(lo,hi)].copy()
    for c in ['alarm','banner','qual',*LAB]: P[c+'1']=P[c+'1'].astype(bool)
    P['dax']=((P.qrs_axis2-P.qrs_axis1+180)%360-180).abs(); P['dhr']=(P.hr2-P.hr1).abs(); P['dqrs']=(P.qrsd2-P.qrsd1).abs()
    P['clean']=~P.qual1&~P.qual2; P['stable']=P.clean&(P.dax<15)&(P.dhr<10)&(P.dqrs<=10)
    P['samecart']=P.cart_id1==P.cart_id2
    return P
def first_per_patient(P): return P.sort_values(['subject_id','t2']).drop_duplicates('subject_id')
def boot(x,B=10000,seed=20261227):
    x=np.asarray(x,float); n=len(x)
    if n==0: return (np.nan,)*3
    r=np.random.default_rng(seed); k=r.binomial(n,x.mean(),B)/n   # patient bootstrap of a proportion, one row per patient
    return x.mean(),*np.percentile(k,[2.5,97.5])
