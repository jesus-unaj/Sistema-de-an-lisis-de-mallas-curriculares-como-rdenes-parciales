"""Medición de tiempos y conteo de operaciones del cierre transitivo."""
import gc
import time

import networkx as nx

from nucleo import warshall_bits, cierre_bfs


def _tiempo(f, *args):
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter()
        r = f(*args)
        return time.perf_counter() - t0, r
    finally:
        gc.enable()


def medir_grafo(ady):
    """Mide Warshall (filas en bits), BFS y networkx sobre el mismo grafo.

    Devuelve un diccionario con tiempos (ms) y conteos de operaciones.
    """
    n = len(ady)
    G = nx.DiGraph()
    G.add_nodes_from(range(n))
    G.add_edges_from((i, j) for i, v in enumerate(ady) for j in v)
    tw, (fw, ors) = _tiempo(warshall_bits, ady)
    tb, (fb, relaj) = _tiempo(cierre_bfs, ady)
    tn, cn = _tiempo(nx.transitive_closure_dag, G)
    assert fw == fb, "Warshall y BFS discrepan"
    m = sum(len(v) for v in ady)
    cierre = sum(f.bit_count() for f in fw)
    return {
        "n": n, "m": m, "cierre": cierre,
        "t_warshall_ms": tw * 1e3, "t_bfs_ms": tb * 1e3, "t_networkx_ms": tn * 1e3,
        # Warshall: n^2 pruebas de bit + `ors` OR de fila (cada OR cuesta ~ n/64 palabras)
        "w_pruebas": n * n, "w_ors": ors,
        # BFS: n recorridos; `relaj` aristas examinadas; `cierre` vértices alcanzados
        "b_visitas": cierre + n, "b_relajaciones": relaj,
        "networkx_aristas_cierre": cn.number_of_edges(),
    }
