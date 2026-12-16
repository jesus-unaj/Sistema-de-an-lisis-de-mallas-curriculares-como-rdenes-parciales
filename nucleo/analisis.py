"""Análisis completo de una malla (usado por la interfaz y los experimentos)."""
from .propiedades import propiedades, detectar_ciclo
from .cierre import warshall_bits
from .reduccion import reduccion_transitiva, prerrequisitos_redundantes
from .orden import (minimales, maximales, cadena_mas_larga, anticadena_maxima,
                    es_orden_parcial, niveles)


def analizar(malla):
    ady = malla.ady()
    A = malla.matriz()
    res = {"n": malla.n, "R": sum(len(v) for v in ady),
           "propiedades": propiedades(A), "ciclo": detectar_ciclo(ady)}
    res["valida"] = res["ciclo"] is None
    if not res["valida"]:
        return res
    filas, _ = warshall_bits(ady)
    red = reduccion_transitiva(filas)
    res.update(
        cierre=filas,
        reduccion=red,
        R_cierre=sum(f.bit_count() for f in filas),
        R_red=sum(f.bit_count() for f in red),
        redundantes=prerrequisitos_redundantes(ady, red),
        minimales=minimales(ady),
        maximales=maximales(ady),
        niveles=niveles(ady),
        cadena=cadena_mas_larga(ady),
        anticadena=anticadena_maxima(filas),
        orden_parcial=es_orden_parcial(filas),
    )
    return res
