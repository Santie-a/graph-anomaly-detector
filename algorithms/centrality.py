import networkx as nx

def prepare_snapshot_for_brandes(snapshot: nx.Graph) -> nx.Graph:
    """
    Adds the 'costo_inverso' attribute to edges for weighted centrality.
    Cost is 1 / weight, or a very large value if weight is zero.
    """
    # If the graph has no edges, return it as is.
    if snapshot.number_of_edges() == 0:
        return snapshot

    for u, v, data in snapshot.edges(data=True):
        peso = data.get('OUT_BYTES', 0.0)

        # If weight is positive, cost is 1/weight.
        if peso > 0:
            data['costo_inverso'] = 1.0 / peso
        else:
            # If weight is zero, assign infinite cost.
            data['costo_inverso'] = float('inf')

    return snapshot



def calculate_max_cb_change(cb_t: dict, cb_t_minus_1: dict, epsilon: float = 1e-3) -> float:
    """
    Calcula el cambio relativo máximo en la Centralidad de Intermediación (C_B)
    entre dos instantes, usando epsilon para manejar la división por cero.

    Args:
        cb_t_minus_1: Diccionario {nodo: C_B} del instante t-1.
        cb_t: Diccionario {nodo: C_B} del instante t.
        epsilon: Valor para robustecer el denominador (ej. 1e-6).

    Returns:
        El valor de cambio relativo máximo encontrado entre todos los nodos.
    """
    # Identificar todos los nodos presentes en t-1 o t
    all_nodes = set(cb_t_minus_1.keys()) | set(cb_t.keys())
    max_change = 0.0

    for node in all_nodes:
        # Usamos .get(node, 0.0) para asumir que si un nodo no aparece, su CB es 0.
        cb_prev = cb_t_minus_1.get(node, 0.0)
        cb_curr = cb_t.get(node, 0.0)

        # Diferencia absoluta
        absolute_change = abs(cb_curr - cb_prev)

        # Denominador robusto: C_B anterior + epsilon
        denominator = cb_prev + epsilon

        # Cambio relativo
        relative_change = absolute_change / denominator

        # Actualizar el cambio máximo
        if relative_change > max_change:
            max_change = relative_change

    return max_change


def Brandes(g: nx.Graph):
    return nx.algorithms.centrality.betweenness_centrality(g, weight='costo_inverso')