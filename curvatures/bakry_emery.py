import networkx as nx

import numpy as np

def compute_for_node(G, x):
    neighbors = list(G.neighbors(x))
    d = len(neighbors)

    if d == 0:
        return None  # No finite local bound at an isolated vertex.

    second_ring = set()
    for y in neighbors:
        second_ring.update(G.neighbors(y))
    second_ring -= {x, *neighbors}
    second_ring = list(second_ring)

    # Adjacency within the first ring.
    H = np.array([
        [G.has_edge(y, z) for z in neighbors]
        for y in neighbors
    ], dtype=float)

    # Adjacency between the two rings.
    R = np.array([
        [G.has_edge(y, z) for z in second_ring]
        for y in neighbors
    ], dtype=float)

    grados = np.array([G.degree[y] for y in neighbors])
    t = H.sum(axis=1)

    A = (
        np.diag((3 * grados - d + t) / 4)
        - H
        + 0.5 * np.ones((d, d))
    )

    # S = A - B C^{-1} B^T.
    S = A.copy()
    if second_ring:
        r = R.sum(axis=0)
        S -= (R / r) @ R.T  # Normalize by the number of paths to each second-ring vertex.

    return float(2 * np.linalg.eigvalsh(S)[0])

def compute(graph: nx.Graph):
    values = {}
    for node in graph.nodes():
        value = compute_for_node(graph, node)
        if value is not None:
            values[node] = value
    return values

