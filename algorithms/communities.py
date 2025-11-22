import networkx as nx
import itertools

def Louvain(G: nx.Graph):
    """
    Calcula la estructura de comunidades de Louvain y la Modularidad (Q)
    de manera robusta al manejar snapshots sin aristas (G.number_of_edges() == 0).
    """

    # --- 1. Robustez: Manejo de grafos sin aristas ---
    if G.number_of_edges() == 0:
        # Si no hay aristas, no hay estructura para modularizar.
        # Comunidades: Cada nodo está en su propia comunidad (o lista vacía si G está vacío).
        communities = [{n} for n in G.nodes()] if G.number_of_nodes() > 0 else []
        # Modularidad: Es 0.0 para un grafo sin estructura ni aristas.
        modularity = 0.0
        return communities, modularity

    # --- 2. Cálculo con Pesos ---
    WEIGHT_ATTR = 'weight'

    try:
        # Intentar calcular usando el atributo de peso
        communities = nx.algorithms.community.louvain_communities(G, weight=WEIGHT_ATTR)
        modularity = nx.algorithms.community.modularity(G, communities, weight=WEIGHT_ATTR)
    except Exception:
        # Fallback si hay un problema con el atributo de peso (ej. no existe en algunos aristas)
        print("Advertencia: El cálculo de Louvain/Modularidad no pudo usar el peso. Usando versión no ponderada.")
        communities = nx.algorithms.community.louvain_communities(G)
        modularity = nx.algorithms.community.modularity(G, communities)

    return communities, modularity

def to_partition_dict(communities_list_set: list) -> dict:
    partition_dict = {}
    for i, community in enumerate(communities_list_set):
        for node in community:
            partition_dict[node] = i
    return partition_dict

def jaccard_stability(communities_t: list, communities_t_minus_1: list) -> float:
    """
    Calcula el Índice de Jaccard para la estabilidad comunitaria.

    Args:
        communities_t_minus_1: Partición comunitaria en t-1 (lista de conjuntos).
        communities_t: Partición comunitaria en t (lista de conjuntos).

    Returns:
        El valor del Índice de Jaccard.
    """
    # 1. CONVERSIÓN A DICCIONARIO para búsquedas rápidas
    P_t_minus_1 = to_partition_dict(communities_t_minus_1)
    P_t = to_partition_dict(communities_t)

    # 2. IDENTIFICAR EL CONJUNTO DE NODOS A COMPARAR
    # Usamos la unión de los nodos presentes en ambos instantes
    all_nodes = set(P_t_minus_1.keys()) | set(P_t.keys())

    if len(all_nodes) < 2:
        return 1.0

    count_juntos_en_ambos = 0 # Intersección
    count_juntos_t_minus_1 = 0
    count_juntos_t = 0

    # 3. ITERAR SOBRE TODOS LOS PARES DE NODOS
    for u, v in itertools.combinations(all_nodes, 2):

        # Una clave ausente significa que el nodo estaba aislado (comunidad de un solo nodo).
        # Para el cálculo, asumimos que si no está en el diccionario, su 'comunidad' es él mismo (u o v).

        # Juntos en t-1?
        is_together_t_minus_1 = P_t_minus_1.get(u, u) == P_t_minus_1.get(v, v)

        # Juntos en t?
        is_together_t = P_t.get(u, u) == P_t.get(v, v)

        # 4. CONTEO DE PARES

        # Intersección: Pares juntos en AMBOS momentos
        if is_together_t_minus_1 and is_together_t:
            count_juntos_en_ambos += 1

        # Conteo para la Unión (R_1)
        if is_together_t_minus_1:
            count_juntos_t_minus_1 += 1

        # Conteo para la Unión (R_2)
        if is_together_t:
            count_juntos_t += 1

    # 5. CÁLCULO FINAL DE JACCARD
    union_count = count_juntos_t_minus_1 + count_juntos_t - count_juntos_en_ambos

    if union_count == 0:
        print("This very case")
        return 1.0

    j_index = count_juntos_en_ambos / union_count
    return j_index