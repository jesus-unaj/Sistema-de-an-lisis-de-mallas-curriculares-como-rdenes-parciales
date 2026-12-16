"""Pruebas de propiedades con hypothesis."""
from hypothesis import given, settings, strategies as st

from nucleo import (warshall_bits, cierre_bfs, reduccion_transitiva, es_orden_parcial,
                    anticadena_maxima, cadena_mas_larga, contar_ordenes)
from experimentos.generadores import dag_aleatorio

grafos = st.builds(dag_aleatorio, st.integers(1, 12),
                   st.floats(0.0, 1.0), st.integers(0, 10**6))


@settings(max_examples=100, deadline=None)
@given(grafos)
def test_cierre_es_orden_parcial_y_coincide(ady):
    filas, _ = warshall_bits(ady)
    assert filas == cierre_bfs(ady)[0]
    assert es_orden_parcial(filas)


@settings(max_examples=100, deadline=None)
@given(grafos)
def test_reduccion_tiene_el_mismo_cierre(ady):
    filas, _ = warshall_bits(ady)
    red = reduccion_transitiva(filas)
    ady_red = [[j for j in range(len(red)) if (f >> j) & 1] for f in red]
    assert warshall_bits(ady_red)[0] == filas


@settings(max_examples=100, deadline=None)
@given(grafos)
def test_dilworth_cadena_por_anticadena(ady):
    # n <= ancho * altura (cada nivel tiene a lo sumo `ancho` cursos)
    filas, _ = warshall_bits(ady)
    assert len(ady) <= len(anticadena_maxima(filas)) * len(cadena_mas_larga(ady))


@settings(max_examples=60, deadline=None)
@given(grafos)
def test_quitar_prerrequisitos_no_reduce_planes(ady):
    base = contar_ordenes(ady)
    if any(ady):
        i = next(k for k, v in enumerate(ady) if v)
        menos = [list(v) for v in ady]
        menos[i].pop()
        assert contar_ordenes(menos) >= base
