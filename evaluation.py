import pandas as pd
import numpy as np

def anomaly_detection_unique(df: pd.DataFrame, metric: str, treshold_up: float = 0, treshold_down: float = 0) -> pd.DataFrame:
    """
    Aplica las reglas de umbral para etiquetar las anomalías en el DataFrame.
    """

    # Default values
    treshold_down = df[metric].min() if treshold_down == 0 else treshold_down
    treshold_up = df[metric].max() if treshold_up == 0 else treshold_up

    # Detección de Anomalías
    df['anomaly_community'] = (df[metric] > treshold_down) & (df[metric] < treshold_up)

    # Columna de Alerta General
    df['anomaly_alert'] = (df['anomaly_community'])

    return df


def anomaly_detection_general(df: pd.DataFrame, J_C: float, MOD_LOWER: float, MOD_UPPER: float, MAX_CENTRALITY: float) -> pd.DataFrame:
    """
    Aplica las reglas de umbral para etiquetar las anomalías en el DataFrame.
    """
    # Detección de Anomalías
    df['anomaly_community'] = ((df["mod"] > MOD_LOWER) & (df["mod"] < MOD_UPPER)) | (df["stability"] > J_C) | (df["max_centrality_change"] > MAX_CENTRALITY)

    # Columna de Alerta General
    df['anomaly_alert'] = (df['anomaly_community'])

    return df


def evaluate_snapshots(
    metrics_df: pd.DataFrame,
    source_df: pd.DataFrame,
    t_start: int = None,
    t_end: int = None,
    snapshot_start_col: str = None,
    snapshot_end_col: str = None,
    alert_col: str = "anomaly_alert",
    source_label_col: str = "Label",
    source_start_col: str = "FLOW_START_MILLISECONDS",
    source_end_col: str = "FLOW_END_MILLISECONDS",
    tolerance_ms: int = 0
):
    """
    Evaluate snapshot anomaly alerts against ground-truth attacks in source_df.

    Parameters (all times in milliseconds):
    - metrics_df: DataFrame with one row per snapshot and a column `alert_col`.
    - source_df: DataFrame with individual flows/events and a column `source_label_col` (1 for attack).
    - t_start, t_end: optional scalars (ms). If metrics_df has no start/end columns, the function
      will partition [t_start, t_end) into len(metrics_df) equal-duration snapshots.
    - snapshot_start_col, snapshot_end_col: names of columns in metrics_df giving each snapshot's start/end (ms).
      If provided and present, these override t_start/t_end partitioning.
    - alert_col: column name in metrics_df with the predicted alert (truthy values considered positive).
    - source_label_col: column in source_df marking attacks (1) vs benign (0).
    - source_start_col, source_end_col: columns in source_df with start/end times of flows (ms).
    - tolerance_ms: expand each snapshot interval by this many ms on both sides.

    Returns:
    - results_df: DataFrame with per-snapshot: start, end, predicted, ground_truth, overlapping_attacks
    - summary: dict with TP, FP, TN, FN, precision, recall, f1, accuracy
    """

    # --- prepare snapshots intervals ---
    n = len(metrics_df)
    if snapshot_start_col and snapshot_end_col and snapshot_start_col in metrics_df.columns and snapshot_end_col in metrics_df.columns:
        starts = metrics_df[snapshot_start_col].astype(np.int64).to_numpy()
        ends = metrics_df[snapshot_end_col].astype(np.int64).to_numpy()
        if len(starts) != n:
            raise ValueError("snapshot start/end arrays length mismatch with metrics_df")
    else:
        # require t_start and t_end to partition into n equal windows
        if t_start is None or t_end is None:
            raise ValueError("Either provide snapshot_start_col & snapshot_end_col in metrics_df, or pass t_start and t_end scalars.")
        total = int(t_end) - int(t_start)
        if total <= 0:
            raise ValueError("t_end must be greater than t_start")
        window = total / n
        # create integer millisecond windows (start inclusive, end exclusive)
        starts = np.array([int(round(t_start + i * window)) for i in range(n)], dtype=np.int64)
        ends = np.array([int(round(t_start + (i + 1) * window)) for i in range(n)], dtype=np.int64)

    # ensure source times are numeric
    src_starts = source_df[source_start_col].astype(np.int64)
    src_ends = source_df[source_end_col].astype(np.int64)
    labels = source_df[source_label_col]

    # build results list
    rows = []
    for i in range(n):
        s = int(starts[i])
        e = int(ends[i])
        exp_s = s - int(tolerance_ms)
        exp_e = e + int(tolerance_ms)

        # attack overlap condition:
        # there is overlap if source_end >= exp_s and source_start <= exp_e
        mask_attack = (labels == 1) & (src_ends >= exp_s) & (src_starts <= exp_e)
        overlap_count = int(mask_attack.sum())
        ground_truth = overlap_count > 0

        # predicted alert (coerce truthiness: nonzero / True considered positive)
        pred_raw = metrics_df.iloc[i].get(alert_col, 0)
        predicted = bool(pred_raw) and (not (isinstance(pred_raw, float) and np.isnan(pred_raw)))

        rows.append({
            "snapshot_idx": i,
            "snapshot_start": s,
            "snapshot_end": e,
            "expanded_start": exp_s,
            "expanded_end": exp_e,
            "predicted": bool(predicted),
            "ground_truth": bool(ground_truth),
            "overlapping_attacks": overlap_count
        })

    results_df = pd.DataFrame(rows)

    # compute confusion matrix
    preds = results_df["predicted"].astype(bool)
    truths = results_df["ground_truth"].astype(bool)

    TP = int(((preds) & (truths)).sum())
    FP = int(((preds) & (~truths)).sum())
    TN = int(((~preds) & (~truths)).sum())
    FN = int(((~preds) & (truths)).sum())

    precision = TP / (TP + FP) if (TP + FP) > 0 else 0.0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = (TP + TN) / max(1, (TP + FP + TN + FN))

    summary = {
        "TP": TP,
        "FP": FP,
        "TN": TN,
        "FN": FN,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": accuracy,
        "n_snapshots": n,
        "tolerance_ms": tolerance_ms
    }

    return results_df, summary
