"""Genera el cuaderno de validación y experimentos (Word + CSV de resultados).

    python -m docs.generar_cuaderno
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL

from ._comun import (AZUL, GRIS, RES, bullet, codigo, csv, datos_experimento,
                     doc_nuevo, figura, fmt, guardar, h, leyenda, p, tabla,
                     tabla_mallas,
                     tabla_df)

CENTRO = AL.CENTER

ARCHIVOS = [
    ("validacion.csv", "Casos de validación contra networkx y fuerza bruta."),
    ("estructura_mallas.csv", "Estructura de cada malla analizada."),
    ("prueba_H2.csv", "Contraste de la hipótesis H2 sobre prerrequisitos redundantes."),
    ("tiempos_barrido_n_crudo.csv", "Datos crudos: una fila por grafo medido, barrido "
                                    "por tamaño."),
    ("tabla_barrido_n.csv", "Resumen por tamaño: medianas, intervalos y prueba de "
                            "Wilcoxon."),
    ("tiempos_barrido_densidad_crudo.csv", "Datos crudos del barrido por densidad."),
    ("tabla_barrido_densidad.csv", "Resumen por grado de salida medio."),
    ("ajuste_modelo.csv", "Ajuste del modelo de conteo de operaciones."),
    ("exponentes_loglog.csv", "Exponentes empíricos en escala logarítmica."),
    ("ordenes_vs_eliminados.csv", "Órdenes topológicos al eliminar prerrequisitos."),
]


def main():
    X = datos_experimento()
    d = doc_nuevo(margen=2.2)
    p(d, "CUADERNO DE VALIDACIÓN Y EXPERIMENTOS", 17, AZUL, bold=True, align=CENTRO)
    p(d, "Proyecto 4 · Mallas curriculares como órdenes parciales", 12, align=CENTRO)
    p(d, "Estructuras Discretas I (070234) · Universidad Nacional de Juliaca · "
         "Semestre 2026-2", 10, GRIS, align=CENTRO)
    p(d, "[[Integrante 1]] · [[Integrante 2]] · [[Integrante 3]] · [[Integrante 4]]",
      10, align=CENTRO)

    h(d, "1. Cómo regenerar todo", 1)
    p(d, "Todas las tablas y figuras de este cuaderno se producen con un solo comando, "
         "con semillas fijas, de modo que cualquier persona puede reproducirlas:")
    codigo(d, ["python -m experimentos.run_todo"])
    p(d, "Las tablas quedan en la carpeta resultados/ en formato CSV y las figuras en "
         "figuras/ en PNG a 300 dpi. Este documento se regenera con:")
    codigo(d, ["python -m docs.generar_cuaderno"])
    p(d, "Las semillas son 1000·n + s para el barrido por tamaño, con s de 0 a 29, y "
         "7000 + 31·grado + s para el barrido por densidad. El recolector de basura se "
         "desactiva durante cada medición y los dos algoritmos se miden sobre el mismo "
         "grafo, lo que permite usar pruebas pareadas.")
    if X is None:
        p(d, "[[No se encontraron resultados: ejecute el comando anterior.]]")
        return guardar(d, "Cuaderno_validacion_experimentos.docx")

    h(d, "2. Entorno de ejecución", 1)
    tabla(d, ["Elemento", "Valor"],
          [["Equipo", "[[Modelo de procesador, memoria y sistema operativo]]"],
           ["Python", "[[versión]]"],
           ["Librerías", "[[salida de pip freeze para networkx, numpy, scipy, pandas]]"],
           ["Fecha de ejecución", "[[fecha]]"]],
          anchos=[4, 11.5], size=10)
    p(d, "Complete esta tabla con los datos del equipo donde ejecutó los experimentos; "
         "los tiempos dependen de la máquina.", 9, GRIS)

    h(d, "3. Casos de validación", 1)
    v = X["val"]
    p(d, f"De los {len(v)} casos, {int(v.coincide.sum())} coinciden con la referencia. "
         f"La referencia es networkx para el cierre, la reducción y el conteo de órdenes "
         f"topológicos, y la fuerza bruta sobre todos los subconjuntos para la "
         f"anticadena máxima.")
    tabla_df(d, v.rename(columns={"caso": "Caso",
                                  "valor_teorico_o_referencia": "Referencia",
                                  "valor_software": "Software",
                                  "coincide": "¿Coincide?"}), size=8.5)
    leyenda(d, "Tabla 1. Casos de validación (resultados/validacion.csv).")

    h(d, "4. Estructura de las mallas", 1)
    tabla_df(d, tabla_mallas(X["est"]), size=9)
    leyenda(d, "Tabla 2. Estructura de las mallas analizadas "
               "(resultados/estructura_mallas.csv).")
    if not X["reales"]:
        p(d, "[[Estos valores corresponden a la malla ficticia de demostración. Cargue "
             "las mallas reales en datos/mallas/ y regenere.]]")

    h(d, "5. Experimento 1: efecto del tamaño", 1)
    p(d, "Grafos acíclicos aleatorios con grado de salida medio 3; 30 repeticiones por "
         "tamaño. Hipótesis H1: en grafos dispersos la búsqueda en anchura supera al "
         "algoritmo de Warshall a partir de cierto n.")
    tabla_df(d, X["n"], size=7, redondeo=3)
    leyenda(d, "Tabla 3. Resumen por tamaño (resultados/tabla_barrido_n.csv).")
    p(d, f"Cruce de los algoritmos: n = {X['cruce_n']}. Razón de medianas en "
         f"n = {X['n_max']}: {fmt(X['razon_max'], 2)}. En todos los tamaños a partir del "
         f"cruce, la prueba de Wilcoxon unilateral pareada da p < 0,001.")
    figura(d, "fig4_tiempo_medido_vs_modelo.png", 13)
    leyenda(d, "Figura 1. Tiempo medido y modelo de conteo de operaciones.")
    tabla_df(d, X["ajuste"], size=9, redondeo=6)
    leyenda(d, "Tabla 4. Ajuste del modelo (resultados/ajuste_modelo.csv).")
    tabla_df(d, X["exp"], size=9)
    leyenda(d, "Tabla 5. Exponentes en escala logarítmica.")

    h(d, "6. Experimento 2: efecto de la densidad", 1)
    p(d, f"Con n = 500 fijo se varía el grado de salida medio de 1 a 128. La ventaja de "
         f"la búsqueda en anchura se invierte a partir de {X['cruce_grado']}.")
    tabla_df(d, X["d"], size=7, redondeo=3)
    leyenda(d, "Tabla 6. Resumen por densidad (resultados/tabla_barrido_densidad.csv).")
    figura(d, "fig5_densidad.png", 12.5)
    leyenda(d, "Figura 2. Efecto de la densidad.")

    h(d, "7. Experimento 3: planes de matrícula", 1)
    o = X["ord"]
    if o is not None and len(o):
        base = int(o[o.k == 0].ordenes.iloc[0])
        n_base = f"{base:,}".replace(",", " ")
        p(d, f"Se cuentan los órdenes topológicos de un subconjunto de cursos y se "
             f"repite el conteo eliminando k prerrequisitos al azar, con 10 "
             f"repeticiones por k. Con todos los prerrequisitos hay {n_base} planes "
             f"válidos.")
        g = o.groupby("k").agg(ordenes_medio=("ordenes", "mean"),
                               log10_medio=("log10_ordenes", "mean")).reset_index()
        tabla_df(d, g, size=9, redondeo=3)
        leyenda(d, "Tabla 7. Planes según prerrequisitos eliminados.")
    figura(d, "fig3_ordenes_vs_eliminados.png", 12.5)
    leyenda(d, "Figura 3. Órdenes topológicos frente a prerrequisitos eliminados.")

    h(d, "8. Figuras adicionales", 1)
    figura(d, "fig1_warshall_paso_a_paso.png", 15)
    leyenda(d, "Figura 4. Algoritmo de Warshall paso a paso.")
    figura(d, "fig2_hasse_ruta_critica.png", 15)
    leyenda(d, "Figura 5. Diagrama de Hasse con la ruta crítica.")

    h(d, "9. Archivos de datos crudos", 1)
    p(d, "Los siguientes archivos acompañan este cuaderno en la carpeta resultados/ y "
         "contienen los datos sin procesar que respaldan cada tabla y figura.")
    filas = []
    for nombre, desc in ARCHIVOS:
        ruta = RES / nombre
        n_filas = len(csv(nombre)) if ruta.exists() else 0
        filas.append([nombre, desc, f"{n_filas} filas" if n_filas else "[[falta]]"])
    tabla(d, ["Archivo", "Contenido", "Tamaño"], filas, anchos=[5, 8.5, 2], size=9)
    leyenda(d, "Tabla 8. Archivos de datos crudos entregados.")
    return guardar(d, "Cuaderno_validacion_experimentos.docx")


if __name__ == "__main__":
    main()
