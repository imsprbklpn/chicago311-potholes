# Chicago 311 pothole requests and time to closure

Ulpan Saparbek and Aruzhan Maratova, IT2-2310  
Introduction to Data Science (ANL6301) · Final edition · December 18, 2026

Can Chicago 311 identify which requests will stay open for more than 30 days using information available at registration? We measure time to administrative closure. A crew may inspect the location and find no pothole, so closure alone does not confirm a repair.

## Start here

- Read the [report](reports/Chicago311_Report_EN.pdf) or open the [editable Word document](reports/Chicago311_Report_EN.docx).
- Present the [12 slides with speaker notes](dashboard/Chicago311_EN.pptx). The [PDF copy](dashboard/Chicago311_Slides_EN.pdf) works without PowerPoint.
- Open the [interactive dashboard](dashboard/Chicago311_EN.html) in a browser after extracting the ZIP. It runs offline. In **Closure times**, filter by year, season and duplicate status. In **The 2014 backlog**, follow arrivals and closures from 2013 to 2015. In **Delay risk**, change the model threshold to compare missed delays with false alarms.
- Inspect the [numerical results](reports/results/results.json), [figure sources by notebook and cell](reports/results/figure_sources.json), [charts](reports/figures/) and [tables](reports/tables/).

## Data and source

The City of Chicago publishes [311 Service Requests – Pot Holes Reported – Historical](https://data.cityofchicago.org/d/7as2-ds3y) under its portal’s Terms of Use. The [catalog entry](https://catalog.data.gov/dataset/311-service-requests-pot-holes-reported-historical) describes statuses and coverage. The team obtained the CSV before December 3, 2026, according to the progress report. The exact download date is unknown. The original snapshot is included for verification.

- The CSV contains 560,478 records and 19 columns. Registration dates range from January 12, 2009 to December 18, 2018. Recorded closure dates range from January 3, 2011 to December 31, 2018.
- Notebook 01 checks `data/raw/export.csv` against `data/raw/export.csv.sha256`. The expected SHA-256 digest is `8e455799d35f59b4f999f00d09e93c7c333f4345732458a295dad4dc8e7be20f`.
- Request IDs and street addresses come from the public city register. The dashboard includes only aggregates.

## Reproduce the analysis

Extract the entire ZIP into a writable directory. In a terminal, open the folder containing `run_all.py`. We tested Python 3.12.16. The initial package installation needs internet access unless your environment already has the dependencies. The analysis runs locally without API calls.

### Windows (PowerShell or Command Prompt)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 run_all.py
.\.venv\Scripts\python.exe -X utf8 tests\verify.py
```

### macOS or Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -X utf8 run_all.py
.venv/bin/python -X utf8 tests/verify.py
```

The runner executes each notebook in a new Python process, saves cell outputs, regenerates the processed files, tables and figures, and rebuilds the HTML dashboard. It leaves the raw CSV, report and presentation unchanged. The verification script checks the data, time splits, scores, review capacity, backlog, figures and dashboard against the submitted results.

### Jupyter or VS Code

For interactive use, select the same Python environment as your kernel. Install `ipykernel` there if needed. The command-line runner works without Jupyter. Run notebooks 01–05 in order, restarting the kernel before each notebook. Then run `python src/index_figures.py`, `python src/dashboard.py` and `python tests/verify.py` from the project folder. References such as 03[3] count only code cells, starting at one.

| Notebook | Purpose | Check |
|---|---|---|
| 01_ingest_profile | Profile the original file | IDs, dates, missing values and checksum |
| 02_clean | Select one record per request and apply quality rules | 559,091 distinct request IDs |
| 03_transform_eda | Build calendar and workload features and explore patterns | 538,558 closed cases and 539,458 classification cases |
| 04_inference_tests | Estimate intervals and test four hypotheses | Day-level resampling and sensitivity to long waits |
| 05_models | Tune, evaluate and review model errors | 103,251 future requests with 22,087 delays |

## Method and decisions

1. Parse dates before sorting. For a repeated request ID, keep the latest known closure date. Keep reports marked Dup when they have distinct IDs. Check sensitivity to using the earliest closure date.
2. Standardize request types, drop the SSA column and redundant location field, and treat zero area codes and coordinates as missing. Leave open cases without a closure date. Flag long durations using the interquartile range and retain them.
3. Analyze requests registered from January 1, 2011 through June 30, 2018. Only closed cases have an exact duration. All 900 open cases had already passed day 30, so they have known classification outcomes.
4. Use calendar, coordinates, area codes and prior request volumes. Shift daily counts by one day before calculating 7-day and 30-day averages. Exclude final status, Dup, full same-day volume, repairs, closure date and ward-level target summaries. Fit preprocessing within each model pipeline.
5. Train initially through November 2015 (382,010 requests). Use January–November 2016 (48,772) to choose boosting parameters by average precision and thresholds by F1. December provides time to observe 30-day outcomes. Refit through November 2016 (433,556) and test on January 2017–June 2018 (103,251). For regression, train only on cases closed before 2017.
6. Run sensitivity checks without year and without lagged volumes. The dashboard threshold scenarios illustrate trade-offs. They do not change the decision rule used for the final evaluation.
7. Use seed 42, relative paths, pinned packages and a checksum. Runtime and the last digits of floating-point results can vary by computer.

## Key results

Boosting ranked requests best on the future test period, with average precision of 0.574 and ROC-AUC of 0.846. At the thresholds chosen on validation data, the monthly rule achieved a higher F1 score than boosting (0.544 vs. 0.418). In a separate scenario, reviewing up to 20% of each previous day’s requests identified 6,613 delays in 20,419 reviews using boosting. The quota is illustrative. Boosting’s mean absolute error for closure time was 22.30 days. The historical comparison cannot establish whether taking action on alerts would reduce waiting times.

## Team contributions and AI assistance

The team selected the question and data source, worked with the original notebooks and cross-checked results for the progress report. Claude assisted with the structure and initial drafts. ChatGPT with Codex assisted with the revised experiment, code, calculations, verification, figures, writing and English translation. Chapter 8 of the report gives further details.
