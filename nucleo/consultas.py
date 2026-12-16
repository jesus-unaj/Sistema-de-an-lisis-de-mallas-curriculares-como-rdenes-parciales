"""Consultas sobre el cierre transitivo."""


def habilita(filas, i):
    """Cursos que se habilitan, directa o indirectamente, al aprobar el curso i (fila de R+)."""
    return [j for j in range(len(filas)) if (filas[i] >> j) & 1]


def requiere(filas, j):
    """Cursos que hay que aprobar antes que el curso j (columna de R+)."""
    return [i for i in range(len(filas)) if (filas[i] >> j) & 1]
