"""
detect_anomalies.py
Sliding-window percentile detector for NO3N (upper-tail, step=1) with event-level metrics.
"""
import pandas as pd
import numpy as np

CSV_PATH = "AG_NO3_fill_cells_remove_NAN-2.csv"
W = 1500
Q = 97.0

def main():
    df = pd.read_csv(CSV_PATH)
    df['ts'] = pd.to_datetime(df['Date'])
    x = df["NO3N"].astype(float)
    y_true_point = (df["Student_Flag"] == 1).astype(int)

    # Rolling qth percentile (right-aligned)
    T = x.rolling(window=W, min_periods=W).quantile(Q/100.0, interpolation="linear")
    pred = ((x >= T).astype(int)).fillna(0).astype(int)

    # Point-level metrics
    TP = int(((pred == 1) & (y_true_point == 1)).sum())
    FP = int(((pred == 1) & (y_true_point == 0)).sum())
    FN = int(((pred == 0) & (y_true_point == 1)).sum())
    TN = int(((pred == 0) & (y_true_point == 0)).sum())
    P = TP + FN
    N = TN + FP
    normal_acc = TN / N if N else float('nan')
    anomaly_acc = TP / P if P else float('nan')

    print(f"Point-level: TP={TP} FP={FP} FN={FN} TN={TN}")
    print(f"Normal accuracy = {normal_acc:.3f}, Anomaly accuracy = {anomaly_acc:.3f}")

    # Save predictions
    out = df[["Date","NO3N"]].copy()
    out["Predicted_Anomaly"] = pred.values
    out["Threshold"] = T.values
    out.to_csv("predictions.csv", index=False)

if __name__ == "__main__":
    main()
