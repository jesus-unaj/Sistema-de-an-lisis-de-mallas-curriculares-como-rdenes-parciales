"""Validación mínima del enunciado (Proyecto 4)."""
import os

from nucleo import (cargar_csv, analizar, filas_a_matriz, es_transitiva,
                    es_orden_parcial, contar_ordenes, Malla, detectar_ciclo)

EJEMPLO = os.path.join(os.path.dirname(__file__), "..", "datos", "ejemplo",
                       "malla_ejemplo_ficticia.csv")


def test_cierre_transitivo_y_orden_parcial():
    r = analizar(cargar_csv(EJEMPLO))
    assert r["valida"] and r["orden_parcial"]
    assert es_transitiva(filas_a_matriz(r["cierre"]))


def test_malla_con_ciclo_es_invalida():
    m = Malla.desde_aristas(3, [(0, 1), (1, 2), (2, 0)])
    assert detectar_ciclo(m.ady()) is not None
    assert analizar(m)["valida"] is False


def test_ordenes_topologicos_conocidos():
    # n elementos sin prerrequisitos: n! ; cadena: 1 ; diamante 0->1,2->3: 2
    assert contar_ordenes([[] for _ in range(5)]) == 120
    assert contar_ordenes([[1], [2], [3], []]) == 1
    assert contar_ordenes([[1, 2], [3], [3], []]) == 2


def test_redundancia_detectada():
    # 0->1->2 y 0->2: la arista 0->2 es redundante
    m = Malla.desde_aristas(3, [(0, 1), (1, 2), (0, 2)])
    r = analizar(m)
    assert r["redundantes"] == [(0, 2)] and r["R_red"] == 2
    assert len(r["cadena"]) == 3 and len(r["anticadena"]) == 1
