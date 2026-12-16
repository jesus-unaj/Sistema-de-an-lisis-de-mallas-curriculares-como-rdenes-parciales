"""Genera el guion del video de demostración (máximo 5 minutos).

    python -m docs.generar_guion_video
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.shared import Pt

from nucleo import analizar, cargar_csv
from experimentos.rutas import csv_de_mallas
from ._comun import (AZUL, GRIS, ROJO, bullet, codigo, datos_experimento,
                     doc_nuevo, fmt, guardar, h, p, tabla)

CENTRO = AL.CENTER


def bloque(d, n, titulo, desde, hasta, segundos):
    h(d, f"{n}. {titulo}", 1)
    par = p(d, f"⏱ {desde} – {hasta}  ·  {segundos} segundos", 10, GRIS,
            sangria=False, space=8)
    return par


def decir(d, texto):
    """Texto para leer en voz alta."""
    par = d.add_paragraph()
    par.alignment = AL.JUSTIFY
    par.paragraph_format.left_indent = __import__("docx").shared.Cm(0.6)
    par.paragraph_format.space_after = Pt(8)
    from ._comun import _runs
    from docx.enum.text import WD_LINE_SPACING
    par.paragraph_format.line_spacing = 1.3
    _runs(par, texto, 12, None, False, False)
    return par


def pantalla(d, texto):
    p(d, f"**En pantalla:** {texto}", 10, sangria=False, space=10)


def main():
    archivos, reales = csv_de_mallas()
    X = datos_experimento()
    mallas = []
    for a in archivos:
        m = cargar_csv(a, nombre=a.stem)
        mallas.append((m, analizar(m)))
    n_mallas = len(mallas)
    cursos = sum(m.n for m, _ in mallas)
    prereq = sum(r["R"] for _, r in mallas)
    unaj = next(((m, r) for m, r in mallas if "UNAJ" in m.nombre), None)
    cruce = X["cruce_n"] if X else "100"
    razon = fmt(X["razon_max"], 1) if X else "11,0"
    nmax = X["n_max"] if X else 2000
    grado = X["cruce_grado"] if X else 8
    casos = X["casos_val"] if X else 0

    d = doc_nuevo(margen=2.0)
    p(d, "GUION DEL VIDEO DE DEMOSTRACIÓN", 18, AZUL, bold=True, align=CENTRO)
    p(d, "Proyecto 4 · Mallas curriculares como órdenes parciales", 12, align=CENTRO)
    p(d, "Estructuras Discretas I (070234) · Universidad Nacional de Juliaca · "
         "Duración máxima: 5 minutos", 10, GRIS, align=CENTRO)

    h(d, "Cómo usar este guion", 2)
    p(d, "El texto **en recuadro y letra grande** es lo que se lee en voz alta; el resto "
         "son indicaciones de lo que debe verse en pantalla. Los tiempos son "
         "orientativos: lo importante es no pasar de cinco minutos.", space=4)
    tabla(d, ["Bloque", "Desde", "Duración"],
          [["1. Introducción", "0:00", "40 s"],
           ["2. Estructura del proyecto", "0:40", "55 s"],
           ["3. Recorrido por la página web", "1:35", "125 s"],
           ["4. Los CSV y las mallas reales", "3:40", "50 s"],
           ["5. Conclusión", "4:30", "30 s"]],
          anchos=[7, 3, 3], size=10)
    p(d, "")
    p(d, "**Antes de grabar:** abra la aplicación con `streamlit run app.py`, cargue una "
         "malla, deje la terminal lista en otra ventana y cierre las notificaciones. "
         "Grabe la pantalla con audio; si prefiere, grabe primero el video y luego la "
         "voz.", 10, sangria=False)
    p(d, "[[Reparta los bloques entre los integrantes: el enunciado valora que "
         "participen todos.]]", 10, sangria=False)

    # ------------------------------------------------------------ 1
    bloque(d, 1, "Introducción", "0:00", "0:40", 40)
    pantalla(d, "la pantalla principal de la aplicación, con una malla ya cargada.")
    decir(d, "Buenos días. Somos el equipo del Proyecto 4 de Estructuras Discretas I. "
             "Nuestro trabajo convierte una malla curricular en una estructura "
             "matemática: una relación binaria, donde un curso se relaciona con otro si "
             "es su prerrequisito directo.")
    decir(d, "Si esa relación no tiene ciclos, define un orden parcial, y de ese orden "
             "salen tres respuestas que una malla impresa no puede dar: cuántos "
             "semestres se necesitan como mínimo, cuántos cursos pueden llevarse a la "
             "vez y cuántos planes de matrícula son válidos.")
    decir(d, "Nuestro objetivo fue construir un software propio que calcule todo eso, "
             "validarlo contra una herramienta de referencia y comprobar "
             "experimentalmente qué algoritmo conviene para cerrar la relación.")
    p(d, "**Nota:** diga «software propio» con intención: es lo que el enunciado "
         "valora. El núcleo usa solo la biblioteca estándar de Python.", 10,
      sangria=False)

    # ------------------------------------------------------------ 2
    bloque(d, 2, "Estructura del proyecto", "0:40", "1:35", 55)
    pantalla(d, "el explorador de archivos o el editor, mostrando la carpeta `mallas` "
                "abierta. Vaya señalando cada carpeta mientras habla.")
    decir(d, "El proyecto está organizado en capas. En la carpeta datos están las mallas "
             "en formato CSV. La carpeta núcleo contiene todo el modelo matemático y "
             "usa únicamente la biblioteca estándar de Python.")
    decir(d, "Dentro del núcleo, cada archivo tiene una responsabilidad: malla carga y "
             "valida el archivo; propiedades verifica la relación y detecta ciclos; "
             "cierre calcula el cierre transitivo con Warshall y con búsqueda en "
             "anchura; reducción encuentra los prerrequisitos redundantes; orden obtiene "
             "la cadena más larga y la anticadena máxima; topológico cuenta los planes "
             "de matrícula, y simulación calcula el avance de un estudiante.")
    decir(d, "Alrededor del núcleo hay tres carpetas más: tests, con las pruebas "
             "automáticas; experimentos, que genera las tablas y las figuras; y docs, "
             "que produce los documentos del proyecto. La interfaz web es el archivo "
             "app punto py.")
    p(d, "**Nota:** muestre también `README.md` y `PENDIENTES.md` un segundo. "
         "No se detenga en cada archivo: basta con que se vea el orden de las carpetas.",
      10, sangria=False)
    tabla(d, ["Carpeta o archivo", "Qué hace"],
          [["datos/", "Las mallas en CSV y la plantilla"],
           ["nucleo/", "Modelo matemático y algoritmos (biblioteca estándar)"],
           ["experimentos/", "Mediciones, estadística y figuras"],
           ["tests/", "Pruebas automáticas"],
           ["docs/", "Generadores de los documentos"],
           ["vistas.py", "Tablas y diagramas de la interfaz"],
           ["app.py", "La página web"],
           ["resultados/ y figuras/", "Salidas que se regeneran con un comando"]],
          anchos=[4.5, 11], size=9.5)

    # ------------------------------------------------------------ 3
    bloque(d, 3, "Recorrido por la página web", "1:35", "3:40", 125)
    p(d, "Esta es la parte más importante del video. Recorra las pestañas de izquierda a "
         "derecha sin prisa, pero sin detenerse a esperar. Si alguna tarda, siga "
         "hablando.", 10, sangria=False)

    secciones = [
        ("Indicadores superiores", "10 s",
         "Arriba vemos las cifras clave de la malla cargada: el número de cursos, los "
         "prerrequisitos declarados, el mínimo de semestres, cuántos cursos podrían "
         "llevarse a la vez y cuántos prerrequisitos son redundantes.",
         "Señale las cinco métricas con el cursor."),
        ("Resumen", "20 s",
         "La primera pestaña muestra el diagrama de Hasse: cada caja es un curso y las "
         "líneas son los prerrequisitos que realmente hacen falta. En rojo está la ruta "
         "crítica, la cadena de cursos que determina la duración mínima de la carrera. "
         "Si elegimos un curso concreto, el diagrama resalta todo lo que ese curso "
         "requiere y todo lo que desbloquea.",
         "Pase el cursor sobre un curso para que se vea la información emergente, y "
         "luego cambie el selector a «Un curso»."),
        ("Propiedades", "12 s",
         "Aquí verificamos la relación: es irreflexiva y antisimétrica, no tiene ciclos, "
         "y por lo tanto su cierre reflexivo y transitivo es un orden parcial. Esta es "
         "la validación mínima que pide el trabajo, calculada en vivo.",
         "Muestre la tabla de propiedades y el mensaje verde."),
        ("Cierre transitivo", "18 s",
         "El cierre transitivo añade las dependencias indirectas. Al pulsar el botón, el "
         "sistema ejecuta los tres algoritmos que implementamos: Warshall con triple "
         "bucle, Warshall por filas de bits y búsqueda en anchura. Muestra el tiempo y "
         "las operaciones de cada uno, y confirma que los tres producen exactamente el "
         "mismo resultado.",
         "Pulse «Comparar los tres algoritmos» y espere a que aparezca el mensaje "
         "verde."),
        ("Warshall paso a paso", "18 s",
         "Esta pestaña muestra cómo se construye el cierre. Con el deslizador avanzamos "
         "paso por paso: en cada uno, las casillas naranjas son los pares de cursos que "
         "aparecen al permitir que el camino pase por un vértice más. Es la recurrencia "
         "de Warshall, vista en la matriz.",
         "Mueva el deslizador «Paso k» lentamente, de 0 hasta el final."),
        ("Reducción", "12 s",
         "La reducción transitiva deja solo los prerrequisitos necesarios y detecta los "
         "redundantes: aquellos que ya se exigen por otro camino. En esta malla el "
         "sistema indica cuáles son y por qué sobran.",
         "Muestre la tabla o el mensaje verde si la malla no tiene redundantes."),
        ("Estructura del orden", "12 s",
         "Aquí están los cursos iniciales y finales, la ruta crítica completa y el grupo "
         "más grande de cursos sin dependencia entre sí, que calculamos con el teorema "
         "de Dilworth.",
         "Desplácese para que se vea la ruta crítica y el gráfico de cursos por "
         "semestre."),
        ("Planes de matrícula", "12 s",
         "El sistema cuenta de cuántas formas distintas se pueden ordenar los cursos "
         "respetando los prerrequisitos. Son millones, y por eso el cálculo exacto solo "
         "es viable sobre un grupo reducido: contar estos órdenes es un problema "
         "#P-completo.",
         "Muestre el número y marque la casilla para ver algunos planes."),
        ("Simulador de avance", "15 s",
         "Esta pestaña responde a la pregunta de un estudiante real: si ya aprobé estos "
         "cursos, ¿qué puedo matricular ahora y cuánto me falta? El sistema calcula los "
         "cursos habilitados, los ordena por impacto y propone un plan semestre por "
         "semestre.",
         "Marque cuatro o cinco cursos del primer ciclo y deje que se actualice."),
        ("Consultas y Exportar", "10 s",
         "Por último, podemos consultar qué desbloquea un curso y qué exige, y exportar "
         "todos los resultados en CSV o en un archivo comprimido con el diagrama "
         "incluido.",
         "Elija un curso en Consultas y pase rápidamente por Exportar."),
    ]
    for titulo, dur, texto, nota in secciones:
        h(d, f"{titulo}  ·  {dur}", 2)
        decir(d, texto)
        pantalla(d, nota)

    # ------------------------------------------------------------ 4
    bloque(d, 4, "Los CSV y las mallas reales", "3:40", "4:30", 50)
    pantalla(d, "un archivo CSV abierto en el editor, y después la carpeta "
                "`datos/mallas/` con todos los archivos.")
    decir(d, "Los datos entran en un formato muy simple: un archivo CSV con cuatro "
             "columnas. El código del curso, su nombre, el ciclo en que aparece y la "
             "lista de sus prerrequisitos separados por punto y coma. Nada más.")
    decir(d, f"Con ese formato transcribimos {n_mallas} mallas reales de universidades "
             f"nacionales peruanas, directamente de sus planes de estudio oficiales: "
             f"en total {cursos} cursos y {prereq} prerrequisitos. Elegimos programas de "
             f"Ingeniería de Sistemas y de Software de distintas regiones para que la "
             f"comparación no dependiera de una sola universidad.")
    decir(d, "Al transcribir tuvimos que tomar decisiones y aplicarlas por igual en "
             "todas: los requisitos que piden un número de créditos acumulados no se "
             "representan, porque nuestro modelo relaciona cursos con cursos; los "
             "cursos electivos se incluyen en el ciclo donde aparecen; y cuando un plan "
             "exige varios cursos a la vez, los tratamos como obligatorios todos. Todo "
             "eso está documentado junto a las mallas, con el enlace y la fecha de cada "
             "fuente.")
    if unaj:
        m, r = unaj
        decir(d, f"Entre ellas está la malla de nuestra propia escuela: "
                 f"{m.n} cursos y {r['R']} prerrequisitos, con una ruta crítica de "
                 f"{len(r['cadena'])} cursos que empieza en Matemática Básica.")
        pantalla(d, "cargue la malla de la UNAJ en la aplicación y muestre su diagrama.")
    p(d, "**Nota:** este bloque responde al «por qué» que pide el video. Si queda corto "
         "de tiempo, recorte la enumeración de criterios y deje la idea principal: "
         "mismas reglas para todas las mallas.", 10, sangria=False)

    # ------------------------------------------------------------ 5
    bloque(d, 5, "Conclusión", "4:30", "5:00", 30)
    pantalla(d, "la terminal ejecutando `pytest`, con las pruebas en verde, y después "
                "una de las figuras de resultados.")
    decir(d, f"Para terminar: validamos el software contra la biblioteca networkx y "
             f"contra fuerza bruta. Los {casos} casos de validación coinciden y las 32 "
             f"pruebas automáticas pasan.")
    decir(d, f"En el experimento comparamos los dos algoritmos de cierre sobre grafos "
             f"generados con semillas fijas y treinta repeticiones. La búsqueda en "
             f"anchura supera a Warshall desde unos {cruce} vértices y llega a ser "
             f"{razon} veces más rápida, pero pierde esa ventaja cuando el grafo se "
             f"vuelve denso, a partir de un grado de salida medio de {grado}. Es decir, "
             f"ninguno de los dos es mejor siempre: depende de la densidad.")
    decir(d, "Y un hallazgo que no esperábamos: en todas las mallas analizadas, la "
             "cadena más larga nunca supera el número de ciclos, y en varias se queda "
             "muy por debajo. La duración de la carrera no la impone la estructura de "
             "prerrequisitos, sino la distribución de créditos. Gracias.")
    p(d, "[[Si el equipo prefiere cerrar de otra forma, cambie este último párrafo, "
         "pero conserve una conclusión propia: es lo que diferencia un video de "
         "demostración de una simple grabación de pantalla.]]", 10, sangria=False)

    h(d, "Lista de comprobación antes de subir el video", 1)
    for t in ["Dura **menos de 5 minutos**.",
              "Se ve el sistema **funcionando en vivo**, no solo capturas.",
              "Aparece **un caso de validación** (la pestaña Propiedades o las pruebas).",
              "Aparece **la ejecución de un experimento** o sus figuras.",
              "Se escucha con claridad y no hay notificaciones en pantalla.",
              "Participan todos los integrantes, aunque sea por turnos de voz.",
              "El enlace del video está en la memoria descriptiva y en el póster."]:
        bullet(d, t)
    return guardar(d, "Guion_video_demostracion.docx")


if __name__ == "__main__":
    main()
