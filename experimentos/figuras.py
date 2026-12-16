"""Figuras (PNG, 300 dpi): Warshall paso a paso, Hasse con ruta crítica,
órdenes topológicos vs prerrequisitos eliminados y tiempo medido vs modelo."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from nucleo import warshall_triple
from .rutas import FIGURAS, RESULTADOS

DPI = 300


def _guardar(fig, nombre):
    FIGURAS.mkdir(exist_ok=True)
    ruta = FIGURAS / nombre
    fig.savefig(ruta, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    return ruta


def seleccion_warshall(malla, tam=6):
    """Primeros `tam` cursos (por ciclo) que forman un subgrafo con aristas internas."""
    orden = sorted(range(malla.n), key=lambda i: (malla.ciclos[malla.codigos[i]], i))
    ady = malla.ady()
    mejor, mejor_m = orden[:tam], -1
    for ini in range(0, max(1, malla.n - tam)):
        sub = orden[ini:ini + tam]
        m = sum(1 for i in sub for j in ady[i] if j in sub)
        if m > mejor_m:
            mejor, mejor_m = sub, m
    return mejor


def figura_warshall(malla, seleccion=None):
    """Matrices W_0, ..., W_k de Warshall sobre un subconjunto de cursos."""
    sel = seleccion or seleccion_warshall(malla)
    pos = {v: k for k, v in enumerate(sel)}
    n = len(sel)
    A = [[0] * n for _ in range(n)]
    for i in sel:
        for j in malla.ady()[i]:
            if j in pos:
                A[pos[i]][pos[j]] = 1
    _, _, pasos = warshall_triple(A, historial=True)
    cols = min(4, n + 1)
    filas = math.ceil((n + 1) / cols)
    fig, axs = plt.subplots(filas, cols, figsize=(3.2 * cols, 3.4 * filas))
    axs = np.atleast_1d(axs).ravel()
    etiquetas = [malla.codigos[i] for i in sel]
    for k, W in enumerate(pasos):
        img = np.array(W, dtype=float)
        if k > 0:
            img = img + (np.array(W) - np.array(pasos[k - 1])) * 1.0   # nuevos = 2
        ax = axs[k]
        ax.imshow(img, cmap=matplotlib.colors.ListedColormap(["white", "#9ecae1", "#08306b"]),
                  vmin=0, vmax=2)
        ax.set_title("W₀ = R" if k == 0 else (f"W{k}  (k = {etiquetas[k-1]})" if k < n else f"W{k} = R⁺"),
                     fontsize=9)
        ax.set_xticks(range(n)); ax.set_yticks(range(n))
        ax.set_xticklabels(etiquetas, rotation=90, fontsize=6)
        ax.set_yticklabels(etiquetas, fontsize=6)
        ax.set_xticks(np.arange(-.5, n, 1), minor=True); ax.set_yticks(np.arange(-.5, n, 1), minor=True)
        ax.grid(which="minor", color="#cccccc", linewidth=0.5)
        ax.tick_params(which="both", length=0)
    for ax in axs[len(pasos):]:
        ax.axis("off")
    fig.suptitle("Warshall paso a paso (celdas oscuras: aparecen en ese paso)", fontsize=10)
    return _guardar(fig, "fig1_warshall_paso_a_paso.png")


def figura_hasse(malla, res):
    """Diagrama de Hasse por semestre más temprano, con la ruta crítica resaltada."""
    niv, red = res["niveles"], res["reduccion"]
    n = malla.n
    porniv = {}
    for i in range(n):
        porniv.setdefault(niv[i], []).append(i)
    y = {}
    for L in sorted(porniv):
        nodos = porniv[L]
        if L == 1:
            nodos.sort(key=lambda i: malla.codigos[i])
        else:
            pred = [[a for a in range(n) if (red[a] >> b) & 1] for b in range(n)]
            nodos.sort(key=lambda b: (np.mean([y[a] for a in pred[b] if a in y] or [0]),
                                      malla.codigos[b]))
        for k, v in enumerate(nodos):
            y[v] = -(k - (len(nodos) - 1) / 2)
    cadena = res["cadena"]
    en_cadena = {(cadena[k], cadena[k + 1]) for k in range(len(cadena) - 1)}
    fig, ax = plt.subplots(figsize=(16, 9))
    for a in range(n):
        for b in range(n):
            if (red[a] >> b) & 1:
                crit = (a, b) in en_cadena
                ax.plot([niv[a], niv[b]], [y[a], y[b]],
                        color="#d62728" if crit else "#999999",
                        lw=3 if crit else 0.8, zorder=2 if crit else 1)
    for a, b in res["redundantes"]:
        ax.plot([niv[a], niv[b]], [y[a], y[b]], color="#1f77b4", lw=1.2, ls="--", zorder=1)
    cs = set(cadena)
    for i in range(n):
        ax.scatter(niv[i], y[i], s=420, zorder=3, color="#fdd" if i in cs else "white",
                   edgecolor="#d62728" if i in cs else "#555555", linewidth=1.2)
        ax.text(niv[i], y[i], malla.codigos[i], ha="center", va="center", fontsize=6, zorder=4)
    ax.set_xlabel("Semestre más temprano posible")
    ax.set_xticks(sorted(porniv)); ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_title(f"Diagrama de Hasse – {malla.nombre}: ruta crítica de {len(cadena)} cursos "
                 f"(rojo); prerrequisito redundante (azul punteado)", fontsize=11)
    return _guardar(fig, "fig2_hasse_ruta_critica.png")


def figura_ordenes(df=None):
    df = df if df is not None else pd.read_csv(RESULTADOS / "ordenes_vs_eliminados.csv")
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    for malla, g in df.groupby("malla"):
        a = g.groupby("k")["log10_ordenes"].agg(["mean", "std", "count"])
        se = (a["std"].fillna(0) / np.sqrt(a["count"])) * 1.96
        ax.errorbar(a.index, a["mean"], yerr=se, marker="o", ms=3, capsize=2, label=malla)
    ax.set_xlabel("Prerrequisitos eliminados (k)")
    ax.set_ylabel("log₁₀ (órdenes topológicos)")
    ax.set_title("Planes de matrícula válidos vs prerrequisitos eliminados")
    ax.grid(alpha=0.3); ax.legend(fontsize=7)
    return _guardar(fig, "fig3_ordenes_vs_eliminados.png")


def figura_tiempos(res=None, ajuste=None):
    """Tiempo medido (mediana, IC bootstrap 95 %) con el modelo de conteo de operaciones superpuesto."""
    res = res if res is not None else pd.read_csv(RESULTADOS / "tabla_barrido_n.csv")
    aj = ajuste if ajuste is not None else pd.read_csv(RESULTADOS / "ajuste_modelo.csv")
    n = res["n"].to_numpy(float)
    cw = aj[aj.algoritmo == "warshall"].iloc[0]
    cb = aj[aj.algoritmo == "bfs"].iloc[0]
    mw = cw.coef_1 * res["w_pruebas"] + cw.coef_2 * res["w_ors"] * n / 64
    mb = cb.coef_1 * res["b_visitas"] + cb.coef_2 * res["b_relajaciones"]
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    for col, lo, hi, modelo, c, et in (
            ("mediana_warshall_ms", "ic_w_inf", "ic_w_sup", mw, "#1f77b4", "Warshall"),
            ("mediana_bfs_ms", "ic_b_inf", "ic_b_sup", mb, "#d62728", "BFS")):
        y = res[col]
        ax.errorbar(n, y, yerr=[y - res[lo], res[hi] - y], fmt="o", color=c, capsize=2, label=f"{et} (medido)")
        ax.plot(n, modelo, "--", color=c, label=f"{et} (modelo de operaciones)")
    ax.plot(n, res["mediana_networkx_ms"], "s:", color="gray", ms=3, label="networkx")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("n (cursos)"); ax.set_ylabel("Tiempo mediano (ms)")
    ax.set_title("Cierre transitivo en DAG dispersos (grado de salida medio 3)")
    ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=7)
    return _guardar(fig, "fig4_tiempo_medido_vs_modelo.png")


def figura_densidad(res=None):
    res = res if res is not None else pd.read_csv(RESULTADOS / "tabla_barrido_densidad.csv")
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.plot(res["grado_salida"], res["mediana_warshall_ms"], "o-", label="Warshall")
    ax.plot(res["grado_salida"], res["mediana_bfs_ms"], "o-", label="BFS")
    ax.set_xscale("log", base=2); ax.set_yscale("log")
    ax.set_xlabel("Grado de salida medio (n = 500)"); ax.set_ylabel("Tiempo mediano (ms)")
    ax.set_title("Efecto de la densidad en el cierre transitivo")
    ax.grid(alpha=0.3, which="both"); ax.legend()
    return _guardar(fig, "fig5_densidad.png")
