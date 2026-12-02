# -*- coding: utf-8 -*-
"""Genera los packs vendibles de Diabetes e Hipertensión con el diseño del plan principal."""

import math
import os
import sys

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colectar  # noqa: E402

D = colectar.datos
REC = {r["id"]: r for r in D["recetas"]}
TOMAS = ["desayuno", "colacion", "almuerzo", "merienda", "cena"]
NOMBRES = {"desayuno": "Desayuno", "colacion": "Colación", "almuerzo": "Almuerzo",
           "merienda": "Merienda", "cena": "Cena"}
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

VERDE = RGBColor(0x2B, 0x4D, 0x38)
VERDE2 = RGBColor(0x3D, 0x6B, 0x50)
TERRA = RGBColor(0xBD, 0x62, 0x39)
GRIS = RGBColor(0x6D, 0x6A, 0x5E)
NEGRO = RGBColor(0x2B, 0x2A, 0x24)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
AMARILLO = RGBColor(0xF3, 0xC8, 0x77)

CREMA = "FAF6EE"
ARENA = "F0E6D6"
VERDE_CLARO = "E7EFE4"
TERRA_CLARO = "F7E4D8"

DIABETES_MENU = [
    ("des_yogur_fruta", "col_citrico_almendras", "p_pollo_plancha", "mer_budin_banana", "v_salpicon_pollo"),
    ("des_huevo_tomate", "col_huevo_zanahoria", "p_esparragos_huevo", "mer_palta", "tortilla_papa_horno"),
    ("des_yogur_fruta", "col_fruta_nueces", "pollo_relleno_quinoa", "mer_budin_banana", "v_tartar_tomate_palta"),
    ("des_huevo_tomate", "col_queso_pera", "v_merluza_limon_papa", "mer_palta", "v_salpicon_pollo"),
    ("des_yogur_fruta", "col_citrico_almendras", "v_wrap_pollo", "mer_budin_banana", "v_ensalada_lentejas"),
    ("des_huevo_tomate", "col_huevo_zanahoria", "pollo_horno_batata", "mer_palta", "v_ensalada_papa_huevo"),
    ("des_yogur_fruta", "col_fruta_nueces", "v_ensalada_pollo_quinoa", "mer_budin_banana", "merluza_pure_calabaza"),
]

HIPERTENSION_MENU = [
    ("des_yogur_fruta", "col_citrico_almendras", "v_ensalada_pollo_quinoa", "mer_budin_banana", "arroz_pollo_wok"),
    ("des_avena", "col_fruta_nueces", "carne_salteada_fideos", "v_ensalada_frutas", "v_salpicon_pollo"),
    ("des_licuado", "col_yogur_avena", "guiso_garbanzos", "mer_yogur_avena", "merluza_pure_calabaza"),
    ("des_yogur_fruta", "col_huevo_zanahoria", "p_pollo_plancha", "mer_budin_banana", "v_ensalada_papa_huevo"),
    ("des_avena", "col_citrico_almendras", "pollo_horno_batata", "v_ensalada_frutas", "v_ensalada_lentejas"),
    ("des_licuado", "col_fruta_nueces", "v_merluza_limon_papa", "mer_yogur_avena", "salteado_pollo_arroz"),
    ("des_yogur_fruta", "col_yogur_avena", "pollo_relleno_quinoa", "mer_budin_banana", "sopa_calabaza"),
]


def sodio_sin_sal(r):
    n = r["nutricion"]["sodio"]
    if r["tipo"] in ("almuerzo", "cena") and not any(i["n"] == "sal" for i in r["ingredientes"]):
        return max(0, n - 200)
    return n


def totales(menu):
    filas = []
    for dia, ids in zip(DIAS, menu):
        acc = dict(kcal=0, prot=0, carb=0, sodio=0, calcio=0)
        for rid in ids:
            n = REC[rid]["nutricion"]
            acc["kcal"] += n["kcal"]
            acc["prot"] += n["prot"]
            acc["carb"] += n["carb"]
            acc["calcio"] += n["calcio"]
            acc["sodio"] += sodio_sin_sal(REC[rid])
        filas.append((dia, acc))
    return filas


# ----------------------------------------------------------------- utilidades
def sombrear(celda, hex_color):
    tcPr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def bordes_tabla(tabla, color="D8CDBB", sz="4"):
    tblPr = tabla._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for borde in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{borde}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def sin_bordes(tabla):
    tblPr = tabla._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for borde in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{borde}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def ancho_columnas(tabla, anchos):
    tabla.autofit = False
    tabla.allow_autofit = False
    for i, w in enumerate(anchos):
        for c in tabla.columns[i].cells:
            c.width = Cm(w)


