from nucleo import (warshall_triple, warshall_bits, cierre_bfs, filas_a_matriz,
                    matriz_a_filas, es_transitiva)
from experimentos.generadores import dag_aleatorio


def _matriz(ady):
    n = len(ady)
    A = [[0] * n for _ in range(n)]
    for i, vec in enumerate(ady):
        for j in vec:
            A[i][j] = 1
    return A


def test_los_tres_cierres_coinciden():
    for s in range(60):
        n = 2 + s % 13
        ady = dag_aleatorio(n, 0.2 + 0.05 * (s % 8), s)
        A = _matriz(ady)
        W, _, _ = warshall_triple(A)
        fb, _ = warshall_bits(ady)
        fq, _ = cierre_bfs(ady)
        assert matriz_a_filas(W) == fb == fq
        assert es_transitiva(filas_a_matriz(fb))


def test_cierre_con_ciclo_incluye_diagonal():
    ady = [[1], [2], [0]]
    fb, _ = warshall_bits(ady)
    fq, _ = cierre_bfs(ady)
    assert fb == fq == [0b111, 0b111, 0b111]


def test_historial_warshall():
    A = _matriz([[1], [2], []])
    W, ops, pasos = warshall_triple(A, historial=True)
    assert len(pasos) == 4 and pasos[0] == A and pasos[-1] == W and ops > 0
