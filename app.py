"""Interfaz web — Mallas curriculares como relaciones de orden parcial.

Proyecto 4 · Estructuras Discretas I

Ejecutar:  streamlit run app.py
"""
import io
import math
import tempfile
import time
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import vistas as V
from experimentos.rutas import EJEMPLO, MALLAS
from nucleo import (EstadosExcedidos, MallaError, analizar, cargar_csv,
                    cierre_bfs, contar_ordenes, enumerar_ordenes, filas_a_matriz,
                    habilita, habilitados, matriz_a_filas, plan_por_semestres,
                    propiedades, requiere, warshall_bits, warshall_triple)

st.set_page_config(page_title="Mallas como órdenes parciales",
                   page_icon="🎓", layout="wide")

st.markdown("""
<style>
  .block-container {padding-top: 2.2rem; padding-bottom: 3rem;}
  h1, h2, h3 {color: #1E2761;}
  .cab {background: #1E2761; color: #fff; padding: 18px 24px; border-radius: 12px;
        margin-bottom: 18px;}
  .cab h1 {color: #fff; margin: 0; font-size: 1.6rem;}
  .cab p {margin: 4px 0 0; opacity: .85; font-size: .9rem;}
  .ficha {background: #FFF6E6; border-left: 5px solid #E8A33D; padding: 10px 14px;
          border-radius: 6px; font-size: .9rem; margin-bottom: 10px;}
  div[data-testid="stMetricValue"] {color: #1E2761;}
  .stTabs [data-baseweb="tab"] {font-size: .95rem;}
</style>
<div class="cab">
  <h1>Mallas curriculares como relaciones de orden parcial</h1>
  <p>Análisis de prerrequisitos: cierre transitivo, reducción de Hasse y planes
     de matrícula</p>
</div>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------- carga
@st.cache_data(show_spinner=False)
def _cargar(ruta, nombre, firma):
    malla = cargar_csv(ruta, nombre=nombre)
    return malla, analizar(malla)


st.sidebar.header("1 · Malla")
archivos = {f"{p.parent.name}/{p.name}": p
            for carpeta in (MALLAS, EJEMPLO) for p in sorted(carpeta.glob("*.csv"))}
subido = st.sidebar.file_uploader("Subir malla (.csv)", type="csv")
elegido = st.sidebar.selectbox("o elegir una de datos/", list(archivos) or ["(ninguna)"])

ruta = nombre = None
if subido is not None:
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
    tmp.write(subido.getvalue())
    tmp.close()
    ruta, nombre = tmp.name, Path(subido.name).stem
elif archivos:
    ruta, nombre = archivos[elegido], Path(archivos[elegido]).stem

if ruta is None:
    st.info("Sube un CSV con las columnas **curso, nombre, ciclo, prerrequisitos** "
            "o coloca mallas en `datos/mallas/`.")
    st.stop()

try:
    malla, res = _cargar(str(ruta), nombre, (str(ruta), Path(ruta).stat().st_mtime))
except MallaError as e:
    st.error(f"La malla no se pudo cargar: {e}")
    st.stop()

cod = malla.codigos
nom = lambda i: f"{cod[i]} · {malla.nombres[cod[i]]}"

st.sidebar.markdown("---")
st.sidebar.caption(f"**{malla.nombre}** · {malla.n} cursos · {res['R']} prerrequisitos")
if "ejemplo" in str(ruta):
    st.sidebar.warning("Malla **ficticia** de demostración: no corresponde a ninguna "
                       "universidad real.")

if not res["valida"]:
    ciclo = " → ".join(cod[i] for i in res["ciclo"])
    st.error(f"**Malla inválida: contiene un ciclo de prerrequisitos.**\n\n{ciclo}\n\n"
             "Ningún curso del ciclo podría aprobarse nunca, así que la relación no "
             "define un orden parcial y el análisis se detiene aquí.")
    st.stop()

for av in malla.advertencias():
    st.warning(f"Ciclo nominal inconsistente: {av}")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Cursos (n)", malla.n)
c2.metric("Prerrequisitos |R|", res["R"])
c3.metric("Semestres mínimos", len(res["cadena"]),
          help="Longitud de la cadena más larga del orden parcial")
c4.metric("Cursos simultáneos", len(res["anticadena"]),
          help="Tamaño de la anticadena máxima (teorema de Dilworth)")
c5.metric("Redundantes", len(res["redundantes"]),
          help="Prerrequisitos que se deducen por transitividad")

T = st.tabs(["Resumen", "Propiedades", "Cierre transitivo", "Warshall paso a paso",
             "Reducción", "Estructura del orden", "Planes de matrícula",
             "Simulador de avance", "Consultas", "Exportar"])

# ----------------------------------------------------------------- resumen
with T[0]:
    izq, der = st.columns([3, 1])
    with der:
        modo = st.radio("Resaltar", ["Ruta crítica", "Un curso"], key="r_modo")
        foco = None
        if modo == "Un curso":
            foco = st.selectbox("Curso", range(malla.n), format_func=nom, key="r_foco")
        redun = st.checkbox("Mostrar prerrequisitos redundantes", value=True)
        st.caption("Rojo: ruta crítica · Azul punteado: redundante · "
                   "Pasa el cursor sobre un curso para ver su detalle.")
    svg, W, H = V.svg_hasse(malla, res, resaltar=foco, mostrar_redundantes=redun)
    with izq:
        components.html(V.envolver_svg(svg, H), height=min(H + 40, 620), scrolling=True)
    st.markdown("##### Cursos")
    st.dataframe(V.df_cursos(malla, res), hide_index=True)

# ----------------------------------------------------------------- propiedades
with T[1]:
    st.markdown("#### Propiedades de la relación R")
    P = propiedades(malla.matriz())
    a, b = st.columns([1, 2])
    a.table(V.df_propiedades(P))
    with b:
        st.markdown(
            "- **Irreflexiva y antisimétrica**: ningún curso se exige a sí mismo y "
            "dos cursos no pueden exigirse mutuamente.\n"
            "- **No transitiva**: R guarda solo prerrequisitos *directos*; la "
            "transitividad la aporta el cierre R⁺.\n"
            "- Sin ciclos, R\\* = R⁺ ∪ Δ es un **orden parcial**.")
        if res["orden_parcial"]:
            st.success("Verificado: R⁺ es transitiva y R\\* = R⁺ ∪ Δ es un orden parcial.")
        else:
            st.error("R\\* no resultó un orden parcial.")
    st.markdown("##### Matriz de adyacencia A (A[i][j] = 1 si *i* es prerrequisito de *j*)")
    lim = st.slider("Cursos a mostrar", 5, min(malla.n, 40), min(malla.n, 20), key="p_lim")
    components.html(V.svg_matriz(cod, malla.matriz(), maximo=lim), height=lim * 22 + 110)

# ----------------------------------------------------------------- cierre
with T[2]:
    st.markdown("#### Cierre transitivo R⁺")
    st.caption("R⁺ = R ∪ R² ∪ … ∪ Rⁿ: todos los pares (a, b) donde a es prerrequisito "
               "directo o indirecto de b.")
    st.metric("Pares comparables |R⁺|", res["R_cierre"])
    if st.button("Comparar los tres algoritmos", key="c_run"):
        ady = malla.ady()
        t0 = time.perf_counter(); fw, ors = warshall_bits(ady); tw = time.perf_counter() - t0
        t0 = time.perf_counter(); fb, rel = cierre_bfs(ady); tb = time.perf_counter() - t0
        t0 = time.perf_counter(); W3, ops, _ = warshall_triple(malla.matriz())
        tt = time.perf_counter() - t0
        st.table(pd.DataFrame([
            {"Algoritmo": "Warshall (triple bucle)", "Operaciones": f"{ops:,}",
             "Tiempo (ms)": round(tt * 1e3, 3), "Complejidad": "Θ(n³)"},
            {"Algoritmo": "Warshall (filas de bits)", "Operaciones": f"{ors:,} OR de fila",
             "Tiempo (ms)": round(tw * 1e3, 3), "Complejidad": "Θ(n³/w)"},
            {"Algoritmo": "Búsqueda en anchura", "Operaciones": f"{rel:,} aristas",
             "Tiempo (ms)": round(tb * 1e3, 3), "Complejidad": "O(n(n+m))"}]))
        if matriz_a_filas(W3) == fw == fb:
            st.success("Los tres algoritmos producen exactamente el mismo cierre.")
        else:
            st.error("Los algoritmos discrepan.")
    st.markdown("##### Matriz del cierre R⁺")
    lim2 = st.slider("Cursos a mostrar", 5, min(malla.n, 40), min(malla.n, 20), key="c_lim")
    components.html(V.svg_matriz(cod, filas_a_matriz(res["cierre"], malla.n), maximo=lim2),
                    height=lim2 * 22 + 110)

# ----------------------------------------------------------------- Warshall
with T[3]:
    st.markdown("#### Warshall paso a paso")
    st.latex(r"W_k[i,j] = W_{k-1}[i,j] \;\vee\; (W_{k-1}[i,k] \wedge W_{k-1}[k,j])")
    st.caption("Invariante: tras el paso k, W[i,j] = 1 si y solo si existe un camino "
               "de i a j cuyos vértices intermedios están en {1, …, k}.")
    c1, c2 = st.columns([2, 3])
    with c1:
        modo = st.radio("Cursos del ejemplo",
                        ["Ruta crítica (recomendado)", "Primeros cursos por ciclo"],
                        key="w_modo",
                        help="La ruta crítica garantiza cadenas de prerrequisitos, "
                             "que es donde Warshall añade pares nuevos.")
    with c2:
        sub = st.slider("Cuántos cursos", 4, min(malla.n, 14), 8, key="w_sub")
    idx = V.subconjunto_warshall(malla, res, sub,
                                 "ciclo" if modo.startswith("Primeros") else "critica")
    etiq = [cod[i] for i in idx]
    A = V.matriz_subconjunto(malla, idx)
    _, _, pasos = warshall_triple(A, historial=True)
    total_nuevos = sum(map(sum, pasos[-1])) - sum(map(sum, A))
    if total_nuevos == 0:
        st.warning("Estos cursos no forman ninguna cadena de dos prerrequisitos "
                   "seguidos, así que el cierre coincide con la relación y el "
                   "algoritmo no añade ningún par: al avanzar los pasos no cambia "
                   "nada. Elige «Ruta crítica» o aumenta el número de cursos.")
    k = st.slider("Paso k", 0, sub, 0, key="w_k")
    nuevos = None
    if k > 0:
        nuevos = [[1 if pasos[k][x][y] and not pasos[k - 1][x][y] else 0
                   for y in range(sub)] for x in range(sub)]
    izq, der = st.columns([2, 1])
    with izq:
        components.html(V.svg_matriz(etiq, pasos[k], nuevos=nuevos, maximo=sub),
                        height=sub * 22 + 110)
    with der:
        agregados = sum(map(sum, nuevos)) if nuevos else 0
        st.metric("Paso", "W₀ = R" if k == 0 else (f"W{k} (k = {etiq[k-1]})"
                                                   if k < sub else f"W{sub} = R⁺"))
        st.metric("Pares nuevos en este paso", agregados)
        st.metric("Pares acumulados", sum(map(sum, pasos[k])))
        st.caption(f"Naranja: pares que aparecen en este paso. Azul: ya existían. "
                   f"En total, el algoritmo añade {total_nuevos} pares.")
        if k > 0 and k <= sub:
            st.caption(f"En este paso se permite que los caminos pasen por "
                       f"**{etiq[k-1]}**.")

# ----------------------------------------------------------------- reducción
with T[4]:
    st.markdown("#### Reducción transitiva y prerrequisitos redundantes")
    st.latex(r"R_{red} = R^{+} \setminus (R^{+} \circ R^{+})")
    a, b, c = st.columns(3)
    a.metric("Prerrequisitos declarados |R|", res["R"])
    b.metric("Relaciones de cobertura |R_red|", res["R_red"])
    c.metric("Redundantes", len(res["redundantes"]))
    if res["redundantes"]:
        st.warning("Estos prerrequisitos se deducen por transitividad: quitarlos no "
                   "cambia el orden ni habilita ningún curso antes.")
        st.dataframe(V.df_redundantes(malla, res), hide_index=True)
    else:
        st.success("La malla no declara ningún prerrequisito redundante: todos los "
                   "arcos de R son relaciones de cobertura.")

# ----------------------------------------------------------------- orden
with T[5]:
    st.markdown("#### Estructura del orden parcial")
    a, b = st.columns(2)
    with a:
        st.markdown("**Elementos minimales** — sin prerrequisitos")
        st.write(", ".join(cod[i] for i in res["minimales"]))
        st.markdown(f"**Cadena más larga — ruta crítica ({len(res['cadena'])} cursos)**")
        st.write(" → ".join(cod[i] for i in res["cadena"]))
        st.caption("Su longitud es el número mínimo de semestres: ningún plan puede "
                   "ser más corto, porque estos cursos deben llevarse uno tras otro.")
    with b:
        st.markdown("**Elementos maximales** — no habilitan ningún curso")
        st.write(", ".join(cod[i] for i in res["maximales"]))
        st.markdown(f"**Anticadena máxima ({len(res['anticadena'])} cursos)**")
        st.write(", ".join(cod[i] for i in res["anticadena"]))
        st.caption("Ningún par de estos cursos es comparable, así que podrían cursarse "
                   "a la vez. Por el teorema de Dilworth su tamaño es n − ν(R⁺).")
    st.markdown("##### Cursos por semestre más temprano posible")
    conteo = pd.Series(res["niveles"]).value_counts().sort_index()
    st.bar_chart(pd.DataFrame({"Cursos": conteo.values},
                              index=[f"Semestre {i}" for i in conteo.index]))

# ----------------------------------------------------------------- planes
with T[6]:
    st.markdown("#### Planes de matrícula válidos (órdenes topológicos)")
    st.latex(r"f(S) = \sum_{v \in M(S)} f(S \cup \{v\}), \qquad f(C) = 1")
    st.caption("M(S) son los cursos cuyos prerrequisitos están todos en S. Contar "
               "extensiones lineales es #P-completo, así que el conteo exacto solo es "
               "viable sobre un subconjunto de cursos.")
    k = st.slider("Primeros k cursos por ciclo", 2, min(malla.n, 18),
                  min(14, malla.n), key="t_k")
    idx = sorted(range(malla.n), key=lambda i: (malla.ciclos[cod[i]], i))[:k]
    pos = {v: q for q, v in enumerate(idx)}
    sub = [[pos[j] for j in idx if (res["cierre"][i] >> j) & 1] for i in idx]
    try:
        total = contar_ordenes(sub)
        a, b = st.columns(2)
        a.metric("Planes válidos", f"{total:,}")
        b.metric("Sin ningún prerrequisito", f"{math.factorial(k):,}")
        st.caption(f"Los prerrequisitos descartan el "
                   f"{100 * (1 - total / math.factorial(k)):.2f} % de los órdenes posibles.")
        if st.checkbox("Mostrar algunos planes", key="t_ver"):
            for n_, plan in enumerate(enumerar_ordenes(sub, limite=5), 1):
                st.code(f"{n_}.  " + "  →  ".join(cod[idx[v]] for v in plan))
    except EstadosExcedidos:
        st.error("Demasiados estados para el conteo exacto: reduce k.")

# ----------------------------------------------------------------- simulador
with T[7]:
    st.markdown("#### Simulador de avance académico")
    st.caption("Marca los cursos aprobados y el sistema calcula qué puedes matricular "
               "ahora y en cuántos semestres terminarías.")
    pre = st.multiselect("Cursos aprobados", range(malla.n), format_func=nom, key="s_ap")
    aprobados = set(pre)
    carga = st.slider("Máximo de cursos por semestre", 3, 10, 6, key="s_carga")
    hab = habilitados(malla, aprobados)
    plan = plan_por_semestres(malla, aprobados, max_cursos=carga)
    a, b, c = st.columns(3)
    a.metric("Aprobados", len(aprobados))
    b.metric("Puedes matricular ahora", len(hab))
    c.metric("Semestres restantes", len(plan))
    if hab:
        st.markdown("##### Cursos habilitados, ordenados por impacto")
        st.dataframe(V.df_avance(malla, res, aprobados), hide_index=True)
    if plan:
        st.markdown("##### Plan propuesto")
        st.caption("En cada semestre se toman primero los cursos que encabezan las "
                   "rutas más largas, para no alargar la carrera.")
        st.dataframe(pd.DataFrame([
            {"Semestre": i, "Cursos": len(s),
             "Detalle": ", ".join(cod[j] for j in s)}
            for i, s in enumerate(plan, 1)]), hide_index=True)
    else:
        st.success("No quedan cursos pendientes.")

# ----------------------------------------------------------------- consultas
with T[8]:
    st.markdown("#### Consultas sobre el cierre")
    curso = st.selectbox("Curso", range(malla.n), format_func=nom, key="q_c")
    a, b = st.columns(2)
    hb = habilita(res["cierre"], curso)
    rq = requiere(res["cierre"], curso)
    with a:
        st.markdown(f"**Aprobarlo habilita {len(hb)} cursos** (fila de R⁺)")
        st.write(", ".join(cod[j] for j in hb) or "ningún curso")
    with b:
        st.markdown(f"**Requiere aprobar antes {len(rq)} cursos** (columna de R⁺)")
        st.write(", ".join(cod[i] for i in rq) or "ningún curso")
    st.markdown("##### Prerrequisitos directos")
    st.write(", ".join(malla.prereq[cod[curso]]) or "ninguno")

# ----------------------------------------------------------------- exportar
with T[9]:
    st.markdown("#### Exportar resultados")
    st.caption("Los mismos datos que usan el informe, el artículo y el póster.")
    cursos_csv = V.df_cursos(malla, res).to_csv(index=False)
    red_csv = V.df_redundantes(malla, res).to_csv(index=False)
    resumen = V.resumen_csv(malla, res)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("resumen.csv", resumen)
        z.writestr("cursos.csv", cursos_csv)
        z.writestr("prerrequisitos_redundantes.csv", red_csv)
        z.writestr("diagrama_hasse.svg", V.svg_hasse(malla, res)[0])
    a, b, c = st.columns(3)
    a.download_button("Resumen (CSV)", resumen, f"resumen_{malla.nombre}.csv")
    b.download_button("Cursos (CSV)", cursos_csv, f"cursos_{malla.nombre}.csv")
    c.download_button("Todo (ZIP)", buf.getvalue(), f"analisis_{malla.nombre}.zip")
    st.markdown("---")
    st.markdown(
        "Para regenerar las tablas y figuras de los experimentos:\n\n"
        "```\npython -m experimentos.run_todo\n```")
