import dynetworkx as dnx

def get_dynamic_graph(df, n=10):
    IG = dnx.IntervalGraph()

    for _, row in df.iterrows():
        src = row["IPV4_SRC_ADDR"]
        dst = row["IPV4_DST_ADDR"]

        start = row["FLOW_START_MILLISECONDS"]
        end = row["FLOW_END_MILLISECONDS"]

        bytes_in = row["IN_BYTES"]
        bytes_out = row["OUT_BYTES"]
        protocol = row["PROTOCOL"]

        dst_port = row["L4_DST_PORT"]
        src_port = row["L4_SRC_PORT"]

        label = row["Label"]
        attack = row["Attack"]

        IG.add_edge(
            src,
            dst,
            start,
            end,
            src_port=src_port,
            dst_port=dst_port,
            bytes_in=bytes_in,
            bytes_out=bytes_out,
            protocol=protocol,
            label=label,
            attack=attack,
        )

    return IG.to_snapshots(n, edge_data=True, edge_interval_data=True)