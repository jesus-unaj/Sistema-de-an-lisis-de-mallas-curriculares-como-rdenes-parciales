# Mallas curriculares como relaciones de orden parcial (Proyecto 4)

Estructuras Discretas I (070234) · Proyecto 4 · Semestre 2026-2

Software en Python que modela una malla curricular como una relación binaria R
(«*a* es prerrequisito directo de *b*») y analiza el orden parcial que induce.
El **núcleo es propio** y usa solo la biblioteca estándar; `networkx` interviene
únicamente como línea base en pruebas y experimentos.

## Qué calcula

| Función | Resultado |
|---|---|
| Propiedades de R | reflexiva, irreflexiva, simétrica, antisimétrica, transitiva |
| Detección de ciclos | búsqueda en profundidad de tres colores; devuelve el ciclo |
| Cierre transitivo R⁺ | Warshall (triple bucle y filas de bits) y búsqueda en anchura |
| Reducción transitiva | R_red = R⁺ ∖ (R⁺ ∘ R⁺) y prerrequisitos redundantes |
| Estructura del orden | minimales, maximales, cadena más larga, anticadena máxima (Dilworth) |
| Planes de matrícula | conteo y generación de órdenes topológicos |
| Consultas | qué habilita aprobar un curso y qué requiere |
| Simulación | cursos habilitados y plan por semestres según lo aprobado |

## Instalación y uso

```bash
pip install -r requirements.txt
streamlit run app.py                 # interfaz web
pytest                               # 34 pruebas
python -m experimentos.run_todo      # regenera resultados/ y figuras/
```

En Windows, si `pip` o `streamlit` no se reconocen, usa `python -m pip` y
`python -m streamlit`. Ejecuta siempre los comandos desde esta carpeta.

## Estructura

| Carpeta / archivo | Contenido |
|---|---|
| `nucleo/` | modelo y algoritmos: `malla`, `propiedades`, `cierre`, `reduccion`, `orden`, `topologico`, `consultas`, `simulacion`, `analisis` |
| `experimentos/` | generadores con semilla, medición, estadística, figuras y `run_todo.py` |
| `tests/` | pytest, hypothesis y contraste con networkx y fuerza bruta |
| `vistas.py` | tablas y diagramas SVG de la interfaz (sin dependencias de Streamlit) |
| `app.py` | interfaz web en Streamlit |
| `datos/mallas/` | **mallas reales** (CSV) transcritas por el equipo |
| `datos/ejemplo/` | malla **ficticia** de demostración |
| `resultados/`, `figuras/` | salidas regenerables (CSV y PNG a 300 dpi) |

## Formato de la malla (CSV)

```csv
curso,nombre,ciclo,prerrequisitos
MA101,Matemática Básica,1,
MA102,Cálculo I,2,MA101
ES103,Estructuras Discretas II,3,ES102;MA102
```

Varios prerrequisitos se separan con `;`. La arista *i* → *j* significa «*i* es
prerrequisito de *j*». Plantilla en `datos/PLANTILLA_malla.csv`.
El archivo debe guardarse en UTF-8 y con comas como separador.

El modelo trata los prerrequisitos como **conjunción** (todos obligatorios): no
representa alternativas «A o B», requisitos por créditos ni electivos. La regla
que el equipo aplique para esos casos debe documentarse en el informe.

## Validación

Cada resultado se contrasta con una referencia independiente: `networkx`
(cierre, reducción y conteo de órdenes) y fuerza bruta (anticadena máxima),
sobre 200 grafos aleatorios y sobre las mallas cargadas.

## Pendiente del equipo

1. Transcribir al menos cinco mallas reales a `datos/mallas/*.csv`, citando la
   fuente oficial y la fecha de consulta.
2. Ejecutar `python -m experimentos.run_todo` y usar **esos** números en el
   informe, el artículo y el póster.
3. Completar autores, enlace del repositorio y la declaración de uso de IA.

## Terceros

networkx, NumPy, SciPy, pandas, matplotlib, Streamlit, pytest, hypothesis
(ver `requirements.txt`). Algoritmos de referencia: Warshall (1962),
Kahn (1962), Kuhn (1955), König y Dilworth (1950).
