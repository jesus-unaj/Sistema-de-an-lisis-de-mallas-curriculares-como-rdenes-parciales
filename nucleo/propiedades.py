"""Propiedades de una relación binaria y detección de ciclos."""


def _filas(A):
    return [sum(1 << j for j, v in enumerate(fila) if v) for fila in A]


def es_reflexiva(A):
    return all(A[i][i] for i in range(len(A)))


def es_irreflexiva(A):
    return not any(A[i][i] for i in range(len(A)))


def es_simetrica(A):
    n = len(A)
    return all(A[i][j] == A[j][i] for i in range(n) for j in range(i + 1, n))


def es_antisimetrica(A):
    """aRb y bRa implican a = b."""
    n = len(A)
    return not any(A[i][j] and A[j][i] for i in range(n) for j in range(i + 1, n))


def es_transitiva(A):
    """Para cada (i, j) en R, la fila j debe estar contenida en la fila i."""
    filas = _filas(A)
    for i, fi in enumerate(filas):
        m = fi
        while m:
            b = m & -m
            j = b.bit_length() - 1
            if filas[j] & ~fi:
                return False
            m ^= b
    return True


def propiedades(A):
    return {
        "reflexiva": es_reflexiva(A),
        "irreflexiva": es_irreflexiva(A),
        "simétrica": es_simetrica(A),
        "antisimétrica": es_antisimetrica(A),
        "transitiva": es_transitiva(A),
    }


def detectar_ciclo(ady):
    """Búsqueda en profundidad iterativa con tres colores.

    Devuelve un ciclo como lista [v0, v1, ..., v0] o None si el grafo es acíclico.
    """
    n = len(ady)
    color = [0] * n            # 0 blanco, 1 gris (en la pila), 2 negro
    for s in range(n):
        if color[s]:
            continue
        camino, iters = [s], [0]
        color[s] = 1
        while camino:
            u = camino[-1]
            if iters[-1] < len(ady[u]):
                v = ady[u][iters[-1]]
                iters[-1] += 1
                if color[v] == 0:
                    color[v] = 1
                    camino.append(v)
                    iters.append(0)
                elif color[v] == 1:
                    return camino[camino.index(v):] + [v]
            else:
                color[u] = 2
                camino.pop()
                iters.pop()
    return None
