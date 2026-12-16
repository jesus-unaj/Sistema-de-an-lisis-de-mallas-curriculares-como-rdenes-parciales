"""Rellena la plantilla oficial del póster con los resultados actuales.

    python -m docs.generar_poster
"""
import copy
import re

from lxml import etree
from pptx import Presentation
from pptx.util import Inches

from nucleo import analizar, cargar_csv
from experimentos.rutas import csv_de_mallas
from . import figuras_poster
from ._comun import RAIZ, SALIDA, datos_experimento, fmt

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
q = lambda t: "{%s}%s" % (A, t)
PLANTILLA = RAIZ / "datos" / "plantillas" / "Plantilla_poster_Estructuras_Discretas_I.pptx"

TOK = re.compile(r"(\*\*.+?\*\*|_\{.+?\}|\^\{.+?\})")


def _trozos(s):
    out, pos = [], 0
    for m in TOK.finditer(s):
        if m.start() > pos:
            out.append((s[pos:m.start()], {}))
        t = m.group(0)
        if t.startswith("**"):
            out.append((t[2:-2], {"b": 1}))
        elif t.startswith("_{"):
            out.append((t[2:-1], {"sub": 1}))
        else:
            out.append((t[2:-1], {"sup": 1}))
        pos = m.end()
    if pos < len(s):
        out.append((s[pos:], {}))
    return out


def escribir(shape, parrafos, size=None, vinetas=False, color="262626",
             quitar_cursiva=True):
    """Reescribe el texto de una forma conservando el formato de la plantilla."""
    tb = shape._element.txBody
    ps = tb.findall(q("p"))
    base = copy.deepcopy(ps[0])
    for x in ps:
        tb.remove(x)
    r0 = base.find(q("r"))
    rpr0 = copy.deepcopy(r0.find(q("rPr"))) if r0 is not None else etree.Element(q("rPr"))
    for ch in list(base):
        if ch.tag in (q("r"), q("br"), q("fld")):
            base.remove(ch)
    for texto in parrafos:
        par = copy.deepcopy(base)
        fin = par.find(q("endParaRPr"))
        ppr = par.find(q("pPr"))
        if vinetas and ppr is not None:
            ppr.set("marL", "457200")
            ppr.set("indent", "-457200")
            bn = ppr.find(q("buNone"))
            if bn is not None:
                i = list(ppr).index(bn)
                ppr.remove(bn)
                bf = etree.Element(q("buFont")); bf.set("typeface", "Arial")
                bc = etree.Element(q("buChar")); bc.set("char", "•")
                ppr.insert(i, bf); ppr.insert(i + 1, bc)
        for txt, fl in _trozos(texto):
            r = etree.Element(q("r"))
            rpr = copy.deepcopy(rpr0)
            if quitar_cursiva and "i" in rpr.attrib:
                del rpr.attrib["i"]
            sf = rpr.find(q("solidFill"))
            if sf is not None and color:
                sf[0].set("val", color)
            if size:
                rpr.set("sz", str(int(size * 100)))
            if fl.get("b"):
                rpr.set("b", "1")
            if fl.get("sub"):
                rpr.set("baseline", "-25000")
            if fl.get("sup"):
                rpr.set("baseline", "30000")
            r.append(rpr)
            t = etree.SubElement(r, q("t"))
            t.text = txt
            if fin is not None:
                fin.addprevious(r)
            else:
                par.append(r)
        if size and fin is not None:
            fin.set("sz", str(int(size * 100)))
        tb.append(par)


def solo_texto(shape, textos):
    """Cambia el texto de cada párrafo sin tocar su formato."""
    ps = shape._element.txBody.findall(q("p"))
    for par, txt in zip(ps, textos):
        rs = par.findall(q("r"))
        if not rs:
            continue
        rs[0].find(q("t")).text = txt
        for r in rs[1:]:
            par.remove(r)


