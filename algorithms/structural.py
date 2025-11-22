import pandas as pd
from algorithms.communities import Louvain, jaccard_stability
from algorithms.centrality import Brandes, prepare_snapshot_for_brandes, calculate_max_cb_change

def structural_analysis(S):
    stabilities = []
    mods = []
    delta_mods = []
    max_cbs_change = []

    prev_comm = None
    prev_mod = None
    prev_cb = None

    for i, snapshot in enumerate(S):
        # Compute current community structure and modularity
        comm_t, mod_t = Louvain(snapshot)
        mods.append(mod_t)

        # Compute Brandes
        snapshot_preparada = prepare_snapshot_for_brandes(snapshot)
        cb_t = Brandes(snapshot_preparada)

        # Compute delta_mod and stability when possible
        if i == 0:
            delta_mods.append(None)
            stabilities.append(None)
            max_cbs_change.append(None)
        else:
            delta_mod = abs(mod_t - prev_mod)
            delta_mods.append(delta_mod)

            stability_t = jaccard_stability(comm_t, prev_comm)
            stabilities.append(stability_t)

            max_cb_change = calculate_max_cb_change(cb_t, prev_cb)
            max_cbs_change.append(max_cb_change)

        prev_comm = comm_t
        prev_mod = mod_t
        prev_cb = cb_t

    df = pd.DataFrame({
        "mod": mods,
        "delta_mod": delta_mods,
        "stability": stabilities,
        "max_centrality_change": max_cbs_change
    })

    return df

# def structural_analysis(S, start_time, end_time):
#     mods = []
#     delta_mods = []
#     stabilities = []
#     max_cbs_change = []

#     step = (end_time - start_time) / len(S)
#     times = [(start_time + i * step) + step for i in range(len(S))]

#     prev_comm = None
#     prev_mod = None
#     prev_cb = None

#     for i, snapshot in enumerate(S):
#         # Compute current community structure and modularity
#         comm_t, mod_t = Louvain(snapshot)
#         mods.append(mod_t)

#         # Compute Brandes
#         snapshot_preparada = prepare_snapshot_for_brandes(snapshot)
#         cb_t = Brandes(snapshot_preparada)

#         # Compute delta_mod and stability when possible
#         if i == 0:
#             delta_mods.append(None)
#             stabilities.append(None)
#             max_cbs_change.append(None)
#         else:
#             delta_mod = abs(mod_t - prev_mod)
#             delta_mods.append(delta_mod)

#             stability_t = jaccard_stability(comm_t, prev_comm)
#             stabilities.append(stability_t)

#             max_cb_change = calculate_max_cb_change(cb_t, prev_cb)
#             max_cbs_change.append(max_cb_change)

#         prev_comm = comm_t
#         prev_mod = mod_t
#         prev_cb = cb_t

#     df = pd.DataFrame({
#         "time": times,
#         "mod": mods,
#         "delta_mod": delta_mods,
#         "stability": stabilities,
#         "max_cb_change": max_cbs_change
#     })

#     df = df.set_index("time")

#     return df