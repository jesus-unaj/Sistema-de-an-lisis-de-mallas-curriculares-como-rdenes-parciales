"""Experimentos del Proyecto 4. Semillas fijas; escribe CSV en resultados/."""
import csv
import itertools
import random
import math

import numpy as np
import pandas as pd
import networkx as nx
from scipy.optimize import nnls

from nucleo import (cargar_csv, analizar, warshall_bits, cierre_bfs, warshall_triple,
                    matriz_a_filas, reduccion_transitiva, contar_ordenes,
                    anticadena_maxima, es_transitiva, filas_a_matriz, es_orden_parcial)
from .generadores import dag_aleatorio
from .medicion import medir_grafo
from .estadistica import ic_bootstrap_mediana, wilcoxon_unilateral, clopper_pearson
from .rutas import RESULTADOS, csv_de_mallas

TAMANOS = [50, 100, 200, 300, 500, 750, 1000, 1500, 2000]
GRADOS = [1, 2, 4, 8, 16, 32, 64, 128]
REPS = 30


def _resumen(df, clave):
    filas = []
    for k, g in df.groupby(clave):
        w, b = g["t_warshall_ms"].to_numpy(), g["t_bfs_ms"].to_numpy()
        p, delta = wilcoxon_unilateral(w, b)          # H1: BFS más rápido que Warshall
        lw, hw = ic_bootstrap_mediana(w)
        lb, hb = ic_bootstrap_mediana(b)
        filas.append({
            clave: k, "reps": len(g),
            "mediana_warshall_ms": np.median(w), "ic_w_inf": lw, "ic_w_sup": hw,
            "mediana_bfs_ms": np.median(b), "ic_b_inf": lb, "ic_b_sup": hb,
            "mediana_networkx_ms": np.median(g["t_networkx_ms"]),
            "razon_W_sobre_BFS": np.median(w) / np.median(b),
            "p_wilcoxon": p, "delta": delta,
            "m_medio": g["m"].mean(), "w_ors": g["w_ors"].median(),
            "w_pruebas": g["w_pruebas"].median(),
            "b_relajaciones": g["b_relajaciones"].median(),
            "b_visitas": g["b_visitas"].median(),
        })
    return pd.DataFrame(filas)


def barrido_n():
    reg = []
    for n in TAMANOS:
        for s in range(REPS):
            ady = dag_aleatorio(n, 6 / (n - 1), 1000 * n + s)   # grado de salida medio 3
            reg.append({"rep": s, **medir_grafo(ady)})
    df = pd.DataFrame(reg)
    df.to_csv(RESULTADOS / "tiempos_barrido_n_crudo.csv", index=False)
    res = _resumen(df, "n")
    res.to_csv(RESULTADOS / "tabla_barrido_n.csv", index=False)
    return res


def barrido_densidad(n=500):
    reg = []
    for d in GRADOS:
        p = min(1.0, 2 * d / (n - 1))
        for s in range(REPS):
            ady = dag_aleatorio(n, p, 7000 + 31 * d + s)
            reg.append({"grado_salida": d, "rep": s, **medir_grafo(ady)})
    df = pd.DataFrame(reg)
    df.to_csv(RESULTADOS / "tiempos_barrido_densidad_crudo.csv", index=False)
    res = _resumen(df, "grado_salida")
    res.to_csv(RESULTADOS / "tabla_barrido_densidad.csv", index=False)
    return res


