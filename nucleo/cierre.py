"""Cierre transitivo: Warshall (triple bucle y por filas en bits) y búsqueda en anchura.

Una relación cerrada se guarda como lista de filas: filas[i] es un entero cuyo bit j
vale 1 si (i, j) pertenece a R+.
"""


def matriz_a_filas(A):
    return [sum(1 << j for j, v in enumerate(fila) if v) for fila in A]


def filas_a_matriz(filas, n=None):
    n = len(filas) if n is None else n
    return [[(f >> j) & 1 for j in range(n)] for f in filas]


def warshall_triple(A, historial=False):
    """Warshall con triple bucle sobre matriz 0/1 (recurrencia W_k).

    Devuelve (W, operaciones, pasos). `operaciones` cuenta las actualizaciones
    W[i][j] <- W[i][j] o W[k][j] ejecutadas (solo si W[i][k] = 1).
    `pasos` es la lista de matrices W_0, ..., W_n si historial=True.
    """
    n = len(A)
    W = [fila[:] for fila in A]
    pasos = [[f[:] for f in W]] if historial else None
    ops = 0
    for k in range(n):
        Wk = W[k]
        for i in range(n):
            if W[i][k]:
                Wi = W[i]
                for j in range(n):
                    ops += 1
                    if Wk[j]:
                        Wi[j] = 1
        if historial:
            pasos.append([f[:] for f in W])
    return W, ops, pasos


def warshall_bits(ady):
    """Warshall con filas en bits: en cada k, las filas que alcanzan k reciben la fila k.

    Devuelve (filas, o_filas) con o_filas = número de operaciones OR de fila.
    """
    n = len(ady)
    filas = [0] * n
    for i, vecinos in enumerate(ady):
        for j in vecinos:
            filas[i] |= 1 << j
    ors = 0
    for k in range(n):
        bit, fk = 1 << k, filas[k]
        if not fk:
            continue
        for i in range(n):
            if filas[i] & bit:
                filas[i] |= fk
                ors += 1
    return filas, ors


def cierre_bfs(ady):
    """Cierre R+ por búsqueda en anchura desde cada vértice.

    s alcanza a v si hay un camino de longitud >= 1 de s a v; por eso s solo
    aparece en su propia fila si pertenece a un ciclo.
    Devuelve (filas, relajaciones) con relajaciones = aristas examinadas.
    """
    n = len(ady)
    filas = [0] * n
    relaj = 0
    for s in range(n):
        visto = bytearray(n)
        mascara = 0
        frente = [s]
        for u in frente:
            for v in ady[u]:
                relaj += 1
                if not visto[v]:
                    visto[v] = 1
                    mascara |= 1 << v
                    frente.append(v)
        filas[s] = mascara
    return filas, relaj
