"""Funciones de presentación para la interfaz (sin dependencias de Streamlit).

Se mantienen aparte de `nucleo/` porque no forman parte del modelo matemático,
y aparte de `app.py` para poder probarlas sin levantar la interfaz.
"""
import html

import pandas as pd

from nucleo import habilitados, profundidad_restante

PALETA = ["#1E2761", "#E8A33D", "#C0392B", "#1D9E75", "#7F77DD",
          "#D85A30", "#378ADD", "#639922", "#D4537E", "#5E5E5E"]


# --------------------------------------------------------------- tablas
def df_cursos(malla, res):
    """Tabla de cursos con su nivel, grados y cuántos cursos desbloquea."""
    ady, pred = malla.ady(), malla.pred()
    return pd.DataFrame({
        "Código": malla.codigos,
        "Curso": [malla.nombres[c] for c in malla.codigos],
        "Ciclo": [malla.ciclos[c] for c in malla.codigos],
        "Semestre mínimo": res["niveles"],
        "Prerrequisitos": [len(pred[i]) for i in range(malla.n)],
        "Habilita directo": [len(ady[i]) for i in range(malla.n)],
        "Desbloquea en total": [res["cierre"][i].bit_count() for i in range(malla.n)],
        "Requiere en total": [sum(1 for k in range(malla.n) if (res["cierre"][k] >> i) & 1)
                              for i in range(malla.n)],
        "En ruta crítica": ["Sí" if i in set(res["cadena"]) else "" for i in range(malla.n)],
    })


def df_redundantes(malla, res):
    pred = malla.pred()
    filas = []
    for a, b in res["redundantes"]:
        via = [malla.codigos[c] for c in pred[b]
               if c != a and (res["cierre"][a] >> c) & 1]
        filas.append({"Prerrequisito": malla.codigos[a],
                      "Curso": malla.codigos[b],
                      "Ya se alcanza por": ", ".join(via) or "—"})
    return pd.DataFrame(filas)


def df_propiedades(props):
    return pd.DataFrame({"Propiedad de R": list(props),
                         "¿Se cumple?": ["Sí" if v else "No" for v in props.values()]})


def resumen_csv(malla, res):
    return pd.DataFrame([{
        "malla": malla.nombre, "cursos": malla.n, "prerrequisitos": res["R"],
        "pares_cierre": res["R_cierre"], "pares_reduccion": res["R_red"],
        "redundantes": len(res["redundantes"]), "cadena": len(res["cadena"]),
        "anticadena": len(res["anticadena"]),
        "ciclos_nominales": max(malla.ciclos.values()),
    }]).to_csv(index=False)


# --------------------------------------------------------------- Hasse en SVG
def posiciones(malla, res):
    """Coordenadas (nivel, fila) de cada curso en el diagrama de Hasse."""
    niv, red, n = res["niveles"], res["reduccion"], malla.n
    por = {}
    for i in range(n):
        por.setdefault(niv[i], []).append(i)
    y = {}
    for L in sorted(por):
        nodos = por[L]
        if L == 1:
            nodos.sort(key=lambda i: malla.codigos[i])
        else:
            def centro(b):
                ps = [y[a] for a in range(n) if (red[a] >> b) & 1 and a in y]
                return sum(ps) / len(ps) if ps else 0.0
            nodos.sort(key=lambda b: (centro(b), malla.codigos[b]))
        for k, v in enumerate(nodos):
            y[v] = k - (len(nodos) - 1) / 2
    return niv, y, por


