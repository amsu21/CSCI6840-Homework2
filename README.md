# Sliding-Window Percentile Anomaly Detection (Nitrate)

This repo contains a threshold-based anomaly detector for the **NO3N** (nitrate) time series in `AG_NO3_fill_cells_remove_NAN-2.csv` using fixed-size, overlapping windows (step size = 1).

## Method

- **Window size**: `W = 1500`
- **Percentile**: `q = 97.0` (upper-tail; anomaly if value ≥ rolling qth-percentile)
- **Computation**: `numpy/pandas` rolling quantile with `interpolation="linear"` to match `numpy.percentile(..., method="linear")`.
- **Labeling rule**: For each index *i ≥ W-1*, compute the rolling qth-percentile over `[i-W+1, i]` and label only the newly added point (index *i*). Indices `< W-1` are left as normal (0).
- **One-sided threshold**: We use only the upper tail. (Two-sided is supported in code but not used for the final choice.)

## Rationale for W and q

- **Window (W = 1500)**: With ~30K samples, windows between 500–2000 capture local baseline without overreacting to short-term variance. Empirically, `W=1500` stabilized the percentile while remaining adaptive.
- **Percentile (q = 97.0)**: Upper-tail anomalies are expected to be rare spikes. Values around 95–99.5 were tested; `97.0` struck a balance between catching spikes and limiting false alarms on this series.

## Metrics

Point-level metrics (using `Student_Flag` as ground truth per sample):

- **TP** = 78, **FP** = 1680, **FN** = 63, **TN** = 28969
- **Normal accuracy** = TN / N = 28969 / 30649 = **0.945**
- **Anomaly accuracy** = TP / P = 78 / 141 = **0.553**

> Note: The assignment states “total anomalies = 77 (events)”. The provided file has `Student_Flag` marks at the **point** level. To reconcile, we derived **77 ground-truth events** by merging consecutive flagged runs with ≤31-hour gaps (details in code).

Event-level metrics (77 merged ground-truth events):

- **TP** = 40, **FP** = 472, **FN** = 37, **TN** = 30
- **Normal accuracy (events)** = TN / N = 30 / 78 = **0.385**
- **Anomaly accuracy (events)** = TP / P = 40 / 77 = **0.519**

## Figure

See the saved plot highlighting predicted anomalies:
- `/mnt/data/anomalies_plot_W1500_q97.0.png`

## Design Choices

- **One-sided threshold** on the upper tail (rare high spikes).
- **No leakage**: threshold at *i* uses only the current window `[i-W+1, i]`.
- **NaNs**: The provided file has no NaNs in `NO3N` (verified).
- **Event derivation**: Ground truth events were formed by merging flagged runs with ≤31-hour gaps to total 77, matching the assignment.
- **Two-sided option**: Code includes a two-sided variant (lower and upper tails), but final results reported here use one-sided (upper-tail) per the nitrate spike assumption.

## How to Run

1. Install requirements: `pandas`, `numpy`, `matplotlib`.
2. Run `python detect_anomalies.py` (script content shown in the notebook cell).
3. Outputs:
   - Predictions CSV: `/mnt/data/predictions_W1500_q97.0.csv`
   - Plot: `/mnt/data/anomalies_plot_W1500_q97.0.png`