def celda_texto(celda, texto, bold=False, size=9, color=NEGRO, align=None, italic=False):
    celda.text = ""
    p = celda.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    if align:
        p.alignment = align
    r = p.add_run(texto)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    r.font.color.rgb = color
    celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def filas_sin_cortar(tabla):
    for fila in tabla.rows:
        fila._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def mantener_tabla_junta(tabla):
    for i, fila in enumerate(tabla.rows):
        fila._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if i < len(tabla.rows) - 1:
            for cell in fila.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True


def parrafo(texto="", size=10.5, color=NEGRO, bold=False, italic=False,
            espacio_despues=4, espacio_antes=0, align=None, sangria=0, francesa=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(espacio_despues)
    pf.space_before = Pt(espacio_antes)
    pf.line_spacing = 1.12
    if align:
        p.alignment = align
    if sangria:
        pf.left_indent = Cm(sangria)
    if francesa:
        pf.first_line_indent = Cm(-francesa)
    if texto:
        r = p.add_run(texto)
        r.bold = bold
        r.italic = italic
        r.font.size = Pt(size)
        r.font.color.rgb = color
    return p


def h1(texto, salto=True):
    if salto:
        doc.add_page_break()
    p = doc.add_heading(texto, level=1)
    for r in p.runs:
        r.font.color.rgb = VERDE
        r.font.size = Pt(21)
        r.font.name = "Calibri"
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), "BD6239")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def h2(texto):
    p = doc.add_heading(texto, level=2)
    for r in p.runs:
        r.font.color.rgb = VERDE2
        r.font.size = Pt(14)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    return p


def h3(texto):
    p = doc.add_heading(texto, level=3)
    for r in p.runs:
        r.font.color.rgb = TERRA
        r.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    return p


def banda(texto):
    esp = doc.add_paragraph()
    esp.paragraph_format.space_before = Pt(0)
    esp.paragraph_format.space_after = Pt(0)
    esp.paragraph_format.line_spacing = 1
    r0 = esp.add_run(" ")
    r0.font.size = Pt(5)
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    sin_bordes(t)
    c = t.cell(0, 0)
    sombrear(c, VERDE_CLARO)
    c.text = ""
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(texto.upper())
    r.bold = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = VERDE
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def paso(n, texto):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.65)
    pf.first_line_indent = Cm(-0.65)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.1
    r = p.add_run(f"{n}.  ")
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = TERRA
    r2 = p.add_run(texto)
    r2.font.size = Pt(10)
    r2.font.color.rgb = NEGRO


def vineta(texto, size=10):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.55)
    pf.first_line_indent = Cm(-0.45)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.1
    r = p.add_run("•  ")
    r.font.size = Pt(size)
    r.font.color.rgb = TERRA
    r2 = p.add_run(texto)
    r2.font.size = Pt(size)
    r2.font.color.rgb = NEGRO


def campo(p, instr):
    r = p.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "1"
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    r._r.append(fld1)
    r._r.append(it)
    r._r.append(fld2)
    r._r.append(t)
    r._r.append(fld3)


def fmt_g(q):
    if q >= 1000:
        v = round(q / 100) / 10
        return f"{v:.1f}".replace(".", ",").replace(",0", "") + " kg"
    if q >= 1:
        return f"{round(q)} g"
    return f"{q:.1f}".replace(".", ",") + " g"


def caja(texto, fill=CREMA, borde="E2D8C8", icono=None, color=VERDE):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordes_tabla(t, borde, "6")
    c = t.cell(0, 0)
    sombrear(c, fill)
    c.width = Cm(17.2)
    c.text = ""
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.12
    if icono:
        r = p.add_run(icono + "  ")
        r.font.size = Pt(10)
    r = p.add_run(texto)
    r.font.size = Pt(9.5)
    r.font.color.rgb = NEGRO
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def encabezado_pie(nombre_pack):
    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hdr.add_run(f"{nombre_pack}  ·  Viandas Mayores")
    r.font.size = Pt(7.5)
    r.font.color.rgb = GRIS
    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = ftr.add_run("Página ")
    r.font.size = Pt(8)
    r.font.color.rgb = GRIS
    campo(ftr, "PAGE")
    r = ftr.add_run(" de ")
    r.font.size = Pt(8)
    r.font.color.rgb = GRIS
    campo(ftr, "NUMPAGES")
    for run in ftr.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = GRIS


