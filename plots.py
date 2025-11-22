import matplotlib.pyplot as plt
import networkx as nx
from algorithms.communities import Louvain, to_partition_dict, jaccard_stability
from algorithms.centrality import Brandes
import numpy as np
import pandas as pd

def show_snapshot(S, k=0):
    snapshot = S[k]
    plt.figure(figsize=(10, 8))
    pos = nx.spring_layout(snapshot, seed=42)

    nx.draw_networkx_nodes(snapshot, pos, node_color='skyblue', node_size=40, alpha=0.9)
    nx.draw_networkx_edges(snapshot, pos, edge_color='gray', alpha=0.5)
    #nx.draw_networkx_labels(snapshot, pos, font_size=6)

    plt.title(f"Snapshot {k+1} ({snapshot.number_of_nodes()} nodos, {snapshot.number_of_edges()} aristas)")
    plt.axis('off')
    plt.show()


def show_communities(S, k=0):
    G_snapshot = S[k]
    communities, modularity = Louvain(G_snapshot)

    community_map = to_partition_dict(communities)

    pos = nx.spring_layout(G_snapshot)

    node_colors = [community_map[node] for node in G_snapshot.nodes()]

    cmap = plt.get_cmap('viridis', len(communities))

    plt.figure(figsize=(10, 8))

    nx.draw_networkx_nodes(
        G_snapshot,
        pos,
        node_size=40,
        cmap=cmap,
        node_color=node_colors
    )

    nx.draw_networkx_edges(G_snapshot, pos, alpha=0.5)

    #nx.draw_networkx_labels(G_snapshot, pos, font_size=8)

    plt.title(f"Detección de Comunidades (Louvain) | Q={modularity:.4f}")
    plt.axis('off')
    plt.show()


def show_centrality(S, k=0):
    G_snapshot = S[k]

    centrality = Brandes(G_snapshot)

    pos = nx.spring_layout(G_snapshot, seed=42)

    plt.figure(figsize=(10, 8))

    nodes = nx.draw_networkx_nodes(
        G_snapshot,
        pos,
        node_size=40,
        cmap=plt.cm.RdYlBu,
        node_color=list(centrality.values())
    )

    nx.draw_networkx_edges(G_snapshot, pos, alpha=0.5)

    #nx.draw_networkx_labels(G_snapshot, pos, font_size=8)

    if nodes:
        plt.colorbar(nodes, orientation='vertical', label='Centralidad de Intermediación (C_B)')

    plt.title(f"Centralidad de Intermediación en la Snapshot {k+1}")
    plt.axis('off')# Ocultar los ejes
    plt.show()

    # Opcional: Mostrar los 5 nodos con mayor C_B
    top_5_cb = pd.Series(centrality).nlargest(5)
    print("\nTop 5 Nodos con Mayor Centralidad de Intermediación:")
    print(top_5_cb)


def plot_metrics_with_attacks(df, metrics, Tmin, Tmax, n, metric_list):
    """
    Plots multiple metrics in separate subplots while sharing the same attack shading.
    """
    # Compute snapshot length
    snapshot_length = (Tmax - Tmin) / n

    # x-axis positions (one per snapshot)
    x = np.arange(n)

    # Determine attack presence per snapshot
    attack_mask = []
    for i in range(n):
        snap_start = Tmin + i * snapshot_length
        snap_end = Tmin + (i + 1) * snapshot_length

        # Check flows labeled as attacks overlapping the snapshot
        attack_present = df[
            (df["Label"] == 1) &
            (df["FLOW_END_MILLISECONDS"] >= snap_start) &
            (df["FLOW_START_MILLISECONDS"] <= snap_end)
        ]

        attack_mask.append(len(attack_present) > 0)

    # Create one subplot per metric
    fig, axes = plt.subplots(len(metric_list), 1, sharex=True, figsize=(8, 3 * len(metric_list)))

    # Normalize axes to iterable
    if len(metric_list) == 1:
        axes = [axes]

    for ax, metric in zip(axes, metric_list):
        metric_val = metrics[metric].values

        # Plot metric
        ax.plot(x, metric_val)

        # Shade attack snapshots
        for i, has_attack in enumerate(attack_mask):
            if has_attack:
                ax.axvspan(i - 0.25, i + 0.25, alpha=0.2)

        ax.set_ylabel(metric)
        ax.set_title(f"{metric} over snapshots")

    axes[-1].set_xlabel("Snapshot index")

    plt.tight_layout()
    plt.show()