def svg_hasse(malla, res, resaltar=None, mostrar_redundantes=True,
              ancho_nivel=150, alto_fila=62):
    """Diagrama de Hasse como SVG con tooltips (sin librerías externas).

    `resaltar`: None para la ruta crítica, o un índice de curso para resaltar
    ese curso con lo que requiere y lo que habilita.
    """
    niv, y, por = posiciones(malla, res)
    red, cierre = res["reduccion"], res["cierre"]
    niveles = sorted(por)
    filas = max(len(v) for v in por.values())
    W = (max(niveles) + 1) * ancho_nivel
    H = (filas + 2) * alto_fila
    cx = {i: (niv[i] - 0.5) * ancho_nivel + 60 for i in range(malla.n)}
    cy = {i: H / 2 + y[i] * alto_fila for i in range(malla.n)}

    if resaltar is None:
        cad = res["cadena"]
        destacados = set(cad)
        aristas_fuertes = {(cad[k], cad[k + 1]) for k in range(len(cad) - 1)}
        titulo = f"Ruta crítica: {len(cad)} cursos"
    else:
        antes = {i for i in range(malla.n) if (cierre[i] >> resaltar) & 1}
        despues = {j for j in range(malla.n) if (cierre[resaltar] >> j) & 1}
        destacados = antes | despues | {resaltar}
        aristas_fuertes = {(a, b) for a in range(malla.n) for b in range(malla.n)
                           if (red[a] >> b) & 1 and a in destacados and b in destacados}
        titulo = (f"{malla.codigos[resaltar]}: requiere {len(antes)}, "
                  f"desbloquea {len(despues)}")

    p = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">',
         '<rect width="100%" height="100%" fill="#FBFBFD"/>']
    for L in niveles:
        x = (L - 0.5) * ancho_nivel + 60
        p.append(f'<line x1="{x - ancho_nivel / 2:.0f}" y1="26" '
                 f'x2="{x - ancho_nivel / 2:.0f}" y2="{H}" stroke="#E8E8EF" stroke-width="1"/>')
        p.append(f'<text x="{x:.0f}" y="20" text-anchor="middle" font-size="12" '
                 f'fill="#8A8AA0">Semestre {L}</text>')
    # aristas
    for a in range(malla.n):
        for b in range(malla.n):
            if (red[a] >> b) & 1:
                fuerte = (a, b) in aristas_fuertes
                p.append(f'<path d="M{cx[a]:.0f},{cy[a]:.0f} '
                         f'C{cx[a] + 45:.0f},{cy[a]:.0f} {cx[b] - 45:.0f},{cy[b]:.0f} '
                         f'{cx[b]:.0f},{cy[b]:.0f}" fill="none" '
                         f'stroke="{"#C0392B" if fuerte else "#C9C9D6"}" '
                         f'stroke-width="{3 if fuerte else 1}"/>')
    if mostrar_redundantes:
        for a, b in res["redundantes"]:
            p.append(f'<path d="M{cx[a]:.0f},{cy[a]:.0f} '
                     f'C{cx[a] + 45:.0f},{cy[a]:.0f} {cx[b] - 45:.0f},{cy[b]:.0f} '
                     f'{cx[b]:.0f},{cy[b]:.0f}" fill="none" stroke="#378ADD" '
                     f'stroke-width="1.6" stroke-dasharray="6 4"/>')
    # nodos
    for i in range(malla.n):
        c = malla.codigos[i]
        on = i in destacados
        fill = "#C0392B" if on and resaltar is None else ("#1E2761" if on else "#FFFFFF")
        txt = "#FFFFFF" if on else "#30304A"
        borde = "#C0392B" if on and resaltar is None else "#1E2761"
        w = max(52, 9 * len(c) + 16)
        tip = (f"{c} — {malla.nombres[c]}\nCiclo {malla.ciclos[c]} · "
               f"semestre mínimo {niv[i]}\nDesbloquea {cierre[i].bit_count()} cursos")
        p.append(f'<g><title>{html.escape(tip)}</title>'
                 f'<rect x="{cx[i] - w / 2:.0f}" y="{cy[i] - 15:.0f}" width="{w}" height="30" '
                 f'rx="8" fill="{fill}" stroke="{borde}" stroke-width="1.4"/>'
                 f'<text x="{cx[i]:.0f}" y="{cy[i] + 5:.0f}" text-anchor="middle" '
                 f'font-size="12" font-weight="600" fill="{txt}">{html.escape(c)}</text></g>')
    p.append(f'<text x="14" y="{H - 10}" font-size="13" fill="#1E2761" '
             f'font-weight="600">{html.escape(titulo)}</text>')
    p.append("</svg>")
    return "".join(p), W, H


def envolver_svg(svg, alto):
    """Envuelve el SVG en un contenedor con desplazamiento horizontal."""
    return (f'<div style="overflow:auto;border:1px solid #E6E6EF;border-radius:10px;'
            f'background:#FBFBFD;padding:4px">{svg}</div>')


