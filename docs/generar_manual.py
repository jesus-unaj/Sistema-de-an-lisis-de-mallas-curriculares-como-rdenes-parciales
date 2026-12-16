"""Genera el manual de usuario (Word → PDF).

    python -m docs.generar_manual
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL

from ._comun import (AZUL, GRIS, bullet, codigo, doc_nuevo, guardar, h, indice,
                     leyenda, numerada, p, tabla)

CENTRO = AL.CENTER


def captura(d, n, texto):
    p(d, f"[[Figura {n}. Inserte aquí la captura: {texto}]]", sangria=False)


def main():
    d = doc_nuevo()
    for _ in range(5):
        p(d, "", align=CENTRO)
    p(d, "MANUAL DE USUARIO", 20, AZUL, bold=True, align=CENTRO)
    p(d, "Sistema de análisis de mallas curriculares como órdenes parciales",
      13, align=CENTRO)
    p(d, "", align=CENTRO)
    p(d, "Estructuras Discretas I (070234) · Proyecto 4 · Semestre 2026-2",
      11, align=CENTRO)
    p(d, "Diciembre de 2026", 11, align=CENTRO)
    indice(d, "Contenido", r"TOC \o \"1-2\" \h \z \u")

    h(d, "1. Introducción y propósito", 1, salto=True)
    p(d, "Este sistema analiza una malla curricular entendida como una red de "
         "prerrequisitos. A partir de un archivo con la lista de cursos y sus "
         "requisitos, el programa responde preguntas que de otro modo habría que "
         "resolver a mano:")
    for t in ["¿Es válida la malla o contiene prerrequisitos circulares imposibles de "
              "cumplir?",
              "¿Cuántos semestres se necesitan como mínimo para terminar la carrera?",
              "¿Cuántos cursos podrían llevarse al mismo tiempo?",
              "¿Hay prerrequisitos que sobran porque ya se exigen por otro camino?",
              "Si apruebo ciertos cursos, ¿qué puedo matricular y cuánto me falta?",
              "¿Qué cursos se desbloquean al aprobar uno determinado?"]:
        bullet(d, t)
    p(d, "El manual está dirigido a cualquier persona que use el sistema, sin "
         "conocimientos de programación. No describe el código, que se documenta aparte.")

    h(d, "2. Requisitos e instalación", 1)
    h(d, "2.1 Requisitos", 2)
    for t in ["Una computadora con Windows, macOS o Linux.",
              "Python 3.10 o superior instalado.",
              "Un navegador web (Chrome, Edge o Firefox).",
              "Conexión a internet solo durante la instalación."]:
        bullet(d, t)
    h(d, "2.2 Instalación", 2)
    numerada(d, reiniciar=True, texto="Descomprima la carpeta del sistema en una ubicación de su equipo. "
                "Mantenga una sola copia para evitar conflictos.")
    numerada(d, "Abra una terminal (en Windows, PowerShell) y sitúese en la carpeta que "
                "contiene el archivo app.py:")
    codigo(d, ["cd C:\\ruta\\a\\mallas"])
    numerada(d, "Instale las librerías necesarias:")
    codigo(d, ["pip install -r requirements.txt",
               "",
               "# Si el sistema responde que 'pip' no se reconoce, use:",
               "python -m pip install -r requirements.txt"])
    captura(d, 1, "la terminal mostrando la instalación terminada")
    h(d, "2.3 Comprobación", 2)
    p(d, "Para confirmar que todo quedó bien instalado, ejecute las pruebas "
         "automáticas. Deben pasar las 34 sin errores.")
    codigo(d, ["pytest", "", "# o bien:", "python -m pytest"])
    captura(d, 2, "la terminal con las pruebas en verde")

    h(d, "3. Ejecución del sistema", 1)
    p(d, "Desde la misma carpeta, ejecute:")
    codigo(d, ["streamlit run app.py", "", "# o bien:", "python -m streamlit run app.py"])
    p(d, "El sistema se abre automáticamente en el navegador. Si no se abre, escriba la "
         "dirección que aparece en la terminal, normalmente http://localhost:8501. Para "
         "detener el sistema, vuelva a la terminal y presione Ctrl + C.")
    captura(d, 3, "la pantalla principal recién abierta")

    h(d, "4. Descripción de la pantalla principal", 1)
    p(d, "La pantalla se divide en tres zonas:")
    tabla(d, ["Zona", "Contenido"],
          [["Barra lateral (izquierda)", "Carga de la malla: subir un archivo propio o "
                                         "elegir una de las incluidas."],
           ["Franja de indicadores (arriba)", "Cinco cifras clave: cursos, "
                                              "prerrequisitos, semestres mínimos, cursos "
                                              "simultáneos y prerrequisitos redundantes."],
           ["Pestañas (centro)", "Las diez secciones de análisis, desde Resumen hasta "
                                 "Exportar."]],
          anchos=[5, 10.5], size=10)
    leyenda(d, "Tabla 1. Zonas de la pantalla principal.")
    captura(d, 4, "la pantalla completa con las tres zonas señaladas")

    h(d, "5. Preparar y cargar una malla", 1)
    h(d, "5.1 Formato del archivo", 2)
    p(d, "La malla se guarda en un archivo de texto con extensión .csv y cuatro "
         "columnas separadas por comas:")
    codigo(d, ["curso,nombre,ciclo,prerrequisitos",
               "MA101,Matemática Básica,1,",
               "MA102,Cálculo I,2,MA101",
               "ES103,Estructuras Discretas II,3,ES102;MA102"])
    tabla(d, ["Columna", "Qué contiene", "Ejemplo"],
          [["curso", "Código único de cada curso. Si la universidad no usa códigos, "
                     "invente uno (C01, C02…).", "MA102"],
           ["nombre", "Nombre completo del curso.", "Cálculo I"],
           ["ciclo", "Número del semestre en que aparece en la malla.", "2"],
           ["prerrequisitos", "Códigos de los cursos exigidos, separados por punto y "
                              "coma. Vacío si no tiene.", "ES102;MA102"]],
          anchos=[3, 8.5, 4], size=9.5)
    leyenda(d, "Tabla 2. Columnas del archivo de malla.")
    p(d, "Guarde el archivo con codificación UTF-8 para que las tildes se muestren "
         "correctamente. Si lo edita en Excel, use «Guardar como → CSV UTF-8» y "
         "compruebe que el separador sea la coma. Puede partir de la plantilla incluida "
         "en datos/PLANTILLA_malla.csv.")
    h(d, "5.2 Cargar la malla", 2)
    numerada(d, reiniciar=True, texto="En la barra lateral, use «Subir malla (.csv)» para cargar su archivo, "
                "o elija una de las mallas incluidas en la lista desplegable.")
    numerada(d, "El sistema valida el archivo y muestra las cifras clave en la parte "
                "superior.")
    numerada(d, "Si aparece un aviso, consulte el capítulo 8 de este manual.")
    captura(d, 5, "la barra lateral con una malla cargada")

    h(d, "6. Uso de cada sección", 1)
    secciones = [
        ("6.1 Resumen", "Muestra el diagrama de la malla organizado por semestres. Cada "
         "caja es un curso y cada línea un prerrequisito. En rojo se resalta la ruta "
         "crítica, la cadena de cursos que determina la duración mínima de la carrera; "
         "en azul punteado, los prerrequisitos redundantes. Con el selector de la "
         "derecha puede resaltar un curso concreto para ver qué requiere y qué "
         "desbloquea. Al pasar el cursor sobre un curso aparece su detalle. Debajo hay "
         "una tabla con todos los cursos, que puede ordenar haciendo clic en el "
         "encabezado de cualquier columna.",
         "el diagrama de la malla con la ruta crítica"),
        ("6.2 Propiedades", "Indica si la relación de prerrequisitos cumple cada "
         "propiedad matemática y confirma que define un orden parcial. Incluye la matriz "
         "de la relación, donde una casilla oscura significa que el curso de la fila es "
         "prerrequisito del curso de la columna. El deslizador controla cuántos cursos "
         "se muestran.",
         "la tabla de propiedades y la matriz"),
        ("6.3 Cierre transitivo", "Calcula todos los pares de cursos relacionados de "
         "forma directa o indirecta. El botón «Comparar los tres algoritmos» ejecuta las "
         "tres implementaciones, muestra su tiempo y número de operaciones, y verifica "
         "que producen el mismo resultado.",
         "la comparación de los tres algoritmos"),
        ("6.4 Warshall paso a paso", "Muestra cómo se construye el cierre. Primero se "
         "elige qué cursos entran en el ejemplo: la opción «Ruta crítica» toma la "
         "cadena más larga de la malla, que es donde el algoritmo tiene más que "
         "añadir. El deslizador «Paso k» avanza el algoritmo: las casillas naranjas son "
         "los pares de cursos que aparecen en ese paso, al permitir que los caminos "
         "pasen por un curso más. Si se elige «Primeros cursos por ciclo» y esos cursos "
         "no forman cadenas, el sistema avisa de que no habrá ningún cambio que ver.",
         "la matriz en un paso intermedio, con casillas naranjas"),
        ("6.5 Reducción", "Lista los prerrequisitos que podrían eliminarse sin cambiar "
         "nada, porque ya se exigen por otro camino, e indica cuál es ese camino.",
         "la tabla de prerrequisitos redundantes"),
        ("6.6 Estructura del orden", "Presenta los cursos iniciales y finales, la ruta "
         "crítica completa y el conjunto más grande de cursos que podrían llevarse a la "
         "vez, además de un gráfico con el número de cursos por semestre.",
         "la ruta crítica y la anticadena"),
        ("6.7 Planes de matrícula", "Cuenta de cuántas formas distintas podrían "
         "ordenarse los cursos respetando los prerrequisitos. El deslizador limita el "
         "número de cursos, porque el cálculo exacto solo es posible en grupos "
         "pequeños. La casilla de verificación muestra algunos planes concretos.",
         "el número de planes y algunos ejemplos"),
        ("6.8 Simulador de avance", "Marque los cursos que ya aprobó y el sistema "
         "calcula qué puede matricular ahora, ordenado por impacto, y propone un plan "
         "semestre por semestre según la carga máxima que indique.",
         "el simulador con varios cursos aprobados"),
        ("6.9 Consultas", "Para el curso que elija, muestra todos los cursos que "
         "desbloquea al aprobarlo y todos los que debe aprobar antes.",
         "una consulta sobre un curso"),
        ("6.10 Exportar", "Descarga los resultados en CSV, o todo junto en un archivo "
         "comprimido que incluye el diagrama en formato SVG.",
         "los botones de descarga"),
    ]
    for i, (titulo, texto, cap) in enumerate(secciones, 6):
        h(d, titulo, 2)
        p(d, texto)
        captura(d, i, cap)

    h(d, "7. Carga de datos y exportación de resultados", 1)
    p(d, "Para analizar varias mallas, copie sus archivos .csv dentro de la carpeta "
         "datos/mallas/. Aparecerán en la lista de la barra lateral la próxima vez que "
         "abra el sistema. El nombre del archivo se usa como nombre de la malla.")
    p(d, "Los resultados se exportan desde la pestaña Exportar. Para regenerar las "
         "tablas y figuras de los experimentos, ejecute en la terminal:")
    codigo(d, ["python -m experimentos.run_todo"])
    p(d, "Las tablas quedan en la carpeta resultados/ y las figuras en figuras/.")

    h(d, "8. Mensajes de error frecuentes", 1)
    tabla(d, ["Mensaje", "Causa", "Solución"],
          [["Faltan columnas en el CSV", "El archivo no tiene las cuatro columnas o "
            "usa punto y coma como separador.",
            "Revise la primera línea del archivo. Debe ser exactamente: "
            "curso,nombre,ciclo,prerrequisitos"],
           ["'X' exige 'Y', que no existe en la malla", "Un prerrequisito está mal "
            "escrito o el curso no fue incluido.",
            "Corrija el código o añada el curso que falta."],
           ["Curso duplicado", "Dos filas tienen el mismo código.",
            "Deje una sola fila por curso."],
           ["Se exige a sí mismo", "Un curso aparece entre sus propios prerrequisitos.",
            "Elimine esa referencia."],
           ["Ciclo no numérico", "La columna ciclo contiene texto.",
            "Escriba solo el número del semestre."],
           ["Malla inválida: contiene un ciclo de prerrequisitos", "Los prerrequisitos "
            "forman un círculo; esos cursos no podrían aprobarse nunca.",
            "El sistema muestra el ciclo encontrado. Revise la transcripción de esos "
            "cursos."],
           ["Ciclo nominal inconsistente", "Un prerrequisito está en el mismo semestre "
            "o en uno posterior al curso.", "Es solo una advertencia. Verifique el dato "
            "en la malla oficial."],
           ["Demasiados estados: reduce k", "Se pidió contar planes de matrícula sobre "
            "demasiados cursos.", "Baje el deslizador de la pestaña Planes de matrícula."],
           ["'streamlit' no se reconoce", "El comando no está en el PATH del sistema.",
            "Use python -m streamlit run app.py"]],
          anchos=[4.2, 5.4, 5.9], size=9)
    leyenda(d, "Tabla 3. Mensajes frecuentes y cómo resolverlos.")

    h(d, "9. Preguntas frecuentes", 1)
    faq = [
        ("¿El sistema modifica mi archivo de malla?",
         "No. El archivo solo se lee; los resultados se descargan aparte."),
        ("¿Qué significa «ruta crítica»?",
         "Es la cadena más larga de cursos encadenados por prerrequisitos. Su longitud "
         "es el número mínimo de semestres: ningún plan puede ser más corto."),
        ("¿Qué es un prerrequisito redundante?",
         "Uno que ya se exige por otro camino. Si A es prerrequisito de B y B lo es de "
         "C, exigir además A para C no cambia nada."),
        ("¿Por qué no puedo contar los planes de toda la malla?",
         "Porque el número de planes crece de forma explosiva con el número de cursos. "
         "El cálculo exacto solo es viable sobre grupos pequeños."),
        ("¿Puedo usar mallas de otras carreras?",
         "Sí. El sistema funciona con cualquier conjunto de cursos y prerrequisitos."),
        ("Mi malla tiene requisitos del tipo «A o B». ¿Qué hago?",
         "El sistema trata todos los prerrequisitos como obligatorios. Elija una de las "
         "opciones al transcribir y aplique el mismo criterio en toda la malla."),
        ("Mi malla exige un número de créditos aprobados. ¿Cómo lo represento?",
         "Ese tipo de requisito no se representa. Omítalo y déjelo documentado."),
        ("¿Los resultados dependen de la computadora?",
         "Los resultados matemáticos no. Solo los tiempos de los experimentos varían "
         "según el equipo."),
    ]
    for q, a in faq:
        p(d, f"**{q}**", sangria=False, space=2)
        p(d, a)

    h(d, "10. Soporte", 1)
    p(d, "Ante cualquier duda sobre el uso del sistema, consulte el archivo README.md "
         "incluido con el programa, que describe la instalación y los comandos "
         "disponibles.")
    return guardar(d, "Manual_de_usuario.docx")


if __name__ == "__main__":
    main()