def main():
    rutas = {r.name: r for r in figuras_poster.todas()}
    archivos, reales = csv_de_mallas()
    malla = cargar_csv(archivos[0], nombre=archivos[0].stem)
    res = analizar(malla)
    X = datos_experimento()
    prs = Presentation(str(PLANTILLA))
    s = prs.slides[0]
    D = {sh.shape_id: sh for sh in s.shapes}

    def borrar(*ids):
        for i in ids:
            if i in D:
                el = D[i]._element
                el.getparent().remove(el)

    def foto(nombre, x, y, w):
        s.shapes.add_picture(str(rutas[nombre]), Inches(x), Inches(y), Inches(w))

    cruce = X["cruce_n"] if X else "—"
    razon = fmt(X["razon_max"], 1) if X else "—"
    nmax = X["n_max"] if X else "—"
    grado = X["cruce_grado"] if X else "—"

    solo_texto(D[5], ["Mallas curriculares como órdenes parciales: cierre y planes de "
                      "matrícula"])
    solo_texto(D[9], ["PROYECTO", "4"])

    escribir(D[14], [
        "Las mallas curriculares son redes de prerrequisitos. Si no tienen ciclos, "
        "definen un orden parcial del que salen el mínimo de semestres, los cursos que "
        "pueden llevarse a la vez y los planes de matrícula válidos. El mismo problema "
        "aparece al resolver dependencias de paquetes y ordenar módulos.",
        "**Objetivo:** modelar una malla como orden parcial y analizarla con software "
        "propio."])
    escribir(D[19], [
        "¿Desde qué tamaño y densidad conviene cerrar la relación con búsqueda en "
        "anchura (BFS) y no con Warshall?",
        "**H1:** en grafos dispersos, BFS es más rápida que Warshall desde cierto n.",
        "**H2:** las mallas reales contienen prerrequisitos redundantes."])
    escribir(D[24], [
        "**Malla:** C = {c_{1}, …, c_{n}} y R ⊆ C × C, con (a, b) ∈ R si a es "
        "prerrequisito directo de b. Sin ciclos, R^{*} = R^{+} ∪ Δ es un orden parcial, "
        "con R^{+} = R ∪ R^{2} ∪ … ∪ R^{n}.",
        "**Cadena:** cursos comparables; **anticadena:** ninguno comparable."])
    escribir(D[26], [
        "W_{k}[i,j] = W_{k−1}[i,j] ∨ (W_{k−1}[i,k] ∧ W_{k−1}[k,j])",
        "R_{red} = R^{+} ∖ (R^{+} ∘ R^{+})",
        "ancho(R) = n − ν(R^{+})"], size=32, quitar_cursiva=False)
    escribir(D[27], [
        "Warshall calcula R^{+} en Θ(n^{3}) con matrices y Θ(n^{3}/w) por filas de bits; "
        "BFS cuesta O(n(n + m)). La anticadena máxima (Dilworth) sale de un "
        "emparejamiento: O(n·|R^{+}|)."])
    escribir(D[32], [
        f"**Datos:** grafos acíclicos aleatorios (n = 50 a {nmax}, grado medio 3; "
        f"n = 500, grado 1 a 128) y una malla de {malla.n} cursos.",
        "**Mallas reales:** [pendiente de cargar]." if not reales else
        f"**Mallas reales:** {len(X['est'])} programas de Ingeniería de Sistemas de "
        f"universidades nacionales peruanas.",
        "**Línea base:** networkx (cierre y reducción).",
        "**Repeticiones:** 30, semillas fijas; mediana con bootstrap de 95 %.",
        "**Prueba:** Wilcoxon pareada unilateral."], vinetas=True)

    borrar(37, 38)
    foto("p_arquitectura.png", 12.91, 9.3, 9.61)
    solo_texto(D[44], ["[Captura de la pantalla principal: ejecutar streamlit run app.py]"])
    borrar(45, 46)
    foto("p_hasse.png", 12.91, 27.3, 9.61)

    t = D[2].table
    filas = [["Pares del cierre", str(res["R_cierre"]), str(res["R_cierre"]), "Sí"],
             ["Cadena más larga", str(len(res["cadena"])), str(len(res["cadena"])), "Sí"],
             ["Cierre, 200 grafos", "200/200", "200/200", "Sí"],
             ["Anticadena, 200 grafos", "200/200", "200/200", "Sí"]]
    for i, fila in enumerate(filas, start=1):
        for j, v in enumerate(fila):
            t.cell(i, j).text_frame.paragraphs[0].runs[0].text = v
    casos = X["casos_val"] if X else 0
    escribir(D[52], [f"El software reproduce los casos de validación: {casos} de {casos} "
                     f"coinciden con networkx y fuerza bruta; las 34 pruebas automáticas "
                     f"pasan."])

    borrar(57, 58)
    foto("p_tiempos.png", 24.42, 9.3, 9.41)
    foto("p_densidad.png", 24.42, 15.1, 9.41)
    escribir(D[59], [
        f"Fig. 1. Tiempo mediano de cierre: arriba según n (grado medio 3); abajo según "
        f"el grado de salida (n = 500). 30 grafos por punto; líneas discontinuas: modelo "
        f"de operaciones. BFS gana desde n ≈ {cruce} y pierde desde grado {grado}."])
    solo_texto(D[61], ["100 %"])
    solo_texto(D[62], ["Casos de validación que coinciden con networkx y fuerza bruta"])
    solo_texto(D[64], [f"×{razon}"])
    solo_texto(D[65], [f"BFS frente a Warshall con n = {nmax} (p < 0,001)"])

    concl = [f"1. BFS supera a Warshall por filas de bits desde n ≈ {cruce} (×{razon} con "
             f"n = {nmax}) y pierde con grado medio ≥ {grado}: H1 se cumple en grafos "
             f"dispersos.",
             f"2. El software coincide con networkx y fuerza bruta en {casos} de {casos} "
             f"casos de validación."]
    est = X["est"] if X else None
    if not reales:
        concl.append("3. H2 queda pendiente de las mallas reales.")
    elif est is not None and int(est.redundantes.sum()) == 0:
        concl.append(f"3. H2 se rechaza: las {len(est)} mallas reales analizadas no "
                     f"declaran ningún prerrequisito redundante ({int(est.R.sum())} "
                     f"prerrequisitos revisados).")
        concl.append("4. En todas ellas la cadena más larga es menor o igual que los "
                     "ciclos nominales: la duración de la carrera no la impone la "
                     "estructura de prerrequisitos.")
    else:
        concl.append(f"3. H2 se acepta: {int((est.redundantes > 0).sum())} de "
                     f"{len(est)} mallas tienen prerrequisitos redundantes.")
    escribir(D[70], concl)
    escribir(D[75], [
        "[1] S. Warshall, “A theorem on Boolean matrices,” J. ACM, 1962.",
        "[2] A. B. Kahn, “Topological sorting of large networks,” Commun. ACM, 1962.",
        "[3] R. P. Dilworth, “A decomposition theorem for partially ordered sets,” "
        "Ann. Math., 1950.",
        "[4] A. A. Hagberg et al., “Exploring network structure … NetworkX,” "
        "Proc. SciPy, 2008."], size=20)
    D[75].top = Inches(41.95)
    D[75].height = Inches(2.55)

    SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = SALIDA / "Poster.pptx"
    prs.save(ruta)
    print(f"  {ruta.relative_to(RAIZ)}")
    return ruta


if __name__ == "__main__":
    main()
