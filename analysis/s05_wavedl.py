"""Fetch only the selected waveforms. At most 8 connections, resumable."""
import sys,os,time,urllib.request as u,concurrent.futures as c,pandas as pd
W=pd.read_parquet(f'hasil/wavepairs_{sys.argv[1]}.parquet');J=set()
for s in '12':
    for p,q in zip(W.subject_id,W['study_id'+s]):
        for e in('hea','dat'):J.add(f'files/p{p[:4]}/p{p}/s{q}/{q}.{e}')
def g(f):
    o='data/wave/'+os.path.basename(f)
    if os.path.exists(o):return 1
    for i in range(6):
        try:
            x=u.urlopen(u.Request('https://physionet.org/files/mimic-iv-ecg/1.0/'+f,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
            if f.endswith('dat') and len(x)!=120000: raise ValueError(len(x))
            open(o+'.p','wb').write(x);os.replace(o+'.p',o);return 1
        except Exception as e:err=e;time.sleep(2)
    print('FAIL',f,err,flush=True);return 0
os.makedirs('data/wave',exist_ok=True)
with c.ThreadPoolExecutor(8) as x:r=list(x.map(g,sorted(J)))
print('files',sum(r),'of',len(J))
