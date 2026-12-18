"Verify the published results against the bundled data snapshot."
from pathlib import Path
import json,hashlib,math
import pandas as pd
import numpy as np
from sklearn.metrics import average_precision_score,roc_auc_score,f1_score,confusion_matrix
base=Path(__file__).resolve().parents[1]
def read(rel):
    return json.loads((base/rel).read_text(encoding="utf-8"))
def close(a,b):
    assert math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-8),(a,b)
raw=base/'data/raw/export.csv'
assert hashlib.sha256(raw.read_bytes()).hexdigest()==raw.with_suffix(".csv.sha256").read_text().split()[0]
r=read('reports/results/results.json')
assert r["profile"]["n_rows"]==560478 and r["cleaning"]["after"]["unique_keys"]==559091
m=pd.read_csv(base/'data/processed/model.csv.gz',parse_dates=["creation_date","completion_date"])
assert len(m)==539458 and m.sr_id.is_unique
assert m.completion_date.isna().sum()==900
assert m.days_to_close.count()==538558 and m.days_to_close.median()==8
assert (m.slow==(m.days_to_close.gt(30)|m.days_to_close.isna())).all()
assert m.ward.dropna().between(1,50).all() and r["inference"]["t3"]["k"]==50
close(m.days_to_close.mean(),r['eda']['mean_days'])
close(m.days_to_close.dropna().gt(30).mean(),r['eda']['share_slow'])
clean=pd.read_csv(base/'data/processed/clean.csv.gz',usecols=['creation_date'],parse_dates=['creation_date'])
counts=clean.creation_date.value_counts().sort_index().asfreq('D',fill_value=0)
for k,n in [(1,"yesterday"),(7,"lag7"),(30,"lag30")]:
    ref=counts.rolling(k).mean().shift(1)
    assert np.allclose(m.creation_date.map(ref),m[n])
print("PASS 1. Checksum, cleaning, targets and all lag windows")
d=m.creation_date
a=d.lt("2015-12-01")
b=d.between("2016-01-01","2016-11-30")
c=d.lt("2016-12-01")
t=d.ge("2017-01-01")
for k,mask in zip(["train","valid","fit","test"],[a,b,c,t]):
    assert int(mask.sum())==r['models']['sizes'][k]
assert d[a].max()+pd.Timedelta(days=30)<d[b].min()
assert d[c].max()+pd.Timedelta(days=30)<d[t].min()
e=pd.read_csv(base/'data/processed/test_scores.csv.gz',parse_dates=['creation_date'])
assert len(e)==103251 and e.creation_date.equals(d[t].reset_index(drop=True))
assert np.array_equal(e.slow,m.loc[t,"slow"])
assert (e.flag==(e.score>=r['models']['cuts']["Boosting"])).all()
B=r["models"]["classification"]["Boosting"]
for measure,fn in [('AUC',roc_auc_score),('AP',average_precision_score)]:
    close(B[measure],fn(e.slow,e.score))
close(B['F1'],f1_score(e.slow,e.flag))
assert list(confusion_matrix(e.slow,e.flag).ravel())==[B[k] for k in ["TN","FP","FN","TP"]]
assert [round(B[k],3) for k in ['AUC','AP','F1']]==[.846,.574,.418]
assert round(r['models']['regression']["Boosting"]['MAE_days'],1)==22.3
assert r["models"]["diagnostics"]["n_test"]==m.loc[t,"days_to_close"].count()==102351
print("PASS 2. Time splits, decision threshold, confusion matrix, scores and regression")
cap=r["models"]["capacity"]
groups=e.groupby("creation_date").slow
assert int((groups.size()//5).sum())==cap['reviewed']==20419
close((groups.mean()*(groups.size()//5)).sum(),cap['expected_month'])
assert cap['found']==6613
months=pd.read_csv(base/'reports/tables/flows.csv',index_col=0)
assert months.loc["2014-05","pending"]==30869
assert (months.pending.diff().iloc[1:]==(months.created-months.closed).iloc[1:]).all()
assert len(read('reports/results/figure_sources.json'))==19
files=sorted((base/'notebooks').glob('*.ipynb'))
assert len(files)==5
for p in files:
    cells=[c for c in read(p)['cells'] if c["cell_type"]=="code"]
    assert all(c['execution_count'] is not None and not any(o['output_type']=='error' for o in c['outputs']) for c in cells)
page=(base/'dashboard/Chicago311_EN.html').read_text(encoding='utf8')
j=json.JSONDecoder().raw_decode(page.split("const D=",1)[1])[0]
assert sum(sum(row[-1]) for row in j["hist"])==538558 and len(j["thr"])==100
assert j["rules"]["Boosting"]==B
print("PASS 3. Review capacity, backlog, charts, notebook outputs and dashboard")
