"""ST level per lead from a median beat. usage: s07_st.py TAG . Method frozen on pilot waveforms."""
import sys,os,json;sys.path.insert(0,'skrip')
import numpy as np,pandas as pd,wfdb
from scipy.signal import butter,sosfiltfilt,find_peaks
from concurrent.futures import ProcessPoolExecutor
SB=butter(2,[.05,40],'band',fs=500,output='sos');SQ=butter(2,[8,30],'band',fs=500,output='sos')
LEADS=['I','II','III','aVR','aVL','aVF','V1','V2','V3','V4','V5','V6']
def st(study,qrsd,hr):
    """returns ST (mV) at QRS end + 20 ms relative to the pre-QRS level, order LEADS; None if not measurable"""
    try:
        r=wfdb.rdrecord(f'data/wave/{study}');ix=[[n.upper() for n in r.sig_name].index(l.upper()) for l in LEADS]
        x=r.p_signal[:,ix]
    except Exception:return None
    if r.fs!=500 or np.isnan(x).any(0).sum()>2:return None
    bad=np.isnan(x).any(0)|(np.nanstd(x,0)<1e-3);x=np.nan_to_num(x);y=sosfiltfilt(SB,x,axis=0);q=sosfiltfilt(SQ,x[:,~bad],axis=0)
    e=np.sqrt((q**2).sum(1));e=np.convolve(e,np.ones(25)/25,'same')
    rr=60/hr if hr and 25<hr<250 else .8
    pk,_=find_peaks(e,distance=max(int(.6*rr*500),120),height=.35*np.percentile(e,98));pk=pk[(pk>200)&(pk<len(x)-250)]
    if len(pk)<4:return None
    # align on the energy envelope, then keep beats that resemble the median
    m0=np.median([e[p-100:p+100] for p in pk],0);al=[]
    for p in pk:
        s=max(range(-20,21),key=lambda k:np.dot(e[p+k-100:p+k+100],m0));al.append(p+s)
    B=np.stack([y[p-175:p+225] for p in al]);M=np.median(B,0);c=[np.corrcoef(b[75:275].ravel(),M[75:275].ravel())[0,1] for b in B]
    B=B[np.array(c)>.8]
    if len(B)<4:return None
    M=np.median(B,0);w=int(np.clip(qrsd if qrsd==qrsd else 90,60,200)/2)   # QRS width from the machine, in samples
    v=np.sqrt((np.diff(M[:,~bad],axis=0)**2).sum(1));cs=np.r_[0,np.cumsum(v)]
    a=max(range(75,225),key=lambda i:cs[min(i+w,len(v))]-cs[i]);b=a+w     # window holding most spatial velocity
    base=np.median(M[a-15:a-5],0);j=np.median(M[b+8:b+13],0);o=j-base;o[bad]=np.nan
    return o
def one(t):return st(*t)
if __name__=='__main__':
    tag=sys.argv[1];W=pd.read_parquet(f'hasil/wavepairs_{tag}.parquet')
    ok=lambda s:os.path.exists(f'data/wave/{s}.dat') and os.path.exists(f'data/wave/{s}.hea')
    W=W[W.study_id1.map(ok)&W.study_id2.map(ok)].reset_index(drop=True)
    T=[(s,q,h) for k in '12' for s,q,h in zip(W['study_id'+k],W['qrsd'+k],W['hr'+k])]
    with ProcessPoolExecutor(4) as x:R=list(x.map(one,T,chunksize=16))
    n=len(W);nan=np.full(12,np.nan);A=np.array([nan if r is None else r for r in R]);S1,S2=A[:n],A[n:]
    np.savez(f'hasil/st_{tag}.npz',s1=S1,s2=S2,study1=W.study_id1.values.astype(str),study2=W.study_id2.values.astype(str))
    use=[i for i,l in enumerate(LEADS) if l!='aVR'];D=np.abs(S2-S1)[:,use]
    W['ok']=np.isfinite(S1).sum(1).__ge__(10)&np.isfinite(S2).sum(1).__ge__(10)
    with np.errstate(all='ignore'):
        W['st1']=np.where(W.ok,np.nanmax(np.where(np.isfinite(S1),S1,-9)[:,use],1),np.nan);W['dmax']=np.where(W.ok,np.max(np.nan_to_num(D),1),np.nan);W['dmed']=np.where(W.ok,np.median(np.nan_to_num(D),1),np.nan)
    W.to_parquet(f'hasil/wave_{tag}.parquet')
    W['g']=np.where(W.grp=='alarm',np.where(W.alarm2,'kept','lost'),W.grp)
    print(tag,'pairs',n,'measurable',int(W.ok.sum()));print(W[W.ok].groupby('g')[['st1','dmax','dmed']].describe(percentiles=[.25,.5,.75]).T.round(3).to_string() if W.ok.any() else 'none')
