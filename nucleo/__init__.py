"""Núcleo matemático: mallas curriculares como relaciones de orden parcial.

Solo biblioteca estándar. Convención: una arista i -> j significa
"el curso i es prerrequisito directo del curso j".
"""
from .malla import Malla, MallaError, cargar_csv
from .propiedades import (es_reflexiva, es_irreflexiva, es_simetrica,
                          es_antisimetrica, es_transitiva, propiedades,
                          detectar_ciclo)
from .cierre import (warshall_triple, warshall_bits, cierre_bfs,
                     filas_a_matriz, matriz_a_filas)
from .reduccion import reduccion_transitiva, prerrequisitos_redundantes
from .orden import (minimales, maximales, niveles, cadena_mas_larga,
                    anticadena_maxima, es_orden_parcial)
from .topologico import contar_ordenes, enumerar_ordenes, EstadosExcedidos
from .consultas import habilita, requiere
from .analisis import analizar
from .simulacion import (habilitados, bloqueados, plan_por_semestres,
                         profundidad_restante, impacto)
