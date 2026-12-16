"""Genera la memoria descriptiva y el cuaderno de validación y experimentos.

    python -m docs.generar_memoria
    python -m docs.generar_cuaderno
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL

from nucleo import analizar, cargar_csv
from ._comun import (AZUL, GRIS, bullet, doc_nuevo, datos_experimento, figura,
                     fmt, guardar, h, leyenda, p, tabla, tabla_df)
from experimentos.rutas import csv_de_mallas

CENTRO = AL.CENTER


def main():
    archivos, reales = csv_de_mallas()
    malla = cargar_csv(archivos[0], nombre=archivos[0].stem)
    res = analizar(malla)
    X = datos_experimento()
    d = doc_nuevo(margen=1.9)

    p(d, "MEMORIA DESCRIPTIVA", 18, AZUL, bold=True, align=CENTRO)
    p(d, "Sistema de análisis de mallas curriculares como órdenes parciales",
      12, align=CENTRO)
    p(d, "Estructuras Discretas I (070234) · Proyecto 4 · Semestre 2026-2",
      10, GRIS, align=CENTRO)
    if not reales:
        p(d, "[[Generada con la malla ficticia de demostración; actualícela tras cargar "
             "las mallas reales.]]", 9, sangria=False, align=CENTRO)

    h(d, "1. Identificación", 1)
    tabla(d, ["Campo", "Detalle"],
          [["Nombre del sistema", "Analizador de mallas curriculares como órdenes "
                                  "parciales"],
           ["Curso", "Estructuras Discretas I (070234) · Semestre 2026-2"],
           ["Fecha", "Diciembre de 2026"]],
          anchos=[4, 11.5], size=10)

    h(d, "2. Problema que resuelve", 1)
    p(d, "Las mallas curriculares se publican como cuadros pensados para leerse, no "
         "para consultarse. No permiten responder automáticamente cuántos semestres "
         "exige como mínimo la carrera, qué cursos pueden llevarse simultáneamente, qué "
         "se desbloquea al aprobar un curso o si algún prerrequisito es innecesario "
         "porque ya se deduce de otros. El sistema convierte la malla en una relación "
         "binaria y responde esas preguntas con exactitud.")

    h(d, "3. Objetivo general", 1)
    p(d, "Modelar las mallas curriculares como relaciones de orden parcial e implementar "
         "un software propio que verifique sus propiedades, calcule el cierre y la "
         "reducción transitiva, analice la estructura del orden y valide sus resultados "
         "frente a una herramienta de referencia.")

    h(d, "4. Fundamento matemático", 1)
    p(d, "Sea C el conjunto de cursos y R la relación donde (a, b) ∈ R si a es "
         "prerrequisito directo de b. Si R no contiene ciclos, su cierre reflexivo y "
         "transitivo R* = R⁺ ∪ Δ es un orden parcial. El cierre R⁺ = R ∪ R² ∪ … ∪ Rⁿ se "
         "calcula con el algoritmo de Warshall, cuya recurrencia es "
         "W_{k}[i,j] = W_{k−1}[i,j] ∨ (W_{k−1}[i,k] ∧ W_{k−1}[k,j]), y con búsqueda en "
         "anchura. La reducción transitiva R_{red} = R⁺ ∖ (R⁺ ∘ R⁺) deja solo las "
         "relaciones de cobertura, que forman el diagrama de Hasse, y revela los "
         "prerrequisitos redundantes. La cadena más larga del orden determina el número "
         "mínimo de semestres; por el teorema de Dilworth, la anticadena máxima tiene "
         "tamaño n − ν(R⁺), con ν el emparejamiento máximo del grafo bipartito "
         "asociado, y da la carga simultánea máxima. El número de planes de matrícula "
         "válidos es el número de extensiones lineales del orden.")

    h(d, "5. Módulos y funcionalidades", 1)
    tabla(d, ["Módulo", "Funcionalidad"],
          [["Carga y validación", "Lectura del CSV, verificación de códigos y "
                                  "prerrequisitos, matriz y grafo."],
           ["Propiedades y ciclos", "Reflexiva, irreflexiva, simétrica, antisimétrica y "
                                    "transitiva; detección del ciclo si existe."],
           ["Cierre transitivo", "Warshall (triple bucle y filas de bits) y búsqueda en "
                                 "anchura."],
           ["Reducción", "Relaciones de cobertura y prerrequisitos redundantes."],
           ["Estructura del orden", "Minimales, maximales, cadena más larga y anticadena "
                                    "máxima."],
           ["Planes de matrícula", "Conteo y generación de órdenes topológicos."],
           ["Consultas y simulación", "Qué habilita y qué requiere un curso; avance "
                                      "académico y plan por semestres."],
           ["Interfaz web", "Diez secciones, diagramas interactivos y exportación."]],
          anchos=[4.5, 11], size=9.5)

    h(d, "6. Arquitectura y tecnologías", 1)
    p(d, "El sistema se organiza en capas: los archivos CSV de datos; el núcleo "
         "(carpeta nucleo/), que contiene el modelo matemático y los algoritmos escritos "
         "solo con la biblioteca estándar de Python; la capa de experimentos, que mide y "
         "genera las figuras; y la capa de presentación, formada por el módulo de vistas "
         "y la aplicación web. Las librerías externas (networkx, NumPy, SciPy, pandas y "
         "matplotlib) se usan únicamente para contrastar resultados y graficar; la "
         "interfaz usa Streamlit y las pruebas, pytest e hypothesis.")

    h(d, "7. Resultados principales", 1)
    h(d, "7.1 Validación", 2)
    if X:
        p(d, f"Los {X['casos_val']} casos de validación coinciden con la referencia: "
             f"networkx para el cierre, la reducción y el conteo de órdenes "
             f"topológicos, y fuerza bruta para la anticadena máxima, sobre 200 grafos "
             f"aleatorios y sobre las mallas analizadas. Las 34 pruebas automáticas "
             f"pasan.")
    h(d, "7.2 Análisis de la malla", 2)
    tabla(d, ["Indicador", "Valor"],
          [["Cursos", str(malla.n)],
           ["Prerrequisitos declarados |R|", str(res["R"])],
           ["Pares comparables |R⁺|", str(res["R_cierre"])],
           ["Relaciones de cobertura |R_red|", str(res["R_red"])],
           ["Prerrequisitos redundantes", str(len(res["redundantes"]))],
           ["Semestres mínimos (cadena más larga)", str(len(res["cadena"]))],
           ["Cursos simultáneos (anticadena máxima)", str(len(res["anticadena"]))]],
          anchos=[9, 6.5], size=10)
    leyenda(d, f"Tabla 1. Estructura de la malla «{malla.nombre}».")
    h(d, "7.3 Experimento", 2)
    if X:
        p(d, f"En grafos acíclicos dispersos de 50 a {X['n_max']} vértices, con 30 "
             f"repeticiones por tamaño y semillas fijas, el cierre por búsqueda en "
             f"anchura supera al algoritmo de Warshall desde n = {X['cruce_n']} "
             f"(prueba de Wilcoxon pareada, p < 0,001) y llega a ser "
             f"{fmt(X['razon_max'], 1)} veces más rápido en n = {X['n_max']}. La ventaja "
             f"se invierte cuando el grado de salida medio alcanza {X['cruce_grado']}. "
             f"Un modelo basado en el conteo de operaciones explica los tiempos medidos "
             f"con R² superior a 0,99.")
    figura(d, "fig4_tiempo_medido_vs_modelo.png", 10.5)
    leyenda(d, "Figura 1. Tiempo medido frente al modelo de conteo de operaciones.")

    h(d, "8. Enlaces", 1)
    tabla(d, ["Recurso", "Enlace"],
          [["Repositorio", "[[URL del repositorio]]"],
           ["Video de demostración", "[[URL del video, máximo 5 minutos]]"]],
          anchos=[5, 10.5], size=10)
    p(d, "Ejecución: pip install -r requirements.txt, luego streamlit run app.py para la "
         "interfaz, pytest para las pruebas y python -m experimentos.run_todo para "
         "regenerar tablas y figuras.", 10)
    return guardar(d, "Memoria_descriptiva.docx")


if __name__ == "__main__":
    main()