def nuevo_documento(nombre_pack):
    global doc, sec
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(1.9)
    sec.left_margin = Cm(1.9)
    sec.right_margin = Cm(1.9)
    sec.header_distance = Cm(1.0)
    sec.footer_distance = Cm(1.0)
    est = doc.styles["Normal"]
    est.font.name = "Calibri"
    est.font.size = Pt(10.5)
    est.font.color.rgb = NEGRO
    est.paragraph_format.space_after = Pt(4)
    est.paragraph_format.line_spacing = 1.12
    for nombre in ("Heading 1", "Heading 2", "Heading 3"):
        st = doc.styles[nombre]
        st.font.name = "Calibri"
        st.font.bold = True
    encabezado_pie(nombre_pack)
    return doc


def portada(kicker, titulo, subtitulo, datos, pie):
    for _ in range(6):
        doc.add_paragraph()
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    sin_bordes(t)
    c = t.cell(0, 0)
    sombrear(c, "2B4D38")
    c.width = Cm(17.2)
    c.text = ""
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(26)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(kicker)
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = AMARILLO

    p2 = c.add_paragraph()
    p2.paragraph_format.space_before = Pt(4)
    p2.paragraph_format.space_after = Pt(6)
    r = p2.add_run(titulo)
    r.font.size = Pt(34)
    r.font.bold = True
    r.font.color.rgb = BLANCO

    p3 = c.add_paragraph()
    p3.paragraph_format.space_after = Pt(24)
    r = p3.add_run(subtitulo)
    r.font.size = Pt(12)
    r.font.color.rgb = RGBColor(0xDB, 0xE5, 0xD3)

    doc.add_paragraph()
    parrafo(pie, size=11, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER, espacio_despues=18)

    t = doc.add_table(rows=len(datos), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordes_tabla(t, "E2D8C8", "6")
    ancho_columnas(t, [5.2, 11.6])
    for i, (k, v) in enumerate(datos):
        celda_texto(t.cell(i, 0), k, bold=True, size=8.5, color=VERDE)
        sombrear(t.cell(i, 0), CREMA)
        celda_texto(t.cell(i, 1), v, size=9)
    filas_sin_cortar(t)


def tabla_resumen(filas, cabecera, anchos):
    t = doc.add_table(rows=1, cols=len(cabecera))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordes_tabla(t)
    for i, h in enumerate(cabecera):
        celda_texto(t.cell(0, i), h, bold=True, size=8.5, color=BLANCO)
        sombrear(t.cell(0, i), "3D6B50")
    for fila in filas:
        f = t.add_row()
        for i, v in enumerate(fila):
            celda_texto(f.cells[i], str(v), size=9)
    ancho_columnas(t, anchos)
    filas_sin_cortar(t)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def ficha(r, criterio):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    rr = p.add_run(r["nombre"])
    rr.bold = True
    rr.font.size = Pt(17)
    rr.font.color.rgb = VERDE

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    rr = p.add_run(f"{NOMBRES.get(r['tipo'], r['tipo'])}  ·  {r['tiempo']} min  ·  "
                   f"{r['dificultad']}  ·  {'Apta para vianda' if r['apto_vianda'] else 'Para servir'}")
    rr.font.size = Pt(8.5)
    rr.italic = True
    rr.font.color.rgb = GRIS

    banda("Ingredientes")
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordes_tabla(t)
    celda_texto(t.cell(0, 0), "Ingrediente", bold=True, size=8.5, color=BLANCO)
    celda_texto(t.cell(0, 1), "Cantidad", bold=True, size=8.5, color=BLANCO)
    sombrear(t.cell(0, 0), "3D6B50")
    sombrear(t.cell(0, 1), "3D6B50")
    for ing in r["ingredientes"]:
        cant = ing["t"]
        extra = []
        if ing.get("taza"):
            extra.append(f"{ing['taza']} taza")
        if ing.get("oz"):
            extra.append(f"{ing['oz']} oz".replace(".", ","))
        if extra:
            cant += " (" + ", ".join(extra) + ")"
        f = t.add_row()
        celda_texto(f.cells[0], ing["n"].capitalize(), size=9)
        celda_texto(f.cells[1], cant, size=9)
    ancho_columnas(t, [9.0, 8.2])
    mantener_tabla_junta(t)

    banda("Preparación")
    for idx, p_ in enumerate(r["pasos"], 1):
        paso(idx, p_)

    if r.get("tips"):
        banda("Consejos")
        for t_ in r["tips"]:
            vineta(t_, size=9.5)

    n = r["nutricion"]
    num = lambda v: f"{v}".replace(".", ",")
    if criterio == "carb":
        texto = (f"Por porción: {n['kcal']} kcal · {num(n['carb'])} g de carbohidratos "
                 f"({num(round(n['carb'] / 15, 1))} raciones) · {num(n['prot'])} g de proteína · "
                 f"{n['sodio']} mg de sodio · {n['calcio']} mg de calcio.")
    else:
        texto = (f"Por porción: {n['kcal']} kcal · {sodio_sin_sal(r)} mg de sodio · "
                 f"{num(n['prot'])} g de proteína · {num(n['carb'])} g de carbohidratos · "
                 f"{n['calcio']} mg de calcio.")
    caja(texto, fill=VERDE_CLARO, borde="D5E2D2", icono=None)


def lista_compras(menu_ids):
    mapa = {}
    for ids in menu_ids:
        for rid in ids:
            for ing in REC[rid]["ingredientes"]:
                if ing["n"] == "infusion":
                    continue
                clave = (ing["n"].lower(), ing["cat"])
                if clave in mapa:
                    mapa[clave]["g"] += ing["q"]
                else:
                    mapa[clave] = dict(nombre=ing["n"], cat=ing["cat"], g=ing["q"],
                                       u=(ing["n"] == "huevo"))
    orden = ["verduleria", "carniceria", "lacteos", "panaderia", "almacen", "otros"]
    res = []
    for k in orden:
        res.extend(sorted([v for v in mapa.values() if v["cat"] == k], key=lambda x: x["nombre"]))
    return res


def bloque_compras(menu_ids):
    grupos = {}
    for it in lista_compras(menu_ids):
        grupos.setdefault(it["cat"], []).append(it)
    for cat in ["verduleria", "carniceria", "lacteos", "panaderia", "almacen", "otros"]:
        if cat not in grupos:
            continue
        banda(D["cats"][cat])
        t = doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        bordes_tabla(t)
        celda_texto(t.cell(0, 0), "Producto", bold=True, size=8.5, color=BLANCO)
        celda_texto(t.cell(0, 1), "Cantidad", bold=True, size=8.5, color=BLANCO)
        sombrear(t.cell(0, 0), "3D6B50")
        sombrear(t.cell(0, 1), "3D6B50")
        for it in grupos[cat]:
            cant = (f"{math.ceil(it['g']/50)} unidades" if it["u"] else fmt_g(it["g"]))
            f = t.add_row()
            celda_texto(f.cells[0], it["nombre"], size=9)
            celda_texto(f.cells[1], cant, size=9)
        ancho_columnas(t, [11.2, 6.0])
        filas_sin_cortar(t)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------------------------------------------------------------------
# PACK DIABETES
# ---------------------------------------------------------------------------
def pack_diabetes():
    nuevo_documento("Pack Diabetes")
    ids_unicos = []
    for ids in DIABETES_MENU:
        for rid in ids:
            if rid not in ids_unicos:
                ids_unicos.append(rid)
    tot = totales(DIABETES_MENU)
    prom_carb = sum(a["carb"] for _, a in tot) / 7
    prom_prot = sum(a["prot"] for _, a in tot) / 7

    portada(
        "PACK DIABETES  ·  VIANDAS MAYORES",
        "Comer rico,\ncontar fácil",
        "Siete días de menú con carbohidratos controlados,\nrecetas y lista de compras.",
        [
            ("Para quién", "Personas con diabetes tipo 2 y quienes cocinan para ellas."),
            ("Cobertura diaria", f"{prom_carb:.0f} g de carbohidratos ({prom_carb/15:.0f} raciones) · "
                                 f"{prom_prot:.0f} g de proteína"),
            ("Qué incluye", f"Menú de 7 días, {len(ids_unicos)} recetas, lista de compras y guía de conteo."),
        ],
        "Una guía práctica para comer casero sin adivinar las porciones.")

    h1("Para quién es este pack")
    parrafo("Para la persona con diabetes tipo 2 que quiere comer casero sin adivinar cuántos "
            "carbohidratos tiene el plato. También para quien cocina para ella: el menú ya está "
            "calculado y cada receta indica sus raciones.")
    parrafo("No es un tratamiento ni reemplaza la indicación médica. Es una forma ordenada de "
            "poner en el plato lo que el equipo de salud ya indicó.", size=10, italic=True, color=GRIS)

    h2("Qué vas a encontrar")
    for item in [
        "Un menú de siete días con el total de carbohidratos de cada jornada.",
        f"{len(ids_unicos)} recetas con raciones de 15 g por porción.",
        "Tabla de intercambios para cambiar un alimento por otro.",
        "Lista de compras semanal, ordenada por rubro.",
        "Consejos para controlar la glucemia sin saltear comidas.",
    ]:
        vineta(item)
    caja("Este pack es una guía educativa y no reemplaza la consulta médica ni la indicación de un "
         "nutricionista. Si hay diabetes, ajustá las porciones y la medicación con tu equipo de salud.",
         fill=TERRA_CLARO, borde="EBCDBB", icono=None)

    h2("Cómo usar este pack")
    paso(1, "Mirá el menú de siete días y marcá los platos que te gustan o que ya sabés cocinar.")
    paso(2, "Hacé la lista de compras una vez por semana: está al final, ordenada por rubro.")
    paso(3, "Cociná dos o tres preparaciones y envasá en porciones individuales.")
    paso(4, "Anotá la glucemia antes y después de los platos nuevos, y compartila con tu médico.")

    h1("Cómo contar carbohidratos")
    h2("La regla de los 15 g")
    parrafo("Una ración de carbohidratos equivale a 15 g. La mayoría de las personas necesitan "
            "entre 3 y 5 raciones por comida principal, según la indicación médica. Este menú "
            f"promedia {prom_carb/15:.0f} raciones por día, repartidas en las cinco tomas.")
    h2("Tabla de intercambios")
    tabla_resumen([(a, b, c) for a, b, c in D["diabetes"]["intercambios"]],
                  ["Porción", "Equivale a", "Carbohidratos"], [3.2, 10.8, 3.2])
    h2("Reglas que hacen la diferencia")
    for p_ in D["diabetes"]["puntos"]:
        vineta(p_)

    h1("Menú de 7 días")
    parrafo("Cada día suma entre 10 y 13 raciones. Las cantidades son para una persona.",
            size=10, italic=True, color=GRIS)
    tabla_resumen(
        [[d, f"{a['carb']:.0f} g", f"{a['carb']/15:.1f}".replace(".", ","),
          f"{a['prot']:.0f} g", f"{a['kcal']:.0f}"] for d, a in tot],
        ["Día", "Carbohidratos", "Raciones", "Proteína", "Calorías"], [3.2, 4.0, 3.0, 3.0, 3.0])

    for dia, ids in zip(DIAS, DIABETES_MENU):
        h2(dia)
        t = doc.add_table(rows=1, cols=3)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        bordes_tabla(t)
        for i, h in enumerate(["Comida", "Plato", "Carbohidratos"]):
            celda_texto(t.cell(0, i), h, bold=True, size=8.5, color=BLANCO)
            sombrear(t.cell(0, i), "3D6B50")
        for toma, rid in zip(TOMAS, ids):
            f = t.add_row()
            celda_texto(f.cells[0], NOMBRES[toma], size=9, bold=True, color=VERDE)
            celda_texto(f.cells[1], REC[rid]["nombre"], size=9)
            celda_texto(f.cells[2], f"{REC[rid]['nutricion']['carb']:.0f} g", size=9)
        ancho_columnas(t, [3.0, 10.8, 3.4])
        mantener_tabla_junta(t)
        acc = [a for d, a in tot if d == dia][0]
        parrafo(f"Total del día: {acc['carb']:.0f} g de carbohidratos "
                f"({acc['carb']/15:.1f} raciones) · {acc['prot']:.0f} g de proteína · "
                f"{acc['kcal']:.0f} kcal.",
                size=9.5, bold=True, color=TERRA, espacio_antes=3)

    h1("Las recetas")
    parrafo(f"{len(ids_unicos)} recetas, cada una con sus carbohidratos y raciones por porción.",
            size=10, italic=True, color=GRIS)
    for rid in ids_unicos:
        r = REC[rid]
        vineta(f"{r['nombre']}  ·  {r['nutricion']['carb']:.0f} g de carbohidratos "
               f"({r['nutricion']['carb']/15:.1f} raciones)", size=9.5)
    for rid in ids_unicos:
        ficha(REC[rid], "carb")

    h1("Lista de compras de la semana")
    parrafo("Para una persona, siete días. Multiplicá por los comensales.", size=10,
            italic=True, color=GRIS)
    bloque_compras(DIABETES_MENU)

    h1("Antes de empezar")
    for item in [
        "Controlá la glucemia antes y después de probar un plato nuevo.",
        "No saltees comidas: el ayuno prolongado puede provocar bajones.",
        "Si hay hipoglucemia (sudor, temblor, mareo), seguí el plan que indicó tu médico.",
        "Ajustá las porciones y la medicación con tu equipo de salud, no por tu cuenta.",
    ]:
        vineta(item)
    caja(D["diabetes"]["advertencia"], fill=TERRA_CLARO, borde="EBCDBB", icono=None)

    salida = os.path.join(BASE, "Pack_Diabetes.docx")
    doc.save(salida)
    print("DOCX:", salida)
    return salida


# ---------------------------------------------------------------------------
# PACK HIPERTENSIÓN
# ---------------------------------------------------------------------------
def pack_hipertension():
    nuevo_documento("Pack Hipertensión")
    ids_unicos = []
    for ids in HIPERTENSION_MENU:
        for rid in ids:
            if rid not in ids_unicos:
                ids_unicos.append(rid)
    tot = totales(HIPERTENSION_MENU)
    prom_na = sum(a["sodio"] for _, a in tot) / 7
    prom_prot = sum(a["prot"] for _, a in tot) / 7

    portada(
        "PACK HIPERTENSIÓN  ·  VIANDAS MAYORES",
        "Sabor sin sal",
        "Siete días de menú bajo en sodio,\nrecetas y lista de compras.",
        [
            ("Para quién", "Personas con hipertensión y quienes cocinan para ellas."),
            ("Cobertura diaria", f"{prom_na:.0f} mg de sodio · {prom_prot:.0f} g de proteína"),
            ("Qué incluye", f"Menú de 7 días, {len(ids_unicos)} recetas, lista de compras y guía de etiquetas."),
        ],
        "Una guía práctica para cocinar rico con poca sal.")

    h1("Para quién es este pack")
    parrafo("Para la persona con hipertensión que quiere cocinar rico sin sal, y para quien cocina "
            "para ella. El menú está armado para quedar por debajo de los 2.000 mg de sodio por día, "
            "el límite que recomienda la OMS.")
    parrafo("No es un tratamiento ni reemplaza la medicación. Es una forma de comer con menos sal "
            "sin perder sabor.", size=10, italic=True, color=GRIS)

    h2("Qué vas a encontrar")
    for item in [
        "Un menú de siete días con el sodio de cada jornada.",
        f"{len(ids_unicos)} recetas con sodio por porción.",
        "Guía de etiquetas: dónde se esconde el sodio.",
        "Condimentos que reemplazan la sal.",
        "Lista de compras semanal, ordenada por rubro.",
    ]:
        vineta(item)
    caja("Este pack es una guía educativa y no reemplaza la consulta médica. Si hay hipertensión o "
         "enfermedad renal, consultá las metas de sodio con tu equipo de salud.",
         fill=TERRA_CLARO, borde="EBCDBB", icono=None)

    h2("Cómo usar este pack")
    paso(1, "Mirá el menú de siete días y marcá los platos que te gustan o que ya sabés cocinar.")
    paso(2, "Hacé la lista de compras una vez por semana: está al final, ordenada por rubro.")
    paso(3, "Cociná dos o tres preparaciones y envasá en porciones individuales.")
    paso(4, "Controlá la presión en casa y anotá los valores para tu médico.")

    h1("El sodio, en tres ideas")
    h2("Cuánto es poco")
    parrafo("Menos de 5 g de sal por día (2.000 mg de sodio). Una cucharadita de sal ya tiene 5 g. "
            "El problema no es solo la sal de mesa: la mayor parte del sodio viene de los alimentos "
            "procesados.")
    h2("Dónde se esconde")
    tabla_resumen([
        ["Quesos duros", "600-1.200 mg", "Queso fresco o ricota"],
        ["Caldo en cubo", "800-1.200 mg", "Caldo casero sin sal"],
        ["Pan de molde", "400-500 mg", "Pan artesanal"],
        ["Embutidos", "800-1.500 mg", "Pollo, huevo o pescado"],
        ["Aceitunas y encurtidos", "1.500-2.000 mg", "Enjuagar y usar poco"],
        ["Snacks salados", "500-1.000 mg", "Frutos secos sin sal"],
    ], ["Producto", "Sodio por 100 g", "Alternativa"], [4.5, 5.5, 6.0])
    h2("Cómo leer una etiqueta")
    for item in [
        "Compará por 100 g, no por porción: las porciones suelen ser chicas a propósito.",
        "Menos de 120 mg de sodio por 100 g es bajo; más de 600 mg es alto.",
        "Los ingredientes van en orden de cantidad: si la sal está primera, es mucho.",
        "«Sin colesterol» o «natural» no significan bajo en sodio.",
        "Enjuagá los enlatados: baja hasta 40% el sodio.",
    ]:
        vineta(item)
    h2("Condimentos que reemplazan la sal")
    for item in [
        "Limón y vinagre: realzan el sabor de verduras y pescado.",
        "Ajo, cebolla y puerro: dulzor natural sin sodio.",
        "Perejil, orégano, albahaca y menta: hierbas frescas al final.",
        "Comino, pimentón y curry suave: profundidad sin sal.",
        "Jengibre y naranja: para sopas y purés.",
    ]:
        vineta(item)

    h1("Menú de 7 días")
    parrafo("Cada día queda entre 700 y 1.200 mg de sodio, contando la sal de los alimentos.",
            size=10, italic=True, color=GRIS)
    tabla_resumen(
        [[d, f"{a['sodio']:.0f} mg", f"{a['prot']:.0f} g", f"{a['kcal']:.0f}"] for d, a in tot],
        ["Día", "Sodio", "Proteína", "Calorías"], [3.6, 4.0, 3.6, 3.6])

    for dia, ids in zip(DIAS, HIPERTENSION_MENU):
        h2(dia)
        t = doc.add_table(rows=1, cols=3)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        bordes_tabla(t)
        for i, h in enumerate(["Comida", "Plato", "Sodio"]):
            celda_texto(t.cell(0, i), h, bold=True, size=8.5, color=BLANCO)
            sombrear(t.cell(0, i), "3D6B50")
        for toma, rid in zip(TOMAS, ids):
            f = t.add_row()
            celda_texto(f.cells[0], NOMBRES[toma], size=9, bold=True, color=VERDE)
            celda_texto(f.cells[1], REC[rid]["nombre"], size=9)
            celda_texto(f.cells[2], f"{sodio_sin_sal(REC[rid])} mg", size=9)
        ancho_columnas(t, [3.0, 10.8, 3.4])
        mantener_tabla_junta(t)
        acc = [a for d, a in tot if d == dia][0]
        parrafo(f"Total del día: {acc['sodio']:.0f} mg de sodio · "
                f"{acc['prot']:.0f} g de proteína · {acc['kcal']:.0f} kcal.",
                size=9.5, bold=True, color=TERRA, espacio_antes=3)

    h1("Las recetas")
    parrafo(f"{len(ids_unicos)} recetas, cada una con su sodio por porción, sin contar la sal "
            "que agregues en la mesa.", size=10, italic=True, color=GRIS)
    for rid in ids_unicos:
        r = REC[rid]
        vineta(f"{r['nombre']}  ·  {sodio_sin_sal(r)} mg de sodio", size=9.5)
    for rid in ids_unicos:
        ficha(REC[rid], "sodio")

    h1("Lista de compras de la semana")
    parrafo("Para una persona, siete días. Multiplicá por los comensales.", size=10,
            italic=True, color=GRIS)
    bloque_compras(HIPERTENSION_MENU)

    h1("Antes de empezar")
    for item in [
        "No suspendas ni cambies la medicación para la presión por este plan.",
        "Controlá la presión en casa y anotá los valores para tu médico.",
        "Si hay enfermedad renal, consultá las metas de sodio y potasio.",
        "Probá la comida antes de agregar sal: la lengua se acostumbra en dos semanas.",
    ]:
        vineta(item)
    caja(D["hipertension"]["advertencia"], fill=TERRA_CLARO, borde="EBCDBB", icono=None)

    salida = os.path.join(BASE, "Pack_Hipertension.docx")
    doc.save(salida)
    print("DOCX:", salida)
    return salida


if __name__ == "__main__":
    pack_diabetes()
    pack_hipertension()

