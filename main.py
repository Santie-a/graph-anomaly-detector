import pandas as pd

from constants.data import COLS
from constants.tresholds import J_C, MOD_LOWER, MOD_UPPER, MAX_CENTRALITY

from plots import show_snapshot, show_communities, show_centrality, plot_metrics_with_attacks

from algorithms.structural import structural_analysis
from evaluation import anomaly_detection_unique, anomaly_detection_general, evaluate_snapshots
from utils.graphs import get_dynamic_graph
from utils.print import print_metrics

df = pd.read_csv("data/NF-UNSW-NB15-v3.csv", usecols=COLS)

t_start = df["FLOW_START_MILLISECONDS"].min()
t_end = df["FLOW_END_MILLISECONDS"].max()

# # Only attacks
# df_window_test = df[df["FLOW_START_MILLISECONDS"].between(t_end - (12 * 60 * 60 * 1000), t_end - (8 * 60 * 60 * 1000))]

# Half attacks
df_window_test = df[df["FLOW_START_MILLISECONDS"].between(t_start, t_start + (4 * 60 * 60 * 1000))]

# # Visualization
# df_window_test = df[df["FLOW_START_MILLISECONDS"].between(t_start, t_start + (60 * 60 * 1000))]

t_start_test =  df_window_test["FLOW_START_MILLISECONDS"].min()
t_end_test = df_window_test["FLOW_END_MILLISECONDS"].max()

n_snapshots_test = 1000
# df_window_test = df_window_test[(df_window_test["IPV4_SRC_ADDR"] != "192.168.241.243")] # Only excluded for visualization
S_test = get_dynamic_graph(df_window_test, n_snapshots_test)

print(f"{n_snapshots_test} snapshots with {(t_end_test - t_start_test) / n_snapshots_test}ms step")
print(f"Duration: {round((t_end_test - t_start_test) / 1000)} seconds")

# # Graph visualization
# for i in range(len(S_test)):
#     show_snapshot(S_test, i)

# for i in range(len(S_test)):
#     show_communities(S_test, i)

# for i in range(len(S_test)):
#     show_centrality(S_test, i)

metrics_test = structural_analysis(S_test)
plot_metrics_with_attacks(df_window_test, metrics_test, t_start_test, t_end_test, n_snapshots_test, ["stability", "mod", "max_centrality_change"])

print("\n", "Anomaly detection only based on community stability (Jaccard):")
anomaly_stability = anomaly_detection_unique(metrics_test.copy(), metric="stability", treshold_down=J_C)

results_stability, summary_stability = evaluate_snapshots(
    metrics_df=anomaly_stability,
    source_df=df_window_test,
    t_start=t_start_test,
    t_end=t_end_test,
    alert_col="anomaly_alert",
    tolerance_ms=10
)

print_metrics(summary_stability)
# print(results_stability.head())

print("\n", "Anomaly detection only based on community modularity:")
anomaly_mod = anomaly_detection_unique(metrics_test.copy(), metric="mod", treshold_down=MOD_LOWER, treshold_up=MOD_UPPER)

results_mod, summary_mod = evaluate_snapshots(
    metrics_df=anomaly_mod,
    source_df=df_window_test,
    t_start=t_start_test,
    t_end=t_end_test,
    alert_col="anomaly_alert",
    tolerance_ms=10
)

print_metrics(summary_mod)
# print(results_mod.head())

print("\n", "Anomaly detection with max centrality change:")
anomaly_delta_cb = anomaly_detection_unique(metrics_test.copy(), metric="max_centrality_change", treshold_down=MAX_CENTRALITY)

results_delta_cb, summary_delta_cb = evaluate_snapshots(
    metrics_df=anomaly_delta_cb,
    source_df=df_window_test,
    t_start=t_start_test,
    t_end=t_end_test,
    alert_col="anomaly_alert",
    tolerance_ms=10
)

print_metrics(summary_delta_cb)
# print(results_delta_cb.head())

print("\n", "Anomaly detection with combined metrics together:")
anomaly_gen = anomaly_detection_general(metrics_test.copy(), J_C=J_C, MOD_LOWER=MOD_LOWER, MOD_UPPER=MOD_UPPER, MAX_CENTRALITY=MAX_CENTRALITY)

results_gen, summary_gen = evaluate_snapshots(
    metrics_df=anomaly_gen,
    source_df=df_window_test,
    t_start=t_start_test,
    t_end=t_end_test,
    alert_col="anomaly_alert",
    tolerance_ms=10
)

print_metrics(summary_gen)
# print(results_gen.head())