def ajuste_modelo(res):
    """Ajusta t ≈ a·X1 + b·X2 por mínimos cuadrados no negativos a la mediana por n (conteo de operaciones)."""
    n = res["n"].to_numpy(float)
    Xw = np.column_stack([res["w_pruebas"], res["w_ors"] * n / 64])
    Xb = np.column_stack([res["b_visitas"], res["b_relajaciones"]])
    out = []
    for nombre, X, y in (("warshall", Xw, res["mediana_warshall_ms"]),
                         ("bfs", Xb, res["mediana_bfs_ms"])):
        coef, _ = nnls(X, y.to_numpy())          # coeficientes no negativos
        pred = X @ coef
        ss = float(np.sum((y - y.mean()) ** 2))
        r2 = 1 - float(np.sum((y - pred) ** 2)) / ss if ss else float("nan")
        out.append({"algoritmo": nombre, "coef_1": coef[0], "coef_2": coef[1], "R2": r2})
    pd.DataFrame(out).to_csv(RESULTADOS / "ajuste_modelo.csv", index=False)
    # exponentes log-log entre n = 300 y 2000
    sub = res[res["n"] >= 300]
    exps = []
    for nombre, col in (("warshall", "mediana_warshall_ms"), ("bfs", "mediana_bfs_ms")):
        x, y = np.log(sub["n"].to_numpy(float)), np.log(sub[col].to_numpy(float))
        pend, _ = np.polyfit(x, y, 1)
        exps.append({"algoritmo": nombre, "exponente_300_2000": pend})
    pd.DataFrame(exps).to_csv(RESULTADOS / "exponentes_loglog.csv", index=False)
    return out, exps


def _nx(ady):
    G = nx.DiGraph()
    G.add_nodes_from(range(len(ady)))
    G.add_edges_from((i, j) for i, v in enumerate(ady) for j in v)
    return G


def _aristas(filas):
    return {(i, j) for i, f in enumerate(filas) for j in range(len(filas)) if (f >> j) & 1}


def estructura_mallas():
    """Tabla de estructura (n, |R|, redundantes, cadena, ancho) y prueba de H2."""
    archivos, reales = csv_de_mallas()
    filas, mallas = [], []
    for a in archivos:
        m = cargar_csv(a, nombre=a.stem)
        r = analizar(m)
        if not r["valida"]:
            filas.append({"malla": m.nombre, "n": m.n, "R": r["R"], "valida": False})
            continue
        mallas.append((m, r))
        niv = r["niveles"]
        filas.append({
            "malla": m.nombre, "n": m.n, "R": r["R"], "R_cierre": r["R_cierre"],
            "R_red": r["R_red"], "redundantes": len(r["redundantes"]),
            "cadena": len(r["cadena"]), "ancho": len(r["anticadena"]),
            "ciclos_nominales": max(m.ciclos.values()),
            "grado_salida_medio": r["R"] / m.n, "valida": True,
            "datos_reales": reales,
        })
    df = pd.DataFrame(filas)
    df.to_csv(RESULTADOS / "estructura_mallas.csv", index=False)
    # H2: mallas con al menos una redundancia y proporción de prerrequisitos redundantes
    ok = df[df["valida"]]
    k_mallas = int((ok["redundantes"] > 0).sum())
    tot_R, tot_red = int(ok["R"].sum()), int(ok["redundantes"].sum())
    h2 = {"mallas": len(ok), "mallas_con_redundancia": k_mallas,
          "ic_mallas": clopper_pearson(k_mallas, len(ok)) if len(ok) else (None, None),
          "prerrequisitos": tot_R, "redundantes": tot_red,
          "ic_prerrequisitos": clopper_pearson(tot_red, tot_R) if tot_R else (None, None),
          "datos_reales": reales}
    pd.DataFrame([{**h2, "ic_mallas": str(h2["ic_mallas"]),
                   "ic_prerrequisitos": str(h2["ic_prerrequisitos"])}]
                 ).to_csv(RESULTADOS / "prueba_H2.csv", index=False)
    return df, mallas, h2


