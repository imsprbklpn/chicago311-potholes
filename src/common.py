"Shared paths, random seeds, output helpers and statistical functions."
from pathlib import Path
import json
import numpy as np
import pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "export.csv"
PROC = ROOT / "data" / "processed"
FIG = ROOT / "reports" / "figures"
TAB = ROOT / "reports" / "tables"
RES = ROOT / "reports" / "results" / "results.json"
for _p in (PROC, FIG, TAB, RES.parent):
    _p.mkdir(parents=True, exist_ok=True)

WINDOW_START, WINDOW_END = pd.Timestamp("2011-01-01"), pd.Timestamp("2018-06-30")
SLOW_DAYS = 30  # A delay means more than 30 calendar days.


def _default(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, pd.Timestamp):
        return str(o.date())
    return str(o)


def save_result(section: str, values: dict) -> None:
    "Store results used in the report and the presentation."
    data = json.loads(RES.read_text(encoding="utf-8")) if RES.exists() else {}
    data.setdefault(section, {}).update(values)
    RES.write_text(json.dumps(data, ensure_ascii=False, indent=1, default=_default), encoding="utf-8")


def savefig(fig, name: str) -> None:
    fig.savefig(FIG / f"{name}.png", dpi=150, bbox_inches="tight")


def cramers_v(table: pd.DataFrame, chi2: float) -> float:
    n = table.to_numpy().sum()
    k = min(table.shape) - 1
    return float(np.sqrt(chi2 / (n * k)))


def bootstrap_ci(x, stat=np.median, n_boot=2000, alpha=0.05, seed=SEED):
    "Return a percentile bootstrap interval for a one-sample statistic."
    rng = np.random.default_rng(seed)
    x = np.asarray(x)
    boots = np.array([stat(x[rng.integers(0, len(x), len(x))]) for _ in range(n_boot)])
    return float(stat(x)), tuple(np.quantile(boots, [alpha / 2, 1 - alpha / 2])), boots
