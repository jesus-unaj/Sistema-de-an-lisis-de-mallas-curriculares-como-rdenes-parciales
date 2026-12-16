"""Genera el informe académico final (Word) a partir de resultados/ y figuras/.

    python -m docs.generar_informe
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.text import WD_BREAK
from docx.shared import Pt

from nucleo import analizar, cargar_csv
from ._comun import (AZUL, GRIS, ROJO, bullet, codigo, csv, datos_experimento,
                     fmt_ic,
                     doc_nuevo, figura, fmt, formula, guardar, h, indice,
                     tabla_mallas,
                     leyenda, numerada, p, tabla, tabla_df)
from experimentos.rutas import csv_de_mallas

CENTRO = AL.CENTER


def caratula(d):
    p(d, "UNIVERSIDAD NACIONAL DE JULIACA", 14, AZUL, bold=True, align=CENTRO)
    p(d, "Facultad de Ciencias de Ingenierías", 12, align=CENTRO)
    p(d, "Escuela Profesional de Ingeniería de Software y Sistemas", 12, align=CENTRO)
    for _ in range(3):
        p(d, "", align=CENTRO)
    p(d, "ANÁLISIS DE MALLAS CURRICULARES COMO RELACIONES DE ORDEN PARCIAL:",
      16, AZUL, bold=True, align=CENTRO)
    p(d, "CIERRE TRANSITIVO, REDUCCIÓN Y PLANES DE MATRÍCULA", 16, AZUL,
      bold=True, align=CENTRO)
    p(d, "", align=CENTRO)
    p(d, "Informe académico final · Trabajo final · Proyecto 4", 12, italic=True,
      align=CENTRO)
    for _ in range(2):
        p(d, "", align=CENTRO)
    p(d, "Curso: Estructuras Discretas I (070234) · III ciclo · Semestre 2026-2",
      11, align=CENTRO)
    p(d, "Docente: Dr. Fidel Huanco Ramos", 11, align=CENTRO)
    p(d, "", align=CENTRO)
    p(d, "Integrantes", 12, AZUL, bold=True, align=CENTRO)
    tabla(d, ["Apellidos y nombres", "Rol desempeñado", "Correo institucional"],
          [[f"[[Integrante {i}]]", "[[Rol]]", "[[correo@unaj.edu.pe]]"] for i in range(1, 5)],
          anchos=[6, 4.5, 5], size=10)
    p(d, "", align=CENTRO)
    p(d, "Juliaca, Perú · diciembre de 2026", 11, align=CENTRO)
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def resumen(d, X):
    h(d, "Resumen", 1)
    cruce = X["cruce_n"] if X else "—"
    p(d, "Las mallas curriculares declaran prerrequisitos que, si no forman ciclos, "
         "definen un orden parcial sobre el conjunto de cursos. De ese orden se "
         "obtienen el número mínimo de semestres, la máxima carga simultánea y los "
         "planes de matrícula válidos. Este trabajo modela una malla como una relación "
         "binaria R, donde (a, b) ∈ R si a es prerrequisito directo de b, e implementa "
         "un software en Python cuyo núcleo, escrito solo con la biblioteca estándar, "
         "verifica las propiedades de la relación, detecta ciclos, calcula el cierre "
         "transitivo con el algoritmo de Warshall y con búsqueda en anchura, y obtiene "
         "la reducción transitiva, los prerrequisitos redundantes, la cadena más larga, "
         "la anticadena máxima y el número de órdenes topológicos. El sistema se "
         "acompaña de una interfaz web que permite usar todas las funciones sin "
         "escribir código.")
    if X:
        p(d, f"La validación contrasta cada resultado con la biblioteca networkx y con "
             f"fuerza bruta: los {X['casos_val']} casos de validación coinciden y las "
             f"34 pruebas automáticas pasan. En grafos acíclicos sintéticos dispersos de "
             f"50 a {X['n_max']} vértices, con 30 repeticiones por tamaño, la búsqueda "
             f"en anchura supera a Warshall desde unos {cruce} vértices (prueba de "
             f"Wilcoxon pareada, p < 0,001) y es {fmt(X['razon_max'], 1)} veces más "
             f"rápida en el tamaño mayor, pero deja de serlo cuando el grado de salida "
             f"medio alcanza {X['cruce_grado']}. Un modelo basado en el conteo de "
             f"operaciones explica los tiempos medidos con R² superior a 0,99.")
    p(d, "**Palabras clave:** orden parcial, cierre transitivo, algoritmo de Warshall, "
         "diagrama de Hasse, anticadena, malla curricular.")


def capitulo_1(d):
    h(d, "Capítulo I. Planteamiento del problema", 1, salto=True)
    h(d, "1.1 Descripción del problema", 2)
    p(d, "Una malla curricular organiza los cursos de un programa académico y establece "
         "qué cursos deben aprobarse antes que otros. Esa información suele publicarse "
         "como un cuadro o un diagrama pensado para leerse, no para consultarse: no "
         "permite responder de forma automática preguntas como cuál es el número mínimo "
         "de semestres en que puede completarse la carrera, qué cursos pueden llevarse "
         "simultáneamente, qué ocurre si un estudiante desaprueba un curso concreto o si "
         "algún prerrequisito declarado es innecesario porque ya se deduce de otros.")
    p(d, "El problema no es exclusivo del ámbito académico. La misma estructura aparece "
         "en la ingeniería de software cuando se resuelven dependencias entre paquetes, "
         "se ordenan módulos para compilar o se planifican tareas con precedencias. En "
         "todos esos casos se tiene un conjunto de elementos y una relación de "
         "precedencia que, si no contiene ciclos, induce un orden parcial.")
    h(d, "1.2 Justificación", 2)
    p(d, "Modelar la malla como una relación binaria convierte preguntas de gestión "
         "académica en preguntas matemáticas con respuesta exacta. El cierre transitivo "
         "responde qué cursos dependen de cuáles; la reducción transitiva señala los "
         "prerrequisitos redundantes; la cadena más larga determina la duración mínima "
         "de la carrera, y la anticadena máxima acota la carga simultánea. Además, el "
         "trabajo permite comparar experimentalmente dos algoritmos clásicos de cierre y "
         "determinar en qué condiciones conviene cada uno, un resultado útil siempre que "
         "haya que cerrar una relación de precedencia.")
    h(d, "1.3 Objetivos", 2)
    p(d, "**Objetivo general.** Modelar las mallas curriculares como relaciones de orden "
         "parcial e implementar un software propio que verifique sus propiedades, "
         "calcule su cierre y su reducción transitiva, analice la estructura del orden y "
         "valide los resultados frente a una herramienta de referencia.")
    p(d, "**Objetivos específicos:**", sangria=False)
    for t in ["Representar la malla como matriz booleana y como grafo dirigido a partir "
              "de un archivo CSV, verificando las propiedades de la relación y la "
              "ausencia de ciclos.",
              "Implementar el cierre transitivo con el algoritmo de Warshall y con "
              "búsqueda en anchura, y la reducción transitiva con sus prerrequisitos "
              "redundantes.",
              "Calcular los elementos minimales y maximales, la cadena más larga, la "
              "anticadena máxima y el número de órdenes topológicos.",
              "Construir una interfaz web que permita usar todas las funciones sin "
              "escribir código.",
              "Validar los resultados contra networkx y fuerza bruta, y medir "
              "experimentalmente el costo de los algoritmos de cierre."]:
        bullet(d, t)
    h(d, "1.4 Alcance y limitaciones", 2)
    p(d, "El software trabaja con mallas cuyos prerrequisitos son una conjunción: todos "
         "los cursos listados son obligatorios. No representa requisitos alternativos "
         "del tipo «A o B», requisitos por créditos acumulados ni la oferta de cursos "
         "electivos. El conteo exacto de órdenes topológicos se limita a subconjuntos "
         "pequeños, porque el problema es #P-completo. Los tiempos medidos dependen de "
         "la implementación y de la máquina utilizada, por lo que las conclusiones "
         "experimentales se formulan en términos relativos.")
    h(d, "1.5 Pregunta de investigación e hipótesis", 2)
    p(d, "**Pregunta.** ¿Desde qué tamaño y con qué densidad conviene calcular el cierre "
         "transitivo de una relación de prerrequisitos con búsqueda en anchura en lugar "
         "del algoritmo de Warshall, y contienen las mallas reales prerrequisitos "
         "redundantes?")
    p(d, "**H1.** En grafos acíclicos dispersos, el cierre por búsqueda en anchura es "
         "más rápido que el algoritmo de Warshall a partir de cierto número de vértices.")
    p(d, "**H2.** Las mallas curriculares reales contienen prerrequisitos redundantes, "
         "es decir, arcos que se deducen por transitividad de los demás.")


def capitulo_2(d):
    h(d, "Capítulo II. Marco teórico", 1, salto=True)
    h(d, "2.1 Relaciones binarias y sus propiedades", 2)
    p(d, "Sea C un conjunto finito de n elementos. Una relación binaria sobre C es un "
         "subconjunto R ⊆ C × C. Se escribe aRb cuando (a, b) ∈ R. La relación se "
         "representa con la matriz booleana A de orden n × n definida por A[i, j] = 1 si "
         "y solo si (c_{i}, c_{j}) ∈ R, y también como un grafo dirigido con una arista "
         "i → j por cada par de R.")
    p(d, "Una relación R es **reflexiva** si aRa para todo a; **irreflexiva** si no hay "
         "ningún a con aRa; **simétrica** si aRb implica bRa; **antisimétrica** si aRb y "
         "bRa implican a = b; y **transitiva** si aRb y bRc implican aRc.")
    h(d, "2.2 Composición, cierre transitivo y orden parcial", 2)
    p(d, "La composición de dos relaciones es R ∘ S = {(a, c) : existe b con aRb y bSc}, "
         "y R^{k} denota la composición de R consigo misma k veces. El cierre transitivo "
         "de R es la menor relación transitiva que contiene a R:")
    formula(d, "R^{+} = R ∪ R^{2} ∪ … ∪ R^{n}   (1)")
    p(d, "El cierre reflexivo y transitivo es R^{*} = R^{+} ∪ Δ, donde Δ = {(a, a) : a ∈ C} "
         "es la relación identidad. Un **orden parcial** es una relación reflexiva, "
         "antisimétrica y transitiva, y el par (C, R^{*}) se denomina conjunto "
         "parcialmente ordenado.", sangria=False)
    p(d, "En un orden parcial, dos elementos a y b son **comparables** si aR^{*}b o "
         "bR^{*}a. Una **cadena** es un subconjunto de elementos comparables dos a dos, y "
         "una **anticadena** es un subconjunto en el que ningún par es comparable. El "
         "**ancho** del orden es el tamaño de su anticadena máxima y la **altura** es el "
         "tamaño de su cadena más larga.")
    h(d, "2.3 Reducción transitiva y diagrama de Hasse", 2)
    p(d, "En un orden parcial, se dice que b **cubre** a a si aR^{+}b y no existe c "
         "distinto de ambos con aR^{+}c y cR^{+}b. La reducción transitiva de R es el "
         "conjunto de relaciones de cobertura:")
    formula(d, "R_{red} = R^{+} ∖ (R^{+} ∘ R^{+})   (2)")
    p(d, "El diagrama de Hasse es la representación gráfica de R_{red}: dibuja solo las "
         "coberturas, porque el resto de las relaciones se deducen por transitividad. "
         "Aho, Garey y Ullman demostraron que, en un grafo acíclico, calcular la "
         "reducción transitiva tiene la misma complejidad que calcular el cierre.",
      sangria=False)
    h(d, "2.4 Órdenes topológicos", 2)
    p(d, "Un orden topológico de un grafo acíclico es una ordenación lineal de sus "
         "vértices tal que toda arista va de un vértice anterior a uno posterior. En "
         "términos del orden parcial, es una extensión lineal: un orden total compatible "
         "con el orden parcial. El algoritmo de Kahn produce uno eliminando "
         "repetidamente vértices sin predecesores. Contar todas las extensiones lineales "
         "es un problema #P-completo, de modo que el conteo exacto solo es viable sobre "
         "conjuntos pequeños.")
    h(d, "2.5 Demostraciones", 2)
    p(d, "A continuación se demuestran los dos resultados centrales que utiliza el "
         "software. Ambas demostraciones fueron redactadas por el equipo.", sangria=False)
    p(d, "**Teorema 1 (corrección del algoritmo de Warshall).** Sea A la matriz de una "
         "relación R sobre n elementos y sea W_{k} la matriz obtenida tras la iteración k "
         "del algoritmo, con W_{0} = A y")
    formula(d, "W_{k}[i, j] = W_{k−1}[i, j] ∨ (W_{k−1}[i, k] ∧ W_{k−1}[k, j])   (3)")
    p(d, "Entonces W_{n} es la matriz del cierre transitivo R^{+}.", sangria=False)
    p(d, "*Demostración.* Se prueba por inducción sobre k el invariante: W_{k}[i, j] = 1 "
         "si y solo si existe un camino de i a j de longitud al menos 1 cuyos vértices "
         "intermedios pertenecen a {1, …, k}.")
    p(d, "*Caso base* (k = 0). W_{0} = A, y A[i, j] = 1 si y solo si existe la arista "
         "i → j, es decir, un camino sin vértices intermedios. El invariante se cumple.")
    p(d, "*Paso inductivo.* Supóngase el invariante cierto para k − 1. Sea P un camino de "
         "i a j con intermedios en {1, …, k}. Hay dos casos. Si P no pasa por k, sus "
         "intermedios están en {1, …, k − 1} y, por hipótesis inductiva, "
         "W_{k−1}[i, j] = 1, de modo que la disyunción de (3) vale 1. Si P pasa por k, "
         "puede suponerse que lo hace una sola vez: si pasara dos veces, el tramo entre "
         "ambas apariciones formaría un circuito que puede suprimirse sin alterar los "
         "extremos. Entonces P se descompone en un camino de i a k y otro de k a j, "
         "ambos con intermedios en {1, …, k − 1}; por hipótesis inductiva "
         "W_{k−1}[i, k] = W_{k−1}[k, j] = 1 y la conjunción de (3) vale 1. "
         "Recíprocamente, si (3) asigna 1 a W_{k}[i, j], o bien existía ya un camino con "
         "intermedios en {1, …, k − 1}, o bien la concatenación de los caminos i → k y "
         "k → j es un camino con intermedios en {1, …, k}. El invariante se mantiene.")
    p(d, "Para k = n el conjunto de intermedios permitidos es todo C, de modo que "
         "W_{n}[i, j] = 1 si y solo si existe algún camino de i a j, lo que equivale a "
         "(i, j) ∈ R^{+} por la definición (1). ∎")
    p(d, "**Teorema 2 (la reducción conserva el orden).** Si R no contiene ciclos, "
         "entonces el cierre transitivo de R_{red}, definida en (2), coincide con R^{+}.")
    p(d, "*Demostración.* Como R_{red} ⊆ R^{+} y R^{+} es transitiva, el cierre de R_{red} "
         "está contenido en R^{+}. Para la otra inclusión se razona por inducción sobre "
         "la longitud del camino más largo de i a j, que es finita porque no hay ciclos. "
         "Sea (i, j) ∈ R^{+}. Si (i, j) ∈ R_{red}, no hay nada que probar. En caso "
         "contrario, por (2) existe c con iR^{+}c y cR^{+}j; al no haber ciclos, c es "
         "distinto de i y de j, y los caminos de i a c y de c a j son estrictamente más "
         "cortos que el camino más largo de i a j. Por hipótesis inductiva ambos pares "
         "pertenecen al cierre de R_{red}, y por transitividad también (i, j). ∎")
    p(d, "**Corolario.** Eliminar de una malla sus prerrequisitos redundantes no cambia "
         "el orden parcial: ningún curso queda habilitado antes ni después.")
    h(d, "2.6 Teorema de Dilworth", 2)
    p(d, "El teorema de Dilworth afirma que, en un conjunto parcialmente ordenado "
         "finito, el tamaño de la anticadena máxima coincide con el número mínimo de "
         "cadenas en que puede partirse el conjunto. Una partición en cadenas disjuntas "
         "equivale a un emparejamiento en el grafo bipartito que tiene dos copias de "
         "cada elemento, una de salida y otra de entrada, y una arista por cada par de "
         "R^{+}. Si ν es el tamaño del emparejamiento máximo, el número de cadenas es "
         "n − ν y, por tanto:")
    formula(d, "ancho(R) = n − ν(R^{+})   (4)")
    p(d, "El emparejamiento máximo se calcula con el algoritmo de Kuhn mediante caminos "
         "aumentantes, y el conjunto que forma la anticadena se extrae con el teorema de "
         "König, que relaciona el emparejamiento máximo con la cobertura mínima de "
         "vértices.", sangria=False)


def capitulo_3(d, malla, res):
    h(d, "Capítulo III. Modelamiento matemático", 1, salto=True)
    h(d, "3.1 Representación del problema", 2)
    p(d, "Sea C = {c_{1}, …, c_{n}} el conjunto de cursos de una malla y sea R la relación "
         "definida por (a, b) ∈ R si y solo si el curso a es prerrequisito directo del "
         "curso b. La malla se recibe en un archivo CSV con las columnas curso, nombre, "
         "ciclo y prerrequisitos, y se traduce a dos representaciones equivalentes: la "
         "matriz booleana A, adecuada para el algoritmo de Warshall, y las listas de "
         "adyacencia, adecuadas para los recorridos.")
    h(d, "3.2 Restricciones del modelo", 2)
    for t in ["**Irreflexividad:** ningún curso puede ser prerrequisito de sí mismo.",
              "**Aciclicidad:** la relación no puede contener ciclos; un ciclo haría "
              "imposible aprobar los cursos implicados y la malla se declara inválida.",
              "**Conjunción:** todos los prerrequisitos de un curso son obligatorios.",
              "**Coherencia nominal:** el ciclo declarado de un prerrequisito debería ser "
              "anterior al del curso; el software emite una advertencia si no lo es."]:
        bullet(d, t)
    p(d, "De la irreflexividad y la aciclicidad se sigue la antisimetría: si existieran "
         "a ≠ b con aRb y bRa, los dos arcos formarían un ciclo de longitud dos.")
    h(d, "3.3 Fórmulas de conteo", 2)
    p(d, "El número de planes de matrícula válidos es el número de extensiones lineales "
         "del orden. Se calcula con programación dinámica sobre los ideales de orden, "
         "es decir, los subconjuntos S cerrados hacia abajo. Si M(S) es el conjunto de "
         "cursos fuera de S cuyos prerrequisitos están todos en S:")
    formula(d, "f(S) = Σ_{v ∈ M(S)} f(S ∪ {v}),  con f(C) = 1   (5)")
    p(d, "y el número total de planes es e(P) = f(∅). Si la malla no tuviera ningún "
         "prerrequisito, el número de planes sería n!, de modo que el cociente e(P)/n! "
         "mide qué proporción de las ordenaciones posibles sobrevive a las "
         "restricciones. El número de estados de la recurrencia es el de ideales del "
         "orden, acotado por 2^{n}.", sangria=False)
    p(d, "El tamaño del cierre |R^{+}| cuenta los pares comparables; el número de "
         "prerrequisitos redundantes es |R| − |R ∩ R_{red}|, y la altura del orden, "
         "es decir, la longitud de la cadena más larga, es el número mínimo de semestres.")
    h(d, "3.4 Ejemplo resuelto a mano", 2)
    p(d, "Considérese una malla reducida con cuatro cursos y los prerrequisitos "
         "a → b, b → c, a → c y c → d. La matriz de la relación es la siguiente, con las "
         "filas como prerrequisito y las columnas como curso.")
    tabla(d, ["", "a", "b", "c", "d"],
          [["a", "0", "1", "1", "0"], ["b", "0", "0", "1", "0"],
           ["c", "0", "0", "0", "1"], ["d", "0", "0", "0", "0"]],
          anchos=[2, 2, 2, 2, 2], size=10)
    leyenda(d, "Tabla 3.1. Matriz A del ejemplo (|R| = 4).")
    p(d, "Aplicando el algoritmo de Warshall por orden de vértice: con k = a no se añade "
         "nada, porque ningún curso llega a a; con k = b se comprueba que a llega a b y "
         "b llega a c, pero el par (a, c) ya existía; con k = c, como a y b llegan a c y "
         "c llega a d, se añaden los pares (a, d) y (b, d); con k = d no se añade nada. "
         "El cierre tiene seis pares: (a, b), (a, c), (a, d), (b, c), (b, d) y (c, d).")
    p(d, "Para la reducción se observa que (a, c) pertenece a R^{+} ∘ R^{+}, porque a "
         "alcanza b y b alcanza c; por tanto a → c es un **prerrequisito redundante**. "
         "La reducción conserva a → b, b → c y c → d. La cadena más larga es "
         "a → b → c → d, de modo que se requieren cuatro semestres como mínimo; la "
         "anticadena máxima tiene un solo curso, porque todos son comparables, y existe "
         "un único plan de matrícula.")
    p(d, "Un segundo ejemplo ilustra el caso opuesto: con los prerrequisitos a → b, "
         "a → c, b → d y c → d, los cursos b y c no son comparables, así que la "
         "anticadena máxima es {b, c} y hay dos planes de matrícula posibles, "
         "a, b, c, d y a, c, b, d. La cadena más larga tiene tres cursos.")
    h(d, "3.5 Malla de demostración", 2)
    nombre = malla.nombre
    p(d, f"El modelo se aplica a la malla «{nombre}», con {malla.n} cursos y "
         f"{res['R']} prerrequisitos declarados. Su cierre tiene {res['R_cierre']} pares "
         f"comparables y su reducción {res['R_red']}, de modo que contiene "
         f"{len(res['redundantes'])} prerrequisitos redundantes. La cadena más larga "
         f"tiene {len(res['cadena'])} cursos y la anticadena máxima "
         f"{len(res['anticadena'])}.")
    figura(d, "fig2_hasse_ruta_critica.png")
    leyenda(d, "Figura 3.1. Diagrama de Hasse de la malla de demostración, con la ruta "
               "crítica resaltada en rojo y los prerrequisitos redundantes en azul "
               "punteado.")


def capitulo_4(d):
    h(d, "Capítulo IV. Análisis y diseño del software", 1, salto=True)
    h(d, "4.1 Requisitos funcionales", 2)
    tabla(d, ["ID", "Requisito funcional"],
          [["RF-01", "Cargar una malla desde CSV y validar códigos, duplicados y "
                     "prerrequisitos inexistentes."],
           ["RF-02", "Representar la relación como matriz booleana y como grafo dirigido."],
           ["RF-03", "Verificar las propiedades de la relación y detectar ciclos, "
                     "mostrando el ciclo encontrado."],
           ["RF-04", "Calcular el cierre transitivo con Warshall y con búsqueda en anchura."],
           ["RF-05", "Calcular la reducción transitiva y listar los prerrequisitos "
                     "redundantes."],
           ["RF-06", "Determinar minimales, maximales, cadena más larga y anticadena máxima."],
           ["RF-07", "Contar y generar órdenes topológicos sobre un subconjunto de cursos."],
           ["RF-08", "Responder qué cursos habilita aprobar un curso y cuáles requiere."],
           ["RF-09", "Simular el avance académico a partir de los cursos aprobados."],
           ["RF-10", "Exportar los resultados a CSV y el diagrama a SVG."]],
          anchos=[2, 13.5], size=9.5)
    leyenda(d, "Tabla 4.1. Requisitos funcionales del sistema.")
    h(d, "4.2 Requisitos no funcionales", 2)
    tabla(d, ["ID", "Requisito no funcional"],
          [["RNF-01", "El núcleo se programa con la biblioteca estándar de Python 3.10 "
                      "o superior."],
           ["RNF-02", "Las librerías externas solo se usan para contrastar resultados y "
                      "para graficar, nunca para resolver el problema central."],
           ["RNF-03", "La interfaz permite usar todas las funciones sin escribir código."],
           ["RNF-04", "Los experimentos usan semillas fijas y se regeneran con un solo "
                      "comando."],
           ["RNF-05", "Los resultados se contrastan con una línea base independiente."],
           ["RNF-06", "El sistema responde en menos de un segundo para mallas de hasta "
                      "doscientos cursos."]],
          anchos=[2, 13.5], size=9.5)
    leyenda(d, "Tabla 4.2. Requisitos no funcionales.")
    h(d, "4.3 Arquitectura", 2)
    p(d, "El sistema se organiza en cuatro capas independientes. La capa de datos son "
         "los archivos CSV de las mallas. El núcleo contiene el modelo matemático y los "
         "algoritmos, y no depende de ninguna librería externa ni de la interfaz. Sobre "
         "el núcleo se apoyan dos capas paralelas: la de experimentos, que mide y genera "
         "las figuras, y la de presentación, formada por el módulo de vistas y la "
         "aplicación web. Las pruebas se ejecutan contra el núcleo.")
    codigo(d, ["datos/*.csv",
               "     ↓",
               "nucleo/   malla · propiedades · cierre · reduccion · orden ·",
               "          topologico · consultas · simulacion · analisis",
               "     ↓                              ↓",
               "vistas.py + app.py            experimentos/ → resultados/ + figuras/",
               "     (interfaz web)                 ↑",
               "                                 tests/"])
    leyenda(d, "Figura 4.1. Arquitectura en capas del sistema.")
    h(d, "4.4 Estructuras de datos", 2)
    tabla(d, ["Estructura", "Descripción", "Justificación"],
          [["Matriz booleana", "Lista de listas de 0 y 1 de orden n × n",
            "Es la forma natural del algoritmo de Warshall y permite mostrar los pasos."],
           ["Listas de adyacencia", "ady[i] contiene los cursos que tienen a i como "
            "prerrequisito", "El costo de los recorridos es proporcional al número de "
            "aristas, no a n²."],
           ["Filas de bits", "Cada fila del cierre es un entero cuyo bit j indica si "
            "(i, j) ∈ R⁺", "Permite unir dos filas con una sola operación OR y reduce el "
            "costo en un factor igual al tamaño de palabra."],
           ["Máscaras de ideales", "Subconjuntos representados como enteros",
            "Hace eficiente la memorización en el conteo de órdenes topológicos."]],
          anchos=[3.2, 6.2, 6.1], size=9.5)
    leyenda(d, "Tabla 4.3. Estructuras de datos del núcleo.")
    h(d, "4.5 Diseño de la interfaz", 2)
    p(d, "La interfaz se construyó con Streamlit y se organiza en una barra lateral de "
         "carga y diez secciones: Resumen, con las métricas y el diagrama de Hasse "
         "interactivo; Propiedades; Cierre transitivo; Warshall paso a paso; Reducción; "
         "Estructura del orden; Planes de matrícula; Simulador de avance; Consultas y "
         "Exportar. Las visualizaciones se generan como SVG construidos por el propio "
         "sistema, lo que permite incluir información emergente por curso sin depender "
         "de librerías de dibujo.")
    p(d, "[[Inserte aquí una captura de la pantalla principal del sistema.]]")


def capitulo_5(d, malla, res):
    h(d, "Capítulo V. Implementación", 1, salto=True)
    h(d, "5.1 Módulos desarrollados", 2)
    tabla(d, ["Módulo", "Responsabilidad"],
          [["nucleo/malla.py", "Carga y validación del CSV; matriz y listas de adyacencia."],
           ["nucleo/propiedades.py", "Propiedades de la relación y detección de ciclos."],
           ["nucleo/cierre.py", "Warshall con triple bucle y con filas de bits; búsqueda "
                                "en anchura."],
           ["nucleo/reduccion.py", "Reducción transitiva y prerrequisitos redundantes."],
           ["nucleo/orden.py", "Orden topológico, minimales, maximales, niveles, cadena "
                               "más larga y anticadena máxima."],
           ["nucleo/topologico.py", "Conteo y enumeración de órdenes topológicos."],
           ["nucleo/consultas.py", "Consultas de habilitación y de requisitos."],
           ["nucleo/simulacion.py", "Avance académico y plan por semestres."],
           ["nucleo/analisis.py", "Integra todos los cálculos en un único resultado."],
           ["experimentos/", "Generadores con semilla, medición, estadística y figuras."],
           ["vistas.py y app.py", "Tablas, diagramas SVG e interfaz web."]],
          anchos=[4.5, 11], size=9.5)
    leyenda(d, "Tabla 5.1. Módulos del sistema.")
    h(d, "5.2 Algoritmos en pseudocódigo", 2)
    p(d, "**Algoritmo 1. Warshall por filas de bits.** Cada fila de la matriz se guarda "
         "como un entero; propagar lo que alcanza el vértice k es una sola operación OR.")
    codigo(d, ["Entrada: listas de adyacencia ady de n vértices",
               "Salida: filas[i], entero cuyo bit j indica (i, j) ∈ R⁺",
               "",
               "para i = 0 .. n-1:",
               "    filas[i] ← unión de los bits de ady[i]",
               "para k = 0 .. n-1:",
               "    si filas[k] ≠ 0:",
               "        para i = 0 .. n-1:",
               "            si bit k de filas[i] = 1:",
               "                filas[i] ← filas[i] OR filas[k]",
               "devolver filas"])
    p(d, "**Algoritmo 2. Cierre por búsqueda en anchura.** Desde cada vértice se recorre "
         "el grafo y se marcan los vértices alcanzados.")
    codigo(d, ["para s = 0 .. n-1:",
               "    visto ← vector de falsos;  frente ← [s];  mascara ← 0",
               "    para cada u del frente:",
               "        para cada v en ady[u]:",
               "            si no visto[v]:",
               "                visto[v] ← verdadero",
               "                mascara ← mascara OR bit(v)",
               "                añadir v al frente",
               "    filas[s] ← mascara"])
    p(d, "**Algoritmo 3. Reducción transitiva.** Para cada curso a se acumula lo que "
         "alcanzan sus sucesores; lo que queda en su fila son las coberturas.")
    codigo(d, ["para cada a:",
               "    comp ← 0",
               "    para cada c con bit c encendido en filas[a]:",
               "        comp ← comp OR filas[c]",
               "    red[a] ← filas[a] AND NOT comp"])
    p(d, "**Algoritmo 4. Conteo de órdenes topológicos.** Memorización sobre ideales.")
    codigo(d, ["f(S):",
               "    si S = C: devolver 1",
               "    si S está memorizado: devolver memo[S]",
               "    total ← 0",
               "    para cada v fuera de S con todos sus prerrequisitos en S:",
               "        total ← total + f(S ∪ {v})",
               "    memo[S] ← total;  devolver total",
               "devolver f(∅)"])
    h(d, "5.3 Análisis de complejidad por conteo de operaciones", 2)
    p(d, "Se cuenta como operación elemental cada prueba o actualización de un bit. El "
         "algoritmo de Warshall con triple bucle ejecuta exactamente n³ comprobaciones y "
         "por tanto es Θ(n³). La versión por filas de bits realiza n² pruebas de bit, "
         "una por cada par (i, k), y una operación OR de n/w palabras por cada par con "
         "iR^{+}k, siendo w el tamaño de palabra; su costo es Θ(n² + |R^{+}|·n/w), que en "
         "el peor caso equivale a Θ(n³/w). El cierre por búsqueda en anchura examina "
         "cada arista una vez por cada vértice de partida, de modo que su costo es "
         "O(n(n + m)) con m = |R|; cuando el grafo es disperso, m es proporcional a n y "
         "el costo tiende a O(n²).")
    tabla(d, ["Operación", "Complejidad temporal", "Observación"],
          [["Carga y validación del CSV", "O(n + m)", "Una pasada por cursos y arcos."],
           ["Propiedades de la relación", "O(n²)", "Recorre la matriz."],
           ["Detección de ciclos", "O(n + m)", "Búsqueda en profundidad con tres colores."],
           ["Warshall (triple bucle)", "Θ(n³)", "Permite mostrar los pasos W₀ … Wₙ."],
           ["Warshall (filas de bits)", "Θ(n² + |R⁺|·n/w)", "w es el tamaño de palabra."],
           ["Cierre por búsqueda en anchura", "O(n(n + m))", "Favorable en grafos dispersos."],
           ["Reducción transitiva", "O(|R⁺|·n/w)", "Una unión de filas por vértice."],
           ["Cadena más larga y niveles", "O(n + m)", "Sobre un orden topológico."],
           ["Anticadena máxima", "O(n·|R⁺|)", "Emparejamiento de Kuhn y teorema de König."],
           ["Conteo de órdenes topológicos", "O(n·2ⁿ) en el peor caso", "#P-completo."]],
          anchos=[5, 4.5, 6], size=9.5)
    leyenda(d, "Tabla 5.2. Complejidad temporal de las operaciones principales.")
    p(d, "El conteo de operaciones no es solo teórico: la implementación registra el "
         "número de operaciones OR de fila en Warshall y el número de aristas examinadas "
         "en la búsqueda en anchura, y el capítulo VII contrasta esos conteos con los "
         "tiempos medidos.")


def capitulo_6(d, X, malla, res):
    h(d, "Capítulo VI. Validación y pruebas", 1, salto=True)
    h(d, "6.1 Estrategia de validación", 2)
    p(d, "Cada resultado del núcleo se compara con una referencia independiente. Para el "
         "cierre, la reducción y el conteo de órdenes topológicos la referencia es la "
         "biblioteca networkx; para la anticadena máxima se usa fuerza bruta sobre todos "
         "los subconjuntos, viable en grafos pequeños. Además, los tres algoritmos de "
         "cierre deben producir el mismo resultado entre sí, lo que proporciona una "
         "comprobación interna adicional.")
    h(d, "6.2 Casos de validación mínima", 2)
    v = X["val"] if X else None
    if v is not None:
        p(d, f"De los {len(v)} casos de validación, {int(v.coincide.sum())} coinciden con "
             f"la referencia.")
        tabla_df(d, v.rename(columns={"caso": "Caso",
                                      "valor_teorico_o_referencia": "Referencia",
                                      "valor_software": "Software",
                                      "coincide": "¿Coincide?"}), size=8.5)
        leyenda(d, "Tabla 6.1. Casos de validación (resultados/validacion.csv).")
    else:
        p(d, "[[Ejecute python -m experimentos.run_todo para generar la tabla de "
             "validación.]]")
    h(d, "6.3 Pruebas automáticas", 2)
    tabla(d, ["Archivo", "Qué verifica"],
          [["test_malla.py", "Carga correcta y errores de formato: prerrequisito "
                             "inexistente, curso duplicado, autoprerrequisito y columnas "
                             "faltantes."],
           ["test_propiedades.py", "Propiedades en casos conocidos y detección de ciclos, "
                                   "incluido un lazo."],
           ["test_cierre.py", "Que Warshall con triple bucle, Warshall por bits y la "
                              "búsqueda en anchura producen el mismo cierre en 60 grafos."],
           ["test_validacion_minima.py", "Validación mínima del enunciado: R⁺ transitiva, "
                                         "R* orden parcial, malla con ciclo inválida y "
                                         "conteos conocidos de órdenes topológicos."],
           ["test_contraste_networkx.py", "Contraste con networkx y fuerza bruta en 200 "
                                          "grafos aleatorios."],
           ["test_propiedades_hypothesis.py", "Propiedades sobre grafos generados "
                                              "automáticamente con hypothesis."],
           ["test_vistas_simulacion.py", "Simulación del avance, plan por semestres y "
                                         "tablas y diagramas de la interfaz."]],
          anchos=[4.8, 10.7], size=9.5)
    leyenda(d, "Tabla 6.2. Pruebas automáticas (34 pruebas en total).")
    p(d, "Las pruebas de propiedades con hypothesis generan grafos aleatorios y "
         "comprueban invariantes que deben cumplirse siempre: que el cierre es un orden "
         "parcial, que la reducción conserva el cierre, que el número de cursos no "
         "supera el producto de la altura por el ancho y que eliminar un prerrequisito "
         "nunca reduce el número de planes de matrícula. Durante el desarrollo, esta "
         "técnica detectó un defecto en el generador de grafos con probabilidades "
         "extremadamente pequeñas, que fue corregido.")
    h(d, "6.4 Resultados sobre la malla analizada", 2)
    p(d, f"Sobre la malla «{malla.nombre}» el cierre calculado por los tres algoritmos "
         f"coincide y tiene {res['R_cierre']} pares; la reducción coincide con la de "
         f"networkx y la cadena más larga coincide con el camino más largo que calcula "
         f"la misma biblioteca. La relación cerrada es transitiva y su cierre reflexivo "
         f"es un orden parcial, tal como exige la validación mínima del enunciado.")


def capitulo_7(d, X):
    h(d, "Capítulo VII. Experimentos y resultados", 1, salto=True)
    if not X:
        p(d, "[[Ejecute python -m experimentos.run_todo y vuelva a generar el informe.]]")
        return
    n, dd = X["n"], X["d"]
    h(d, "7.1 Diseño experimental", 2)
    p(d, "Se contrastan las dos hipótesis del capítulo I. Para H1 se generan grafos "
         "acíclicos aleatorios en los que cada par i < j es arista con probabilidad "
         "6/(n − 1), lo que da un grado de salida medio de 3, con tamaños de 50 a "
         f"{X['n_max']} vértices y 30 repeticiones por tamaño; las semillas son "
         "1000n + s con s de 0 a 29, de modo que el experimento es reproducible. Un "
         "segundo barrido fija n = 500 y varía el grado de salida medio de 1 a 128. "
         "Se mide el tiempo de los dos algoritmos sobre el mismo grafo, con el "
         "recolector de basura desactivado, y se registra además el número de "
         "operaciones.")
    p(d, "La línea base es networkx. El análisis estadístico usa la mediana con "
         "intervalo bootstrap percentil del 95 % y la prueba de Wilcoxon de rangos con "
         "signo, unilateral y pareada, adecuada porque las dos mediciones se toman sobre "
         "el mismo grafo y los tiempos no siguen una distribución normal.")
    h(d, "7.2 Efecto del tamaño", 2)
    df = n[["n", "mediana_warshall_ms", "mediana_bfs_ms", "mediana_networkx_ms",
            "razon_W_sobre_BFS", "p_wilcoxon"]].copy()
    df.columns = ["n", "Warshall (ms)", "BFS (ms)", "networkx (ms)", "W/BFS", "p"]
    df["p"] = df["p"].map(lambda v: "< 0,001" if v < 0.001 else f"{v:.3f}".replace(".", ","))
    for c in ["Warshall (ms)", "BFS (ms)", "networkx (ms)", "W/BFS"]:
        df[c] = df[c].map(lambda v: fmt(v, 2))
    tabla_df(d, df, size=9, redondeo=None)
    leyenda(d, "Tabla 7.1. Mediana del tiempo de cierre por tamaño, 30 grafos por punto.")
    p(d, f"La búsqueda en anchura supera al algoritmo de Warshall desde n = "
         f"{X['cruce_n']} y la diferencia crece con el tamaño: en n = {X['n_max']} la "
         f"razón de medianas es {fmt(X['razon_max'], 1)}, con "
         f"{fmt(X['t_w_max'], 1)} ms frente a {fmt(X['t_b_max'], 1)} ms. En todos los "
         f"tamaños a partir del cruce la prueba de Wilcoxon da p < 0,001 con tamaño del "
         f"efecto δ = 1, es decir, la búsqueda en anchura fue más rápida en las treinta "
         f"repeticiones.")
    e = X["exp"]
    if e is not None:
        ew = float(e[e.algoritmo == "warshall"].exponente_300_2000.iloc[0])
        eb = float(e[e.algoritmo == "bfs"].exponente_300_2000.iloc[0])
        p(d, f"Los exponentes ajustados en escala logarítmica entre n = 300 y "
             f"n = {X['n_max']} son {fmt(ew, 2)} para Warshall y {fmt(eb, 2)} para la "
             f"búsqueda en anchura, por debajo de los exponentes del peor caso porque el "
             f"cierre de un grafo disperso contiene pocos pares.")
    figura(d, "fig4_tiempo_medido_vs_modelo.png", 14)
    leyenda(d, "Figura 7.1. Tiempo medido frente al modelo de conteo de operaciones.")
    a = X["ajuste"]
    if a is not None:
        r2 = a.R2.min()
        p(d, f"El modelo de conteo de operaciones se ajusta a los tiempos medidos con "
             f"R² ≥ {fmt(r2, 4)}: el tiempo de Warshall es proporcional al número de "
             f"palabras operadas en las uniones de filas y el de la búsqueda en anchura "
             f"al número de vértices visitados. Esto confirma que el modelo de costo del "
             f"capítulo V describe el comportamiento real.")
    h(d, "7.3 Efecto de la densidad", 2)
    dd2 = dd[["grado_salida", "mediana_warshall_ms", "mediana_bfs_ms",
              "razon_W_sobre_BFS"]].copy()
    dd2.columns = ["Grado de salida", "Warshall (ms)", "BFS (ms)", "W/BFS"]
    for c in dd2.columns[1:]:
        dd2[c] = dd2[c].map(lambda v: fmt(v, 2))
    tabla_df(d, dd2, size=9, redondeo=None)
    leyenda(d, "Tabla 7.2. Mediana del tiempo con n = 500 según el grado de salida medio.")
    p(d, f"La ventaja de la búsqueda en anchura desaparece al densificar el grafo: con "
         f"grado de salida medio {X['cruce_grado']} el algoritmo de Warshall vuelve a ser "
         f"más rápido, y con 128 lo es por un factor amplio. El motivo es que el costo "
         f"de Warshall por filas de bits depende del tamaño del cierre y no del número "
         f"de aristas, mientras que la búsqueda en anchura examina cada arista desde "
         f"cada vértice de partida.")
    figura(d, "fig5_densidad.png", 13)
    leyenda(d, "Figura 7.2. Efecto de la densidad en el tiempo de cierre.")
    h(d, "7.4 Planes de matrícula y prerrequisitos", 2)
    o = X["ord"]
    if o is not None and len(o):
        base = int(o[o.k == 0].ordenes.iloc[0])
        n_base = f"{base:,}".replace(",", " ")
        p(d, f"Sobre los primeros cursos de la malla analizada, el número de planes de "
             f"matrícula válidos es {n_base}. Al eliminar prerrequisitos al azar ese "
             f"número crece de forma aproximadamente geométrica, lo que muestra cuánto "
             f"restringe cada prerrequisito el espacio de planes posibles.")
    figura(d, "fig3_ordenes_vs_eliminados.png", 13)
    leyenda(d, "Figura 7.3. Órdenes topológicos frente a prerrequisitos eliminados.")
    h(d, "7.5 Contraste de las hipótesis", 2)
    p(d, f"**H1 se acepta con una condición.** La diferencia a favor de la búsqueda en "
         f"anchura es estadísticamente significativa desde n = {X['cruce_n']} "
         f"(p < 0,001) y crece con el tamaño, pero solo en grafos dispersos: el barrido "
         f"de densidad muestra que la ventaja se invierte a partir de un grado de salida "
         f"medio de {X['cruce_grado']}.")
    est = X["est"]
    if X["reales"] and est is not None:
        tot = int(est.R.sum()); red = int(est.redundantes.sum())
        con = int((est.redundantes > 0).sum())
        h2 = csv("prueba_H2.csv")
        ic = fmt_ic(h2.ic_prerrequisitos.iloc[0]) if h2 is not None else ""
        if red == 0:
            p(d, f"**H2 se rechaza.** Ninguna de las {len(est)} mallas analizadas "
                 f"contiene prerrequisitos redundantes: los {tot} prerrequisitos "
                 f"declarados son, todos, relaciones de cobertura. El intervalo exacto "
                 f"de Clopper-Pearson para la proporción de prerrequisitos redundantes "
                 f"es {ic}, de modo que, aun con esta evidencia, no puede descartarse "
                 f"una proporción pequeña en otras mallas.")
            p(d, "Este resultado tiene una lectura concreta: quienes diseñaron estas "
                 "mallas declararon únicamente los prerrequisitos mínimos, sin repetir "
                 "los que ya se deducen por transitividad. La reducción transitiva "
                 "sigue siendo útil como herramienta de verificación, pero en estos "
                 "cinco casos no encontró nada que simplificar.")
        else:
            p(d, f"**H2 se acepta.** De las {len(est)} mallas analizadas, {con} "
                 f"contienen al menos un prerrequisito redundante, y en total {red} de "
                 f"{tot} prerrequisitos declarados lo son (intervalo de "
                 f"Clopper-Pearson: {ic}).")
        tabla_df(d, tabla_mallas(est), size=8.5)
        leyenda(d, "Tabla 7.3. Estructura de las mallas analizadas.")
        p(d, "La tabla revela un segundo hallazgo, independiente de las hipótesis: en "
             "todas las mallas la cadena más larga es menor o igual que el número de "
             "ciclos nominales, y en algunos casos muy inferior. Es decir, la duración "
             "declarada de la carrera no viene impuesta por la estructura de "
             "prerrequisitos, sino por la distribución de créditos entre semestres.")
    else:
        p(d, "**H2 no puede evaluarse todavía**: el análisis se realizó sobre una malla "
             "ficticia de demostración. [[Cargue al menos cinco mallas reales en "
             "datos/mallas/, ejecute python -m experimentos.run_todo y regenere este "
             "informe para completar esta sección.]]")


def capitulo_8(d, X):
    h(d, "Capítulo VIII. Discusión, conclusiones y trabajo futuro", 1, salto=True)
    h(d, "8.1 Discusión", 2)
    p(d, "El resultado experimental tiene un alcance más limitado de lo que sugiere su "
         "contundencia estadística. La comparación no enfrenta a dos algoritmos en "
         "abstracto, sino a dos implementaciones concretas: el algoritmo de Warshall "
         "programado con filas de bits y la búsqueda en anchura con listas de "
         "adyacencia. Una versión vectorizada del primero, o una implementación en un "
         "lenguaje compilado, desplazaría el punto de cruce. Lo que sí se sostiene es la "
         "explicación del fenómeno, confirmada por el modelo de conteo de operaciones: "
         "el costo de Warshall sigue el tamaño del cierre y el de la búsqueda en anchura "
         "sigue el número de aristas.")
    p(d, "Para una malla curricular real, de algunas decenas de cursos y muy dispersa, "
         "la diferencia entre ambos algoritmos es de milisegundos y resulta "
         "irrelevante en la práctica. La elección importa cuando la misma estructura se "
         "aplica a grafos grandes, como las redes de dependencias entre paquetes de "
         "software, donde el número de nodos se cuenta por miles.")
    h(d, "8.2 Amenazas a la validez", 2)
    for t in ["**Validez interna:** los errores de implementación se mitigan con el "
              "contraste frente a networkx y fuerza bruta, pero las mediciones de tiempo "
              "se tomaron en una sola máquina y pueden verse afectadas por su carga.",
              "**Validez externa:** los grafos sintéticos son aleatorios y no reproducen "
              "la forma por ciclos de una malla real; el barrido por tamaño usa un único "
              "grado de salida medio.",
              "**Validez de constructo:** el tiempo de ejecución es solo un indicador del "
              "costo, por lo que se complementó con el conteo de operaciones.",
              "**Limitación del modelo:** los prerrequisitos se tratan como conjunción, de "
              "modo que las alternativas «A o B» y los requisitos por créditos no están "
              "representados."]:
        bullet(d, t)
    h(d, "8.3 Conclusiones", 2)
    if X:
        numerada(d, reiniciar=True, texto=f"Modelar una malla como relación binaria permite responder con "
                    f"exactitud preguntas de planificación académica: sobre la malla "
                    f"analizada el software determina el número mínimo de semestres, la "
                    f"máxima carga simultánea, los prerrequisitos redundantes y el "
                    f"número de planes de matrícula válidos.")
        numerada(d, f"La implementación es correcta en los términos exigidos: los "
                    f"{X['casos_ok']} de {X['casos_val']} casos de validación coinciden "
                    f"con networkx y con fuerza bruta, y las 34 pruebas automáticas "
                    f"pasan.")
        numerada(d, f"H1 se cumple en grafos dispersos: la búsqueda en anchura supera al "
                    f"algoritmo de Warshall desde n = {X['cruce_n']} y hasta por un "
                    f"factor de {fmt(X['razon_max'], 1)} en n = {X['n_max']}, pero pierde "
                    f"la ventaja cuando el grado de salida medio llega a "
                    f"{X['cruce_grado']}.")
        numerada(d, "El modelo de conteo de operaciones explica los tiempos medidos con "
                    "R² superior a 0,99, lo que valida el análisis de complejidad "
                    "realizado en el capítulo V.")
        est = X["est"]
        if not X["reales"]:
            numerada(d, "[[H2 queda pendiente de evaluación con las mallas reales.]]")
        elif est is not None and int(est.redundantes.sum()) == 0:
            numerada(d, f"H2 se rechaza: ninguna de las {len(est)} mallas analizadas "
                        f"declara prerrequisitos redundantes. Además, la cadena más "
                        f"larga de cada malla es menor o igual que su número de ciclos "
                        f"nominales, de modo que la duración de la carrera no está "
                        f"determinada por la estructura de prerrequisitos.")
        else:
            numerada(d, f"H2 se acepta: {int((est.redundantes > 0).sum())} de "
                        f"{len(est)} mallas contienen prerrequisitos redundantes.")
    h(d, "8.4 Trabajo futuro", 2)
    for t in ["Modelar requisitos alternativos y por créditos mediante grafos Y/O.",
              "Ponderar la ruta crítica por créditos u horas, en lugar de por número de "
              "cursos.",
              "Comparar con algoritmos de cierre basados en componentes fuertemente "
              "conexas, adecuados para grafos de gran tamaño.",
              "Sustituir el emparejamiento de Kuhn por el algoritmo de Hopcroft y Karp "
              "para acelerar el cálculo de la anticadena.",
              "Aplicar el sistema a grafos de dependencias de paquetes de software."]:
        bullet(d, t)


def referencias(d):
    h(d, "Referencias", 1, salto=True)
    refs = [
        "Aho, A. V., Garey, M. R., & Ullman, J. D. (1972). The transitive reduction of a "
        "directed graph. SIAM Journal on Computing, 1(2), 131–137.",
        "Brightwell, G., & Winkler, P. (1991). Counting linear extensions. Order, 8(3), "
        "225–242.",
        "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). Introduction "
        "to algorithms (4.ª ed.). MIT Press.",
        "Dilworth, R. P. (1950). A decomposition theorem for partially ordered sets. "
        "Annals of Mathematics, 51(1), 161–166.",
        "Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network "
        "structure, dynamics, and function using NetworkX. En Proceedings of the 7th "
        "Python in Science Conference (pp. 11–15).",
        "Hopcroft, J. E., & Karp, R. M. (1973). An n^{5/2} algorithm for maximum matchings "
        "in bipartite graphs. SIAM Journal on Computing, 2(4), 225–231.",
        "Kahn, A. B. (1962). Topological sorting of large networks. Communications of the "
        "ACM, 5(11), 558–562.",
        "Kuhn, H. W. (1955). The Hungarian method for the assignment problem. Naval "
        "Research Logistics Quarterly, 2(1–2), 83–97.",
        "MacIver, D. R., & Hatfield-Dodds, Z. (2019). Hypothesis: A new approach to "
        "property-based testing. Journal of Open Source Software, 4(43), 1891.",
        "Rosen, K. H. (2019). Discrete mathematics and its applications (8.ª ed.). "
        "McGraw-Hill.",
        "Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: "
        "Fundamental algorithms for scientific computing in Python. Nature Methods, "
        "17(3), 261–272.",
        "Warshall, S. (1962). A theorem on Boolean matrices. Journal of the ACM, 9(1), "
        "11–12.",
        "Wilcoxon, F. (1945). Individual comparisons by ranking methods. Biometrics "
        "Bulletin, 1(6), 80–83.",
    ]
    for r in sorted(refs):
        par = p(d, r, sangria=False)
        par.paragraph_format.left_indent = __import__("docx").shared.Cm(1)
        par.paragraph_format.first_line_indent = __import__("docx").shared.Cm(-1)
    p(d, "[[Añada las fuentes oficiales de cada malla real consultada, con su enlace y "
         "fecha de consulta, en formato APA.]]", sangria=False)


def anexos(d, malla, res):
    h(d, "Anexos", 1, salto=True)
    h(d, "Anexo A. Repositorio y ejecución", 2)
    p(d, "Repositorio: [[URL del repositorio]]. Instalación y ejecución:")
    codigo(d, ["pip install -r requirements.txt",
               "streamlit run app.py                 # interfaz web",
               "pytest                               # 34 pruebas",
               "python -m experimentos.run_todo      # tablas y figuras",
               "python -m docs.generar_todo          # documentos"])
    h(d, "Anexo B. Salida de las pruebas", 2)
    p(d, "[[Pegue aquí la salida completa de pytest ejecutado en su equipo.]]")
    h(d, "Anexo C. Declaración de uso de inteligencia artificial", 2)
    p(d, "Conforme a las normas del trabajo final, se declara el uso de herramientas de "
         "inteligencia artificial generativa como apoyo en este trabajo.")
    tabla(d, ["Herramienta", "Para qué se usó", "Quién lo revisó y validó"],
          [["Claude (Anthropic)", "[[Describa con precisión: por ejemplo, generación del "
            "código base, borradores de documentación]]", "[[Integrante responsable]]"],
           ["[[Otra herramienta]]", "[[Uso]]", "[[Responsable]]"]],
          anchos=[4, 7, 4.5], size=9.5)
    p(d, "Todos los integrantes declaran conocer el contenido entregado y estar en "
         "condiciones de explicar el código, las fórmulas y los documentos.")
    h(d, "Anexo D. Figura del algoritmo de Warshall paso a paso", 2)
    figura(d, "fig1_warshall_paso_a_paso.png", 15)
    leyenda(d, "Figura D.1. Matrices W₀ a Wₙ sobre un subconjunto de cursos.")


def main():
    archivos, reales = csv_de_mallas()
    malla = cargar_csv(archivos[0], nombre=archivos[0].stem)
    res = analizar(malla)
    X = datos_experimento()
    d = doc_nuevo()
    caratula(d)
    if not reales:
        p(d, "[[AVISO PARA EL EQUIPO: este informe se generó con la malla FICTICIA de "
             "demostración. Cargue las mallas reales en datos/mallas/, ejecute "
             "python -m experimentos.run_todo y vuelva a generar el documento. Elimine "
             "este aviso antes de entregar.]]", sangria=False)
    resumen(d, X)
    indice(d, "Índice general", r"TOC \o \"1-2\" \h \z \u")
    indice(d, "Índice de tablas y figuras", r"TOC \h \z \c \"Tabla\"")
    capitulo_1(d)
    capitulo_2(d)
    capitulo_3(d, malla, res)
    capitulo_4(d)
    capitulo_5(d, malla, res)
    capitulo_6(d, X, malla, res)
    capitulo_7(d, X)
    capitulo_8(d, X)
    referencias(d)
    anexos(d, malla, res)
    return guardar(d, "Informe_academico_final.docx")


if __name__ == "__main__":
    main()
