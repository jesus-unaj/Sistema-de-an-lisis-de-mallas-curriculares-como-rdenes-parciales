"""Utilidades compartidas por los generadores de documentos (python-docx)."""
import re
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent.parent
RES = RAIZ / "resultados"
FIG = RAIZ / "figuras"
SALIDA = RAIZ / "docs" / "salida"

AZUL = RGBColor(0x1E, 0x27, 0x61)
ROJO = RGBColor(0xC0, 0x00, 0x00)
GRIS = RGBColor(0x55, 0x55, 0x55)
FUENTE = "Arial"

TOK = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\}|\[\[.+?\]\])")


def csv(nombre):
    """Lee un CSV de resultados/ o devuelve None si aún no existe."""
    p = RES / nombre
    return pd.read_csv(p) if p.exists() else None


def doc_nuevo(margen=2.5):
    d = Document()
    for s in d.sections:
        s.top_margin = s.bottom_margin = Cm(margen)
        s.left_margin = Cm(margen + 0.5)
        s.right_margin = Cm(margen)
    n = d.styles["Normal"]
    n.font.name = FUENTE
    n.font.size = Pt(11)
    n.paragraph_format.space_after = Pt(6)
    n.paragraph_format.line_spacing = 1.15
    for nivel, tam in ((1, 16), (2, 13), (3, 12)):
        e = d.styles[f"Heading {nivel}"]
        e.font.name = FUENTE
        e.font.size = Pt(tam)
        e.font.bold = True
        e.font.color.rgb = AZUL
        e.paragraph_format.space_before = Pt(14 if nivel == 1 else 10)
        e.paragraph_format.space_after = Pt(6)
    return d


def _runs(par, texto, size=None, color=None, italic=False, bold=False):
    """Escribe texto con marcas **negrita**, *cursiva*, _{sub}, ^{sup}, [[rojo]]."""
    pos = 0
    for m in TOK.finditer(texto):
        if m.start() > pos:
            r = par.add_run(texto[pos:m.start()])
            _fmt(r, size, color, italic, bold)
        t = m.group(0)
        if t.startswith("**"):
            r = par.add_run(t[2:-2]); _fmt(r, size, color, italic, True)
        elif t.startswith("[["):
            r = par.add_run(t)       # conserva [[ ]] para poder buscarlos en Word
            _fmt(r, size, ROJO, True, bold)
        elif t.startswith("_{"):
            r = par.add_run(t[2:-1]); _fmt(r, size, color, italic, bold); r.font.subscript = True
        elif t.startswith("^{"):
            r = par.add_run(t[2:-1]); _fmt(r, size, color, italic, bold); r.font.superscript = True
        else:
            r = par.add_run(t[1:-1]); _fmt(r, size, color, True, bold)
        pos = m.end()
    if pos < len(texto):
        r = par.add_run(texto[pos:])
        _fmt(r, size, color, italic, bold)
    return par


def _fmt(run, size, color, italic, bold):
    run.font.name = FUENTE
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    run.italic = italic
    run.bold = bold


def p(doc, texto="", size=None, color=None, italic=False, bold=False,
      align=None, space=None, sangria=True):
    par = doc.add_paragraph()
    par.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    if sangria and align is None:
        par.paragraph_format.first_line_indent = Cm(0.75)
    if space is not None:
        par.paragraph_format.space_after = Pt(space)
    return _runs(par, texto, size, color, italic, bold)


def h(doc, texto, nivel=1, salto=False):
    if salto:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    return doc.add_heading(texto, level=nivel)


def bullet(doc, texto, nivel=0):
    par = doc.add_paragraph(style="List Bullet" if nivel == 0 else "List Bullet 2")
    par.paragraph_format.space_after = Pt(3)
    return _runs(par, texto, None, None, False, False)


_CONT = {"n": 0}


def numerada(doc, texto=None, reiniciar=False):
    """Lista numerada con el número escrito a mano (python-docx continúa la
    numeración entre listas, lo que confundiría al lector)."""
    if reiniciar:
        _CONT["n"] = 0
    _CONT["n"] += 1
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.space_after = Pt(3)
    par.paragraph_format.left_indent = Cm(0.9)
    par.paragraph_format.first_line_indent = Cm(-0.9)
    return _runs(par, f"{_CONT['n']}. {texto}", None, None, False, False)


def codigo(doc, lineas):
    for ln in lineas:
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.left_indent = Cm(1)
        r = par.add_run(ln)
        r.font.name = "Consolas"
        r.font.size = Pt(9.5)


def formula(doc, texto):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.space_after = Pt(6)
    return _runs(par, texto, 12, None, True, False)


def leyenda(doc, texto, antes=False):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(10 if not antes else 4)
    return _runs(par, texto, 9, GRIS, False, False)


def _sombrear(celda, hexcolor):
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:fill"), hexcolor)
    celda._tc.get_or_add_tcPr().append(el)


_ORDEN_TBLPR = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
                "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd",
                "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]


def _insertar_ordenado(tblPr, el):
    """Inserta un elemento en tblPr respetando el orden que exige el esquema."""
    tag = el.tag.split("}")[1]
    pos = _ORDEN_TBLPR.index(tag)
    for hijo in tblPr:
        t = hijo.tag.split("}")[1]
        if t in _ORDEN_TBLPR and _ORDEN_TBLPR.index(t) > pos:
            hijo.addprevious(el)
            return
    tblPr.append(el)


