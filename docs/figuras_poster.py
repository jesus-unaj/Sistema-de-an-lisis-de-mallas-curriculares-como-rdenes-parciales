"""Figuras del póster: tamaño final y tipografía grande (legibles a dos metros)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from nucleo import analizar, cargar_csv
from experimentos.rutas import csv_de_mallas
from ._comun import FIG, RES

NAVY, GOLD, RED, GRIS = "#1E2761", "#E8A33D", "#C0392B", "#7F7F7F"
SALIDA = FIG / "poster"


def _estilo():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 20,
                         "axes.labelsize": 22, "xtick.labelsize": 20,
                         "ytick.labelsize": 20, "legend.fontsize": 18})


def _guardar(fig, nombre):
    SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = SALIDA / nombre
    fig.savefig(ruta, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ruta


def tiempos():
    r = pd.read_csv(RES / "tabla_barrido_n.csv")
    aj = pd.read_csv(RES / "ajuste_modelo.csv")
    n = r["n"].to_numpy(float)
    cw = aj[aj.algoritmo == "warshall"].iloc[0]
    cb = aj[aj.algoritmo == "bfs"].iloc[0]
    mw = cw.coef_1 * r.w_pruebas + cw.coef_2 * r.w_ors * n / 64
    mb = cb.coef_1 * r.b_visitas + cb.coef_2 * r.b_relajaciones
    fig, ax = plt.subplots(figsize=(9.4, 5.6))
    for col, lo, hi, mod, c, et in (
            ("mediana_warshall_ms", "ic_w_inf", "ic_w_sup", mw, NAVY, "Warshall"),
            ("mediana_bfs_ms", "ic_b_inf", "ic_b_sup", mb, GOLD, "BFS")):
        y = r[col]
        ax.errorbar(n, y, yerr=[y - r[lo], r[hi] - y], fmt="o", ms=9, color=c,
                    capsize=3, label=f"{et} medido")
        ax.plot(n, mod, "--", lw=3, color=c, label=f"{et} modelo")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("n (cursos)"); ax.set_ylabel("Tiempo mediano (ms)")
    ax.grid(alpha=.3, which="both")
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    return _guardar(fig, "p_tiempos.png")


def densidad():
    r = pd.read_csv(RES / "tabla_barrido_densidad.csv")
    sub = r[r.razon_W_sobre_BFS < 1]
    cruce = float(sub.grado_salida.min()) if len(sub) else None
    fig, ax = plt.subplots(figsize=(9.4, 5.6))
    ax.plot(r.grado_salida, r.mediana_warshall_ms, "o-", ms=9, lw=3, color=NAVY,
            label="Warshall")
    ax.plot(r.grado_salida, r.mediana_bfs_ms, "o-", ms=9, lw=3, color=GOLD, label="BFS")
    ax.set_xscale("log", base=2); ax.set_yscale("log")
    ax.set_xticks(r.grado_salida)
    ax.set_xticklabels([str(int(g)) for g in r.grado_salida])
    if cruce:
        ax.axvline(cruce, color=RED, ls=":", lw=3)
        ax.text(cruce * 1.08, ax.get_ylim()[0] * 1.8,
                f"Warshall gana\ndesde {int(cruce)}", color=RED, fontsize=18)
    ax.set_xlabel("Grado de salida medio (n = 500)")
    ax.set_ylabel("Tiempo mediano (ms)")
    ax.grid(alpha=.3, which="both")
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    return _guardar(fig, "p_densidad.png")


def hasse():
    archivos, _ = csv_de_mallas()
    m = cargar_csv(archivos[0], nombre=archivos[0].stem)
    res = analizar(m)
    niv, red, n = res["niveles"], res["reduccion"], m.n
    por = {}
    for i in range(n):
        por.setdefault(niv[i], []).append(i)
    y = {}
    for L in sorted(por):
        nodos = por[L]
        if L == 1:
            nodos.sort(key=lambda i: m.codigos[i])
        else:
            def centro(b):
                ps = [y[a] for a in range(n) if (red[a] >> b) & 1 and a in y]
                return float(np.mean(ps)) if ps else 0.0
            nodos.sort(key=lambda b: (centro(b), m.codigos[b]))
        for k, v in enumerate(nodos):
            y[v] = -(k - (len(nodos) - 1) / 2)
    cad = res["cadena"]
    en = {(cad[k], cad[k + 1]) for k in range(len(cad) - 1)}
    fig, ax = plt.subplots(figsize=(9.4, 5.3))
    for a in range(n):
        for b in range(n):
            if (red[a] >> b) & 1:
                c = (a, b) in en
                ax.plot([niv[a], niv[b]], [y[a], y[b]],
                        color=RED if c else "#B0B0B0", lw=4 if c else 0.9,
                        zorder=2 if c else 1)
    cs = set(cad)
    for i in range(n):
        ax.scatter(niv[i], y[i], s=150 if i in cs else 45,
                   color=RED if i in cs else NAVY, zorder=3)
    for i in cad:
        ax.annotate(m.codigos[i], (niv[i], y[i]), textcoords="offset points",
                    xytext=(0, 11), ha="center", fontsize=14, color=RED,
                    fontweight="bold", zorder=5,
                    bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=.85))
    ax.set_xticks(sorted(por)); ax.set_yticks([])
    ax.set_xlabel("Semestre más temprano posible")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_title(f"Hasse: ruta crítica de {len(cad)} cursos", fontsize=21,
                 color=NAVY, fontweight="bold")
    fig.tight_layout()
    return _guardar(fig, "p_hasse.png")


def arquitectura():
    fig, ax = plt.subplots(figsize=(9.4, 8.6))
    ax.set_xlim(0, 100); ax.set_ylim(-1, 100); ax.axis("off")

    def caja(x, yy, w, hh, txt, fc, tc="white", fs=21, ec=None):
        ax.add_patch(FancyBboxPatch((x, yy), w, hh,
                                    boxstyle="round,pad=0.4,rounding_size=2",
                                    fc=fc, ec=ec or fc, lw=2))
        ax.text(x + w / 2, yy + hh / 2, txt, ha="center", va="center", color=tc,
                fontsize=fs, fontweight="bold", linespacing=1.25)

    def flecha(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                     mutation_scale=34, lw=3.5, color=GRIS))

    caja(18, 88, 64, 11, "datos/  ·  malla en CSV\n(curso, ciclo, prerrequisitos)",
         "#EEF2FA", NAVY, 20, ec=NAVY)
    flecha(50, 88, 50, 80)
    ax.add_patch(FancyBboxPatch((6, 34), 88, 46,
                                boxstyle="round,pad=0.4,rounding_size=2",
                                fc="white", ec=NAVY, lw=4))
    ax.text(50, 76.5, "nucleo/  (biblioteca estándar)", ha="center", va="center",
            fontsize=23, color=NAVY, fontweight="bold")
    for t, yy in (("Malla · propiedades · ciclos", 67),
                  ("Cierre: Warshall y BFS", 58.5),
                  ("Reducción · cadena · anticadena", 50),
                  ("Órdenes topológicos · simulación", 41.5)):
        caja(11, yy - 3.4, 78, 7.2, t, NAVY, fs=19)
    flecha(30, 34, 24, 27)
    flecha(70, 34, 76, 27)
    caja(2, 13, 44, 13, "app.py\ninterfaz web", GOLD, NAVY, 21)
    caja(54, 13, 44, 13, "experimentos/\n30 rep., semillas fijas", GOLD, NAVY, 21)
    flecha(76, 13, 76, 8.6)
    caja(54, 0.5, 44, 7.5, "resultados/ · figuras/", "#EEF2FA", NAVY, 18, ec=NAVY)
    caja(2, 0.5, 44, 7.5, "tests/  pytest · hypothesis", "#EEF2FA", NAVY, 17, ec=NAVY)
    fig.tight_layout(pad=0.2)
    return _guardar(fig, "p_arquitectura.png")


def todas():
    _estilo()
    return [tiempos(), densidad(), hasse(), arquitectura()]


if __name__ == "__main__":
    for r in todas():
        print(" ", r)
