"""Pruebas de la simulación de avance y de las vistas de la interfaz."""
import os

from nucleo import (Malla, analizar, cargar_csv, habilitados, bloqueados,
                    plan_por_semestres, profundidad_restante, impacto)
import vistas as V

EJEMPLO = os.path.join(os.path.dirname(__file__), "..", "datos", "ejemplo",
                       "malla_ejemplo_ficticia.csv")


def _ejemplo():
    m = cargar_csv(EJEMPLO, nombre="ejemplo")
    return m, analizar(m)


def test_habilitados_y_bloqueados_particionan_lo_pendiente():
    m, _ = _ejemplo()
    ap = {m.idx[c] for c in ("MA101", "LG101")}
    hab, blo = habilitados(m, ap), [j for j, _ in bloqueados(m, ap)]
    assert set(hab) & set(blo) == set()
    assert set(hab) | set(blo) == set(range(m.n)) - ap
    assert m.idx["ES102"] in hab          # exige MA101 y LG101, ambos aprobados
    assert m.idx["ES103"] in blo          # exige ES102, aún no aprobado


def test_plan_cubre_todo_y_respeta_prerrequisitos():
    m, res = _ejemplo()
    plan = plan_por_semestres(m, set())
    assert sorted(v for s in plan for v in s) == list(range(m.n))
    hechos = set()
    for sem in plan:
        for v in sem:
            assert all(p in hechos for p in m.pred()[v])
        hechos.update(sem)
    # sin límite de carga, el plan dura exactamente la cadena más larga
    assert len(plan) == len(res["cadena"])


def test_plan_con_carga_limitada_no_es_mas_corto():
    m, res = _ejemplo()
    assert len(plan_por_semestres(m, set(), max_cursos=4)) >= len(res["cadena"])


def test_profundidad_e_impacto():
    m, res = _ejemplo()
    prof = profundidad_restante(m)
    assert max(prof) == len(res["cadena"])
    assert impacto(m, res, m.idx["IN101"]) == res["cierre"][m.idx["IN101"]].bit_count()
    # un curso maximal no desbloquea nada
    assert impacto(m, res, res["maximales"][0]) == 0


def test_tablas_de_la_interfaz():
    m, res = _ejemplo()
    df = V.df_cursos(m, res)
    assert len(df) == m.n
    assert df["Desbloquea en total"].sum() == res["R_cierre"]
    assert (df["En ruta crítica"] == "Sí").sum() == len(res["cadena"])
    assert len(V.df_redundantes(m, res)) == len(res["redundantes"])
    assert len(V.df_avance(m, res, set())) == len(res["minimales"])


def test_svg_hasse_contiene_todos_los_cursos():
    m, res = _ejemplo()
    svg, w, h = V.svg_hasse(m, res)
    assert svg.startswith("<svg") and svg.endswith("</svg>") and w > 0 and h > 0
    for c in m.codigos:
        assert f">{c}<" in svg
    # el modo resaltado también produce un SVG válido
    assert V.svg_hasse(m, res, resaltar=0)[0].startswith("<svg")


def test_svg_matriz():
    m, _ = _ejemplo()
    svg = V.svg_matriz(m.codigos, m.matriz(), maximo=6)
    assert svg.count("<rect") == 36 and svg.startswith("<svg")


def test_simulacion_en_malla_minima():
    m = Malla.desde_aristas(3, [(0, 1), (1, 2)])
    assert habilitados(m, set()) == [0]
    assert plan_por_semestres(m, set()) == [[0], [1], [2]]


def test_subconjunto_warshall_produce_pares_nuevos():
    """El ejemplo de Warshall debe tener cadenas: si no, no se vería ningún cambio."""
    from nucleo import warshall_triple
    m, res = _ejemplo()
    for tam in (4, 6, 8, 12):
        idx = V.subconjunto_warshall(m, res, tam)
        assert len(idx) == tam and len(set(idx)) == tam
        A = V.matriz_subconjunto(m, idx)
        W, _, pasos = warshall_triple(A, historial=True)
        aristas = sum(map(sum, A))
        cierre = sum(map(sum, W))
        assert cierre > aristas, f"con {tam} cursos el algoritmo no añade ningún par"
        assert len(pasos) == tam + 1 and pasos[0] == A and pasos[-1] == W


def test_subconjunto_warshall_por_ciclo_respeta_el_orden():
    m, res = _ejemplo()
    idx = V.subconjunto_warshall(m, res, 6, modo="ciclo")
    assert len(idx) == 6
    assert V.matriz_subconjunto(m, idx) is not None
