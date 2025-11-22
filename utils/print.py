def print_metrics(metrics):
    """
    Expands abbreviated metric keys and prints them in a readable format.
    """

    # Mapping from abbreviations to full names
    key_map = {
        "TP": "true_positives",
        "FP": "false_positives",
        "TN": "true_negatives",
        "FN": "false_negatives",
        "precision": "precision",
        "recall": "recall",
        "f1": "f1_score",
        "accuracy": "accuracy",
        "n_snapshots": "number_of_snapshots",
        "tolerance_ms": "tolerance_milliseconds"
    }

    expanded = {}

    # Expand keys
    for k, v in metrics.items():
        if k in key_map:
            expanded[key_map[k]] = v
        else:
            # Unknown keys are kept as they are
            expanded[k] = v

    # Print in readable form
    for k, v in expanded.items():
        print(f"{k}: {v}")

    return expanded