def tabla(doc, encabezados, filas, anchos=None, size=9.5):
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for i, e in enumerate(encabezados):
        c = t.rows[0].cells[i]
        c.text = ""
        _runs(c.paragraphs[0], str(e), size, None, False, True)
        _sombrear(c, "DDEBF7")
    for fila in filas:
        celdas = t.add_row().cells
        for i, v in enumerate(fila):
            celdas[i].text = ""
            _runs(celdas[i].paragraphs[0], str(v), size, None, False, False)
    if anchos:
        t.autofit = False
        t.allow_autofit = False
        tblPr = t._tbl.tblPr
        ancho_total = OxmlElement("w:tblW")
        ancho_total.set(qn("w:w"), str(int(sum(anchos) * 567)))
        ancho_total.set(qn("w:type"), "dxa")
        _insertar_ordenado(tblPr, ancho_total)
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        _insertar_ordenado(tblPr, layout)
        rejilla = t._tbl.find(qn("w:tblGrid"))
        if rejilla is not None:
            for col, a in zip(rejilla.findall(qn("w:gridCol")), anchos):
                col.set(qn("w:w"), str(int(a * 567)))
        for fila in t.rows:
            for i, a in enumerate(anchos):
                fila.cells[i].width = Cm(a)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def tabla_df(doc, df, size=9, maxfilas=None, redondeo=3):
    d = df if maxfilas is None else df.head(maxfilas)
    d = d.round(redondeo) if redondeo is not None else d
    return tabla(doc, list(d.columns), d.astype(str).values.tolist(), size=size)


def figura(doc, nombre, ancho=15.5):
    ruta = FIG / nombre
    if not ruta.exists():
        p(doc, f"[[Falta la figura {nombre}: ejecuta python -m experimentos.run_todo]]")
        return False
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(str(ruta), width=Cm(ancho))
    return True


def indice(doc, titulo, campo):
    """Inserta un campo de índice que Word rellena al actualizar (F9)."""
    h(doc, titulo, 1)
    p(doc, "*Para ver el contenido, abra el documento en Word y actualice el campo "
           "(clic derecho sobre esta línea → Actualizar campos, o Ctrl+E, F9).*",
      size=9, color=GRIS, sangria=False)
    par = doc.add_paragraph()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), campo)
    sub = OxmlElement("w:r")
    txt = OxmlElement("w:t")
    txt.text = "Actualice este campo en Word."
    sub.append(txt)
    fld.append(sub)
    par._p.append(fld)


def guardar(doc, nombre):
    SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = SALIDA / nombre
    doc.save(ruta)
    print(f"  {ruta.relative_to(RAIZ)}")
    return ruta


# ----------------------------------------------------- datos de los resultados
NOMBRES_EST = {"malla": "Malla", "n": "Cursos", "R": "|R|", "R_cierre": "|R⁺|",
               "R_red": "|R_red|", "redundantes": "Redund.", "cadena": "Cadena",
               "ancho": "Anticadena", "ciclos_nominales": "Ciclos"}


def tabla_mallas(est):
    """Tabla de estructura con encabezados legibles."""
    cols = [c for c in NOMBRES_EST if c in est.columns]
    d = est[cols].rename(columns=NOMBRES_EST).copy()
    d["Malla"] = d["Malla"].map(lambda s: str(s).replace("_", " "))
    return d


def datos_experimento():
    """Cifras clave de resultados/, o None si aún no se han generado."""
    n = csv("tabla_barrido_n.csv")
    d = csv("tabla_barrido_densidad.csv")
    e = csv("exponentes_loglog.csv")
    a = csv("ajuste_modelo.csv")
    v = csv("validacion.csv")
    est = csv("estructura_mallas.csv")
    o = csv("ordenes_vs_eliminados.csv")
    if n is None:
        return None
    cruce = n[n.razon_W_sobre_BFS > 1].n.min() if (n.razon_W_sobre_BFS > 1).any() else None
    sub = d[d.razon_W_sobre_BFS < 1]
    cruce_d = sub.grado_salida.min() if len(sub) else None
    ult = n.iloc[-1]
    return {
        "n": n, "d": d, "exp": e, "ajuste": a, "val": v, "est": est, "ord": o,
        "cruce_n": cruce, "cruce_grado": cruce_d,
        "n_max": int(ult.n), "razon_max": float(ult.razon_W_sobre_BFS),
        "t_w_max": float(ult.mediana_warshall_ms), "t_b_max": float(ult.mediana_bfs_ms),
        "casos_val": len(v) if v is not None else 0,
        "casos_ok": int(v.coincide.sum()) if v is not None else 0,
        "reales": bool(est.datos_reales.iloc[0]) if est is not None and
                  "datos_reales" in est and len(est) else False,
    }


def fmt_ic(texto):
    """Convierte '(0.0, 0.0151)' en 'del 0,00 % al 1,52 %'."""
    try:
        lo, hi = [float(v) for v in str(texto).strip("()").split(",")]
    except (ValueError, TypeError):
        return str(texto)
    return f"del {fmt(lo * 100)} % al {fmt(hi * 100)} %"


def fmt(x, dec=2):
    return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
