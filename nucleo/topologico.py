"""Conteo y generación de órdenes topológicos (planes de matrícula válidos)."""


class EstadosExcedidos(RuntimeError):
    """El conteo por ideales superó el máximo de estados permitido."""


def _pred_masks(ady):
    n = len(ady)
    pm = [0] * n
    for u, vec in enumerate(ady):
        for v in vec:
            pm[v] |= 1 << u
    return pm


def contar_ordenes(ady, max_estados=3_000_000):
    """Número de órdenes topológicos e(P) por programación dinámica sobre ideales.

    f(S) = suma de f(S ∪ {v}) para v minimal fuera de S;  f(todos) = 1;  e(P) = f(∅).
    El número de estados es el de ideales de orden (hasta 2^n en el peor caso).
    """
    n = len(ady)
    pm = _pred_masks(ady)
    lleno = (1 << n) - 1
    memo = {lleno: 1}

    def f(S):
        r = memo.get(S)
        if r is not None:
            return r
        total = 0
        libres = lleno & ~S
        while libres:
            b = libres & -libres
            libres ^= b
            if pm[b.bit_length() - 1] & ~S == 0:
                total += f(S | b)
        memo[S] = total
        if len(memo) > max_estados:
            raise EstadosExcedidos(f"más de {max_estados} estados")
        return total

    return f(0)


def enumerar_ordenes(ady, limite=None):
    """Genera órdenes topológicos (listas de vértices) por retroceso."""
    n = len(ady)
    pm = _pred_masks(ady)
    actual = []
    cuenta = [0]

    def rec(S):
        if len(actual) == n:
            yield list(actual)
            return
        for v in range(n):
            if not (S >> v) & 1 and pm[v] & ~S == 0:
                actual.append(v)
                yield from rec(S | (1 << v))
                actual.pop()

    for orden in rec(0):
        yield orden
        cuenta[0] += 1
        if limite is not None and cuenta[0] >= limite:
            return
