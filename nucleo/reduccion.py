"""Reducción transitiva (relaciones de cobertura) de un orden acíclico."""


def reduccion_transitiva(filas):
    """R_red = R+ \\ (R+ ∘ R+), con R+ dada como filas en bits.

    Para cada a, comp[a] = unión de las filas de los c con a R+ c; los b de la fila de a
    que no están en comp[a] son exactamente las coberturas de a (válido sin ciclos).
    """
    red = []
    for fi in filas:
        comp = 0
        m = fi
        while m:
            b = m & -m
            comp |= filas[b.bit_length() - 1]
            m ^= b
        red.append(fi & ~comp)
    return red


def prerrequisitos_redundantes(ady, filas_red):
    """Aristas (a, b) de R que no son coberturas (se deducen por transitividad)."""
    return [(a, b) for a, vec in enumerate(ady) for b in vec
            if not (filas_red[a] >> b) & 1]
