"""Contraste con la línea base: networkx y fuerza bruta."""
import itertools
import os

import networkx as nx

from nucleo import (cargar_csv, warshall_bits, cierre_bfs, reduccion_transitiva,
                    contar_ordenes, anticadena_maxima, enumerar_ordenes, analizar)
from experimentos.generadores import dag_aleatorio

EJEMPLO = os.path.join(os.path.dirname(__file__), "..", "datos", "ejemplo",
                       "malla_ejemplo_ficticia.csv")


def _nx(ady):
    G = nx.DiGraph()
    G.add_nodes_from(range(len(ady)))
    G.add_edges_from((i, j) for i, v in enumerate(ady) for j in v)
    return G


def _aristas_filas(filas):
    return {(i, j) for i, f in enumerate(filas) for j in range(len(filas)) if (f >> j) & 1}


def _cierre_y_reduccion_ok(ady):
    G = _nx(ady)
    filas, _ = warshall_bits(ady)
    assert filas == cierre_bfs(ady)[0]
    assert _aristas_filas(filas) == set(nx.transitive_closure_dag(G).edges())
    assert _aristas_filas(reduccion_transitiva(filas)) == set(nx.transitive_reduction(G).edges())


def test_cierre_y_reduccion_200_grafos():
    for s in range(200):
        n = 2 + s % 14
        _cierre_y_reduccion_ok(dag_aleatorio(n, 0.1 + 0.07 * (s % 10), 500 + s))


def test_cierre_y_reduccion_malla_ejemplo():
    _cierre_y_reduccion_ok(cargar_csv(EJEMPLO).ady())


def test_ordenes_topologicos_contra_networkx():
    for s in range(200):
        n = 2 + s % 7
        ady = dag_aleatorio(n, 0.1 + 0.08 * (s % 9), 900 + s)
        esperado = sum(1 for _ in nx.all_topological_sorts(_nx(ady)))
        assert contar_ordenes(ady) == esperado
        assert sum(1 for _ in enumerar_ordenes(ady)) == esperado


def _ancho_fuerza_bruta(filas):
    n = len(filas)
    comp = lambda a, b: (filas[a] >> b) & 1 or (filas[b] >> a) & 1
    mejor = 0
    for r in range(n, 0, -1):
        for sub in itertools.combinations(range(n), r):
            if all(not comp(a, b) for a, b in itertools.combinations(sub, 2)):
                return r
    return mejor


def test_anticadena_maxima_200_grafos():
    for s in range(200):
        n = 2 + s % 8                      # 2 <= n <= 9
        ady = dag_aleatorio(n, 0.1 + 0.08 * (s % 9), 1700 + s)
        filas, _ = warshall_bits(ady)
        ac = anticadena_maxima(filas)
        assert len(ac) == _ancho_fuerza_bruta(filas)
        assert all(not (filas[a] >> b) & 1 and not (filas[b] >> a) & 1
                   for a, b in itertools.combinations(ac, 2))