def validacion(mallas):
    """Cuaderno de validación: contraste con networkx y fuerza bruta."""
    casos = []

    def caso(nombre, esperado, obtenido):
        casos.append({"caso": nombre, "valor_teorico_o_referencia": esperado,
                      "valor_software": obtenido, "coincide": esperado == obtenido})

    for m, r in mallas:
        ady = m.ady()
        G = _nx(ady)
        cn = _aristas(r["cierre"])
        caso(f"{m.nombre}: cierre = networkx.transitive_closure_dag",
             len(set(nx.transitive_closure_dag(G).edges())), len(cn))
        caso(f"{m.nombre}: cierre idéntico (conjunto de pares)",
             True, cn == set(nx.transitive_closure_dag(G).edges()))
        caso(f"{m.nombre}: reducción = networkx.transitive_reduction",
             True, _aristas(r["reduccion"]) == set(nx.transitive_reduction(G).edges()))
        A = m.matriz()
        W, _, _ = warshall_triple(A)
        caso(f"{m.nombre}: Warshall triple = Warshall bits = BFS",
             True, matriz_a_filas(W) == r["cierre"] == cierre_bfs(ady)[0])
        caso(f"{m.nombre}: R+ transitiva", True, es_transitiva(filas_a_matriz(r["cierre"])))
        caso(f"{m.nombre}: R* orden parcial", True, r["orden_parcial"])
        caso(f"{m.nombre}: cadena más larga = camino más largo (networkx)",
             nx.dag_longest_path_length(G) + 1, len(r["cadena"]))

    # 200 grafos aleatorios pequeños
    ok_cierre = ok_red = ok_top = ok_anti = 0
    for s in range(200):
        n = 2 + s % 8                      # 2 <= n <= 9
        ady = dag_aleatorio(n, 0.1 + 0.08 * (s % 9), 31337 + s)
        G = _nx(ady)
        f, _ = warshall_bits(ady)
        ok_cierre += _aristas(f) == set(nx.transitive_closure_dag(G).edges())
        ok_red += _aristas(reduccion_transitiva(f)) == set(nx.transitive_reduction(G).edges())
        ok_top += contar_ordenes(ady) == sum(1 for _ in nx.all_topological_sorts(G))
        ancho = 0
        for r_ in range(n, 0, -1):
            if any(all(not ((f[a] >> b) & 1 or (f[b] >> a) & 1)
                       for a, b in itertools.combinations(sub, 2))
                   for sub in itertools.combinations(range(n), r_)):
                ancho = r_
                break
        ok_anti += len(anticadena_maxima(f)) == ancho
    caso("200 grafos: cierre = networkx", 200, ok_cierre)
    caso("200 grafos: reducción = networkx", 200, ok_red)
    caso("200 grafos: órdenes topológicos = all_topological_sorts", 200, ok_top)
    caso("200 grafos: anticadena máxima = fuerza bruta", 200, ok_anti)
    df = pd.DataFrame(casos)
    df.to_csv(RESULTADOS / "validacion.csv", index=False)
    return df


def ordenes_vs_eliminados(mallas, tam=14, reps=10, semilla=2026):
    """Órdenes topológicos de los `tam` primeros cursos al eliminar k prerrequisitos al azar."""
    reg = []
    for m, r in mallas:
        idx = sorted(range(m.n), key=lambda i: (m.ciclos[m.codigos[i]], i))[:tam]
        pos = {v: k for k, v in enumerate(idx)}
        cierre = r["cierre"]
        # orden inducido: R+ restringido al subconjunto (sigue siendo transitivo)
        ady = [[pos[j] for j in idx if (cierre[i] >> j) & 1] for i in idx]
        filas, _ = warshall_bits(ady)
        red = reduccion_transitiva(filas)
        coberturas = [(a, b) for a, f in enumerate(red) for b in range(len(idx)) if (f >> b) & 1]
        rng = random.Random(semilla)
        for k in range(0, min(len(coberturas), 12) + 1):
            for rep in range(reps if k else 1):
                quitar = set(rng.sample(coberturas, k))
                ad = [[b for (a2, b) in coberturas if a2 == a and (a2, b) not in quitar]
                      for a in range(len(idx))]
                reg.append({"malla": m.nombre, "k": k, "rep": rep,
                            "ordenes": contar_ordenes(ad),
                            "coberturas_base": len(coberturas)})
    df = pd.DataFrame(reg)
    df["log10_ordenes"] = df["ordenes"].map(lambda v: math.log10(v))
    df.to_csv(RESULTADOS / "ordenes_vs_eliminados.csv", index=False)
    return df


def ejecutar_todo():
    RESULTADOS.mkdir(exist_ok=True)
    estructura, mallas, h2 = estructura_mallas()
    val = validacion(mallas)
    res_n = barrido_n()
    res_d = barrido_densidad()
    ajuste = ajuste_modelo(res_n)
    ordenes = ordenes_vs_eliminados(mallas)
    return {"estructura": estructura, "h2": h2, "validacion": val,
            "barrido_n": res_n, "barrido_densidad": res_d, "ajuste": ajuste,
            "ordenes": ordenes, "mallas": mallas}


if __name__ == "__main__":
    ejecutar_todo()