# --------------------------------------------------------------- Warshall
def svg_matriz(etiquetas, M, nuevos=None, celda=22, maximo=28):
    """Matriz booleana como SVG. `nuevos` marca las celdas añadidas en el paso."""
    idx = list(range(min(len(etiquetas), maximo)))
    n = len(idx)
    L = [etiquetas[i] for i in idx]
    m0 = 62
    W, H = m0 + n * celda + 10, m0 + n * celda + 10
    p = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">']
    for k, i in enumerate(idx):
        p.append(f'<text x="{m0 - 6}" y="{m0 + k * celda + celda * 0.68:.0f}" '
                 f'text-anchor="end" font-size="9" fill="#55556E">{html.escape(L[k])}</text>')
        p.append(f'<text x="{m0 + k * celda + celda / 2:.0f}" y="{m0 - 6}" '
                 f'transform="rotate(-90 {m0 + k * celda + celda / 2:.0f} {m0 - 6})" '
                 f'text-anchor="start" font-size="9" fill="#55556E">{html.escape(L[k])}</text>')
    for a, i in enumerate(idx):
        for b, j in enumerate(idx):
            v = M[i][j]
            nuevo = bool(nuevos and nuevos[i][j] and not v == 0)
            fill = "#E8A33D" if nuevo else ("#1E2761" if v else "#FFFFFF")
            p.append(f'<rect x="{m0 + b * celda}" y="{m0 + a * celda}" '
                     f'width="{celda - 2}" height="{celda - 2}" fill="{fill}" '
                     f'stroke="#E0E0EC" stroke-width="0.6"/>')
    p.append("</svg>")
    return "".join(p)


# --------------------------------------------------------------- simulación
def df_avance(malla, res, aprobados):
    """Tabla de cursos habilitados ahora, ordenada por impacto."""
    hab = habilitados(malla, aprobados)
    prof = profundidad_restante(malla)
    filas = [{"Código": malla.codigos[i], "Curso": malla.nombres[malla.codigos[i]],
              "Ciclo": malla.ciclos[malla.codigos[i]],
              "Desbloquea": res["cierre"][i].bit_count(),
              "Semestres por delante": prof[i]} for i in hab]
    df = pd.DataFrame(filas)
    if not df.empty:
        df = df.sort_values(["Semestres por delante", "Desbloquea"], ascending=False)
    return df.reset_index(drop=True)


# --------------------------------------------------------------- Warshall: selección
def subconjunto_warshall(malla, res, tam, modo="critica"):
    """Elige los cursos del ejemplo de Warshall paso a paso.

    El subconjunto debe contener caminos de longitud dos o más; si no, el cierre
    coincide con la relación y el algoritmo no añade ningún par, de modo que al
    avanzar los pasos no se vería ningún cambio. Con `modo="critica"` se parte de
    la cadena más larga y se completa con cursos relacionados con ella.
    """
    if modo == "ciclo":
        idx = sorted(range(malla.n),
                     key=lambda i: (malla.ciclos[malla.codigos[i]], i))[:tam]
    else:
        cadena = res["cadena"]
        idx = list(cadena[:tam])
        if len(idx) < tam:
            cierre, vistos = res["cierre"], set(idx)
            # cursos comparables con los de la cadena: aportan caminos nuevos
            extra = [j for j in range(malla.n) if j not in vistos
                     and any((cierre[j] >> c) & 1 or (cierre[c] >> j) & 1 for c in idx)]
            extra.sort(key=lambda j: -cierre[j].bit_count())
            idx += extra[:tam - len(idx)]
        if len(idx) < tam:
            idx += [j for j in range(malla.n) if j not in set(idx)][:tam - len(idx)]
    niv = res["niveles"]
    return sorted(idx, key=lambda i: (niv[i], malla.ciclos[malla.codigos[i]], i))


def matriz_subconjunto(malla, idx):
    pos = {v: k for k, v in enumerate(idx)}
    n = len(idx)
    A = [[0] * n for _ in range(n)]
    ady = malla.ady()
    for i in idx:
        for j in ady[i]:
            if j in pos:
                A[pos[i]][pos[j]] = 1
    return A
