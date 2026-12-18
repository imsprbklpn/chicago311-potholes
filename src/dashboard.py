"Build the offline dashboard from aggregates without addresses or request IDs."
from pathlib import Path
import pandas as pd
import numpy as np
import json
root=Path(__file__).resolve().parents[1]
tab=root/"reports/tables"
report=json.loads((root/"reports/results/results.json").read_text(encoding="utf8"))
c=pd.read_csv(root/"data/processed/closed.csv.gz",parse_dates=["creation_date"])
c["year"]=c.creation_date.dt.year
c["month"]=c.creation_date.dt.month
c["dup"]=c.is_dup.astype(int)
# Integer-day frequencies give exact quantiles for every filter combination.
hist=[]
for idx,part in c.groupby(["year","month","dup"]):
    freq=np.bincount(part.days_to_close.astype(int))
    hist.append([*map(int,idx),freq.tolist()])
payload={"hist":hist,"rules":report["models"]["classification"],"caps":report["models"]["capacity"],
         "thr":pd.read_csv(tab/"thresholds.csv").to_dict("records"),
         "flow":pd.read_csv(tab/"flows.csv",index_col=0).loc["2013-01":"2015-12"].reset_index().values.tolist()}
page=Path(__file__).with_name("template.html").read_text(encoding="utf8")
(root/"dashboard").mkdir(exist_ok=True)
(root/"dashboard/Chicago311_EN.html").write_text(page.replace("/*DATA*/",json.dumps(payload,ensure_ascii=False,separators=(",",":"),allow_nan=False)),encoding="utf8")
