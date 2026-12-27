"""Persistence model: trained on pilot patients only, then frozen as JSON coefficients."""
import sys,json,hashlib;sys.path.insert(0,'skrip')
from ecglib import *
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold,cross_val_predict,StratifiedKFold
from sklearn.metrics import roc_auc_score
FE=['banner','n3','qual','hr100','wide','tachy','af','oldmi','axisdev']
def feats(P):
    n3=P.text1.map(lambda s:sum(grade(x)==3 for x in s.split(' | ')))
    return pd.DataFrame({'banner':P.banner1*1.,'n3':n3.clip(upper=4)*1.,'qual':P.qual1*1.,'hr100':((P.hr1.fillna(80)-80)/20).clip(-2,5),
     'wide':(P.qrsd1>=120)*1.,'tachy':(P.hr1>=100)*1.,'af':P.af1*1.,'oldmi':P.oldmi1*1.,'axisdev':(~P.qrs_axis1.between(-30,90))*1.})[FE]
if __name__=='__main__':
    P=pairs(pd.read_parquet('hasil/pilot_coded.parquet'));A=first_per_patient(P[P.alarm1]);X=feats(A);y=A.alarm2.astype(int)
    m=X.mean();s=X.std().replace(0,1);Z=(X-m)/s;R=[]
    for C in(.01,.03,.1,.3,1):
        a=[roc_auc_score(y,cross_val_predict(LogisticRegression(C=C,max_iter=2000),Z,y,cv=StratifiedKFold(5,shuffle=True,random_state=i),method='predict_proba')[:,1]) for i in range(20)]
        R.append((np.mean(a),C))
    auc,C=max(R);f=LogisticRegression(C=C,max_iter=2000).fit(Z,y)
    M=dict(features=FE,mean=m.round(6).tolist(),sd=s.round(6).tolist(),coef=f.coef_[0].round(6).tolist(),intercept=round(float(f.intercept_[0]),6),C=C,cv_auc_pilot=round(float(auc),4),n=len(y),persisted=int(y.sum()))
    json.dump(M,open('hasil/model_frozen.json','w'),indent=1);print(R);print(M)
