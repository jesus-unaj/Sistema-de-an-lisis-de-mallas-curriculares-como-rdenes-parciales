"""Simulación del avance académico sobre el orden parcial.

Dado un conjunto de cursos aprobados, decide qué cursos están habilitados
(todos sus prerrequisitos directos aprobados) y cuántos semestres faltan.
"""


def habilitados(malla, aprobados):
    """Cursos que el estudiante puede matricular ahora.

    `aprobados` es un conjunto de índices. Un curso está habilitado si no está
    aprobado y todos sus prerrequisitos directos sí lo están.
    """
    pred = malla.pred()
    return [j for j in range(malla.n)
            if j not in aprobados and all(i in aprobados for i in pred[j])]


def bloqueados(malla, aprobados):
    """Cursos no aprobados a los que les falta algún prerrequisito directo.

    Devuelve pares (curso, lista de prerrequisitos que le faltan).
    """
    pred = malla.pred()
    out = []
    for j in range(malla.n):
        if j in aprobados:
            continue
        faltan = [i for i in pred[j] if i not in aprobados]
        if faltan:
            out.append((j, faltan))
    return out


def plan_por_semestres(malla, aprobados, max_cursos=None):
    """Reparte los cursos pendientes en semestres, tomando en cada uno todos
    los cursos habilitados (hasta `max_cursos`, los de mayor prioridad).

    La prioridad es la longitud de la cadena más larga que empieza en el curso:
    los cursos que desbloquean rutas largas se cursan antes. Devuelve la lista
    de semestres, cada uno con los índices de sus cursos.
    """
    restantes = set(range(malla.n)) - set(aprobados)
    if not restantes:
        return []
    prio = profundidad_restante(malla)
    hechos = set(aprobados)
    semestres = []
    while restantes:
        libres = [j for j in sorted(restantes, key=lambda x: (-prio[x], malla.codigos[x]))
                  if all(i in hechos for i in malla.pred()[j])]
        if not libres:                       # solo ocurre si hay un ciclo
            break
        if max_cursos:
            libres = libres[:max_cursos]
        semestres.append(libres)
        hechos.update(libres)
        restantes -= set(libres)
    return semestres


def profundidad_restante(malla):
    """Cursos de la cadena más larga que empieza en cada curso (él incluido)."""
    from .orden import orden_topologico
    ady = malla.ady()
    orden = orden_topologico(ady)
    prof = [1] * malla.n
    for u in reversed(orden):
        for v in ady[u]:
            if prof[v] + 1 > prof[u]:
                prof[u] = prof[v] + 1
    return prof


def impacto(malla, res, curso):
    """Cuántos cursos desbloquea (directa o indirectamente) aprobar `curso`."""
    return res["cierre"][curso].bit_count()
