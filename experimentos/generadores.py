"""Generadores de grafos acíclicos sintéticos con semilla fija."""
import math
import random


def dag_aleatorio(n, p, semilla):
    """DAG con n vértices: cada par i < j es arista con probabilidad p.

    Usa saltos geométricos, de modo que el costo es proporcional al número de aristas.
    Devuelve la lista de adyacencia.
    """
    rng = random.Random(semilla)
    ady = [[] for _ in range(n)]
    if p <= 0:
        return ady
    if p >= 1:
        return [list(range(i + 1, n)) for i in range(n)]
    lq = math.log1p(-p)
    if lq == 0.0:                       # p tan pequeña que no genera aristas
        return ady
    for i in range(n - 1):
        j = i
        while True:
            salto = math.log(1.0 - rng.random()) / lq
            if salto >= n:              # evita int(inf) con p diminuta
                break
            j += 1 + int(salto)
            if j >= n:
                break
            ady[i].append(j)
    return ady
