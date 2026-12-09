import os
import numpy as np
import pandas as pd
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import shap
FEATURES=['amount','oldbalanceOrg','newbalanceOrig','oldbalanceDest','newbalanceDest','type_code']
TYPES={'PAYMENT':0,'TRANSFER':1,'CASH_OUT':2,'DEBIT':3,'CASH_IN':4}
path=os.getenv('PAYSIM_CSV','datasets/paysim.csv')
if os.path.isfile(path):
 d=pd.read_csv(path,usecols=['type','isFraud']+FEATURES[:-1],nrows=int(os.getenv('PAYSIM_ROWS','1000000'))); d['type_code']=d.type.map(TYPES); d=d.dropna(); x=d[FEATURES]; y=d.isFraud; source='PaySim CSV (limited rows)'
else:
 r=np.random.default_rng(42); a=r.lognormal(9,2,6000); b=r.lognormal(10,2,6000); t=r.integers(0,5,6000); y=((a>b*.8)&np.isin(t,[1,2])&(r.random(6000)<.7)).astype(int); x=pd.DataFrame(np.column_stack([a,b,np.maximum(0,b-a),b*.5,b*.5+a,t]),columns=FEATURES); source='Synthetic demo data'
xt,xv,yt,yv=train_test_split(x,y,test_size=.25,stratify=y,random_state=42)
model=XGBClassifier(n_estimators=70,max_depth=4,n_jobs=2,random_state=42,scale_pos_weight=float((yt==0).sum()/max(1,(yt==1).sum()))).fit(xt,yt)
explainer=shap.TreeExplainer(model)
metrics=classification_report(yv,model.predict(xv),output_dict=True,zero_division=0)
def score(values):
 row=pd.DataFrame([values],columns=FEATURES); p=float(model.predict_proba(row)[0,1]); s=explainer.shap_values(row)[0]; return round(p*100,2),dict(zip(FEATURES,map(float,s)))
