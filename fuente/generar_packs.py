# -*- coding: utf-8 -*-
"""Genera los packs vendibles de Diabetes e Hipertensión (DOCX)."""

import math
import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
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
GRIS = RGBColor(0x5A, 0x57, 0x4C)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
ROJO = RGBColor(0xB2, 0x3B, 0x2E)
AZUL = RGBColor(0x2B, 0x5D, 0x8C)

# ---------------------------------------------------------------------------
# MENÚS
# ---------------------------------------------------------------------------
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
    """Sodio de la receta sin la pizca de sal opcional de las comidas principales."""
    n = r["nutricion"]["sodio"]
    if r["tipo"] in ("almuerzo", "cena") and not any(i["n"] == "sal" for i in r["ingredientes"]):
        return max(0, n - 200)
    return n


def totales(menu):
    filas = []
    for dia, ids in zip(DIAS, menu):
        acc = dict(kcal=0, prot=0, carb=0, sodio=0, calcio=0)
        for t, rid in zip(TOMAS, ids):
            n = REC[rid]["nutricion"]
            acc["kcal"] += n["kcal"]
            acc["prot"] += n["prot"]
            acc["carb"] += n["carb"]
            acc["calcio"] += n["calcio"]
            acc["sodio"] += sodio_sin_sal(REC[rid])
        filas.append((dia, acc))
    return filas


# ---------------------------------------------------------------------------
# HELPERS DOCX
# ---------------------------------------------------------------------------
def nuevo(acento):
    doc = Document()
    s = doc.sections[0]
    s.page_width = Cm(21)
    s.page_height = Cm(29.7)
    s.top_margin = Cm(1.9)
    s.bottom_margin = Cm(1.9)
    s.left_margin = Cm(2.1)
    s.right_margin = Cm(2.1)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(12)
    st.paragraph_format.space_after = Pt(6)
    return doc, acento


def h1(doc, t, acento):
    doc.add_page_break()
    p = doc.add_heading(t, level=1)
    for r in p.runs:
        r.font.size = Pt(25)
        r.font.color.rgb = acento
    p.paragraph_format.space_after = Pt(10)


def h2(doc, t, acento=VERDE2):
    p = doc.add_heading(t, level=2)
    for r in p.runs:
        r.font.size = Pt(17)
        r.font.color.rgb = acento
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)


def par(doc, t, size=12, bold=False, italic=False, color=None, align=None, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    if align:
        p.alignment = align
    r = p.add_run(t)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = color
    return p


def bullets(doc, items, size=11.5):
    for i in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(i)
        r.font.size = Pt(size)


def tabla(doc, filas, cabecera, anchos, size=10.5, acento=VERDE2):
    t = doc.add_table(rows=1, cols=len(cabecera))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(cabecera):
        c = t.cell(0, i)
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = BLANCO
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "3D6B50")
        c._tc.get_or_add_tcPr().append(shd)
    for fila in filas:
        f = t.add_row()
        for i, v in enumerate(fila):
            f.cells[i].text = ""
            r = f.cells[i].paragraphs[0].add_run(str(v))
            r.font.size = Pt(size)
    for i, w in enumerate(anchos):
        for c in t.columns[i].cells:
            c.width = Cm(w)
    doc.add_paragraph()
    return t


def compras(menu_ids):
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


def ficha(doc, r, acento, criterio):
    n = r["nutricion"]
    doc.add_page_break()
    p = doc.add_paragraph()
    rr = p.add_run(r["nombre"])
    rr.bold = True
    rr.font.size = Pt(22)
    rr.font.color.rgb = acento
    par(doc, f"{NOMBRES.get(r['tipo'], r['tipo'])} · {r['tiempo']} min · {r['dificultad']}",
        size=12, italic=True, color=GRIS)
    h2(doc, "Ingredientes")
    filas = []
    for i in r["ingredientes"]:
        cant = i["t"]
        extra = []
        if i.get("taza"):
            extra.append(f"{i['taza']} taza")
        if i.get("oz"):
            extra.append(f"{i['oz']} oz".replace(".", ","))
        if extra:
            cant += " (" + ", ".join(extra) + ")"
        nombre = i["n"].capitalize() + (" (según estación)" if i.get("est") else "")
        filas.append((nombre, cant))
    tabla(doc, filas, ["Ingrediente", "Cantidad"], [8.5, 7.5], size=11)
    h2(doc, "Preparación")
    for idx, paso in enumerate(r["pasos"], 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.space_after = Pt(4)
        rr = p.add_run(f"{idx}.  ")
        rr.bold = True
        rr.font.size = Pt(12)
        rr.font.color.rgb = acento
        rr = p.add_run(paso)
        rr.font.size = Pt(12)
    if r.get("tips"):
        h2(doc, "Consejos")
        bullets(doc, r["tips"], size=11)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    num = lambda v: f"{v}".replace(".", ",")
    if criterio == "carb":
        texto = (f"Por porción: {n['kcal']} kcal · {num(n['carb'])} g de carbohidratos "
                 f"({n['carb']/15:.1f} raciones) · {num(n['prot'])} g de proteína · "
                 f"{n['sodio']} mg de sodio.").replace(".", ",")
    else:
        texto = (f"Por porción: {n['kcal']} kcal · {sodio_sin_sal(r)} mg de sodio · "
                 f"{num(n['prot'])} g de proteína · {num(n['carb'])} g de carbohidratos.")
    rr = p.add_run(texto)
    rr.bold = True
    rr.font.size = Pt(11.5)
    rr.font.color.rgb = acento


def portada(doc, acento, kicker, titulo, subtitulo, items):
    for _ in range(5):
        doc.add_paragraph()
    par(doc, kicker, size=16, bold=True, color=acento, align=WD_ALIGN_PARAGRAPH.CENTER)
    par(doc, titulo, size=40, bold=True, color=VERDE, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
    par(doc, subtitulo, size=15, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER, after=20)
    for it in items:
        par(doc, it, size=12, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER, after=3)
    doc.add_paragraph()
    par(doc, "Viandas Mayores · 2026", size=11, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER)


# ---------------------------------------------------------------------------
# PACK DIABETES
# ---------------------------------------------------------------------------
def pack_diabetes():
    doc, acento = nuevo(AZUL)
    portada(doc, acento, "PACK DIABETES", "Comer rico,\ncontar fácil",
            "7 días de menú con carbohidratos controlados, recetas y lista de compras.",
            ["20 recetas con raciones de 15 g", "Menú de 7 días con total diario",
             "Lista de compras de la semana", "Guía de conteo y etiquetas"])

    h1(doc, "Para quién es este pack", acento)
    par(doc, "Para la persona con diabetes tipo 2 que quiere comer casero sin adivinar cuántos "
            "carbohidratos tiene el plato. También para quien cocina para ella: el menú ya está "
            "calculado y cada receta indica sus raciones.")
    par(doc, "No es un tratamiento ni reemplaza la indicación médica. Es una forma ordenada de "
            "poner en el plato lo que el equipo de salud ya te indicó.", italic=True, color=GRIS)

    h1(doc, "Cómo contar carbohidratos", acento)
    h2(doc, "La regla de los 15 g", acento)
    par(doc, "Una ración de carbohidratos equivale a 15 g. La mayoría de las personas necesitan "
            "entre 3 y 5 raciones por comida principal, según la indicación médica. Este menú "
            "promedia 11 a 13 raciones por día.")
    h2(doc, "Tabla de intercambios", acento)
    tabla(doc, [(a, b, c) for a, b, c in D["diabetes"]["intercambios"]],
          ["Porción", "Equivale a", "Carbohidratos"], [3.0, 10.0, 3.0], size=10.5)
    h2(doc, "Reglas que hacen la diferencia", acento)
    bullets(doc, D["diabetes"]["puntos"], size=11)

    h1(doc, "Menú de 7 días", acento)
    par(doc, "Cada día suma entre 9 y 13 raciones. Las cantidades son para una persona.", size=11,
        italic=True, color=GRIS)
    filas = []
    for (dia, acc) in totales(DIABETES_MENU):
        filas.append([dia, f"{acc['carb']:.0f} g", f"{acc['carb']/15:.1f}".replace(".", ","),
                      f"{acc['prot']:.0f} g", f"{acc['kcal']:.0f}"])
    tabla(doc, filas, ["Día", "Carbohidratos", "Raciones", "Proteína", "Calorías"],
          [3.0, 4.0, 3.0, 3.0, 3.0], size=11)

    for dia, ids in zip(DIAS, DIABETES_MENU):
        h2(doc, dia, acento)
        filas = []
        for t, rid in zip(TOMAS, ids):
            r = REC[rid]
            filas.append([NOMBRES[t], r["nombre"], f"{r['nutricion']['carb']:.0f} g"])
        tabla(doc, filas, ["Comida", "Plato", "Carbohidratos"], [3.0, 10.5, 3.0], size=10.5)
        acc = [a for d, a in totales(DIABETES_MENU) if d == dia][0]
        par(doc, f"Total del día: {acc['carb']:.0f} g de carbohidratos "
                 f"({acc['carb']/15:.1f} raciones) · {acc['prot']:.0f} g de proteína · "
                 f"{acc['kcal']:.0f} kcal.", size=11, bold=True, color=acento)

    h1(doc, "Las recetas", acento)
    par(doc, "Cada ficha indica los carbohidratos y las raciones por porción.", size=11,
        italic=True, color=GRIS)
    vistos = []
    for ids in DIABETES_MENU:
        for rid in ids:
            if rid not in vistos:
                vistos.append(rid)
    for rid in vistos:
        ficha(doc, REC[rid], acento, "carb")

    h1(doc, "Lista de compras de la semana", acento)
    par(doc, "Para una persona, siete días. Multiplica por los comensales.", size=11,
        italic=True, color=GRIS)
    filas = []
    for it in compras(DIABETES_MENU):
        cant = f"{math.ceil(it['g']/50)} unidades" if it["u"] else (
            f"{it['g']/1000:.1f}".replace(".", ",") + " kg" if it["g"] >= 1000 else f"{round(it['g'])} g")
        filas.append([it["nombre"], cant, D["cats"][it["cat"]]])
    tabla(doc, filas, ["Producto", "Cantidad", "Rubro"], [8.0, 3.5, 5.0], size=10)

    h1(doc, "Antes de empezar", acento)
    bullets(doc, [
        "Controla la glucemia antes y después de probar un plato nuevo.",
        "No saltees comidas: el ayuno prolongado puede provocar bajones.",
        "Si hay hipoglucemia (sudor, temblor, mareo), seguí el plan que te dio tu médico.",
        "Ajustá las porciones y la medicación con tu equipo de salud, no por tu cuenta.",
        "Este pack es una guía educativa y no reemplaza la consulta médica.",
    ], size=11)
    par(doc, D["diabetes"]["advertencia"], size=11, bold=True, color=ROJO)

    salida = os.path.join(BASE, "Pack_Diabetes.docx")
    doc.save(salida)
    print("DOCX:", salida)
    return salida


# ---------------------------------------------------------------------------
# PACK HIPERTENSIÓN
# ---------------------------------------------------------------------------
def pack_hipertension():
    doc, acento = nuevo(ROJO)
    portada(doc, acento, "PACK HIPERTENSIÓN", "Sabor sin sal",
            "7 días de menú bajo en sodio, recetas y lista de compras.",
            ["20 recetas con sodio por porción", "Menú de 7 días con total diario",
             "Lista de compras de la semana", "Guía de etiquetas y condimentos"])

    h1(doc, "Para quién es este pack", acento)
    par(doc, "Para la persona con hipertensión que quiere cocinar rico sin sal, y para quien "
            "cocina para ella. El menú está armado para quedar por debajo de los 2.000 mg de "
            "sodio por día, el límite que recomienda la OMS.")
    par(doc, "No es un tratamiento ni reemplaza la medicación. Es una forma de comer con menos "
            "sal sin perder sabor.", italic=True, color=GRIS)

    h1(doc, "El sodio, en tres ideas", acento)
    h2(doc, "Cuánto es poco", acento)
    par(doc, "Menos de 5 g de sal por día (2.000 mg de sodio). Una cucharadita de sal ya tiene "
            "5 g. El problema no es solo la sal de mesa: el 70% del sodio viene de los alimentos "
            "procesados.")
    h2(doc, "Dónde se esconde", acento)
    tabla(doc, [
        ["Quesos duros", "600-1.200 mg", "Queso fresco o ricota"],
        ["Caldo en cubo", "800-1.200 mg", "Caldo casero sin sal"],
        ["Pan de molde", "400-500 mg", "Pan artesanal"],
        ["Embutidos", "800-1.500 mg", "Pollo, huevo o pescado"],
        ["Aceitunas y encurtidos", "1.500-2.000 mg", "Enjuagar y usar poco"],
        ["Snacks salados", "500-1.000 mg", "Frutos secos sin sal"],
    ], ["Producto", "Sodio por 100 g", "Alternativa"], [4.5, 5.5, 6.0], size=10.5)
    h2(doc, "Cómo leer una etiqueta", acento)
    bullets(doc, [
        "Compara por 100 g, no por porción: las porciones suelen ser chicas a propósito.",
        "Menos de 120 mg de sodio por 100 g es bajo; más de 600 mg es alto.",
        "Los ingredientes van en orden de cantidad: si la sal está primera, es mucho.",
        "«Sin colesterol» o «natural» no significan bajo en sodio.",
        "Enjuaga los enlatados: baja hasta 40% el sodio.",
    ], size=11)
    h2(doc, "Condimentos que reemplazan la sal", acento)
    bullets(doc, [
        "Limón y vinagre: realzan el sabor de verduras y pescado.",
        "Ajo, cebolla y puerro: dulzor natural sin sodio.",
        "Perejil, orégano, albahaca y menta: hierbas frescas al final.",
        "Comino, pimentón y curry suave: profundidad sin sal.",
        "Jengibre y naranja: para sopas y purés.",
    ], size=11)

    h1(doc, "Menú de 7 días", acento)
    par(doc, "Cada día queda entre 700 y 1.200 mg de sodio, contando la sal de los alimentos.",
        size=11, italic=True, color=GRIS)
    filas = []
    for (dia, acc) in totales(HIPERTENSION_MENU):
        filas.append([dia, f"{acc['sodio']:.0f} mg", f"{acc['prot']:.0f} g", f"{acc['kcal']:.0f}"])
    tabla(doc, filas, ["Día", "Sodio", "Proteína", "Calorías"], [3.5, 4.0, 3.5, 3.5], size=11)

    for dia, ids in zip(DIAS, HIPERTENSION_MENU):
        h2(doc, dia, acento)
        filas = []
        for t, rid in zip(TOMAS, ids):
            r = REC[rid]
            filas.append([NOMBRES[t], r["nombre"], f"{sodio_sin_sal(r)} mg"])
        tabla(doc, filas, ["Comida", "Plato", "Sodio"], [3.0, 10.5, 3.0], size=10.5)
        acc = [a for d, a in totales(HIPERTENSION_MENU) if d == dia][0]
        par(doc, f"Total del día: {acc['sodio']:.0f} mg de sodio · "
                 f"{acc['prot']:.0f} g de proteína · {acc['kcal']:.0f} kcal.",
            size=11, bold=True, color=acento)

    h1(doc, "Las recetas", acento)
    par(doc, "Cada ficha indica el sodio por porción, sin contar la sal que agregues en la mesa.",
        size=11, italic=True, color=GRIS)
    vistos = []
    for ids in HIPERTENSION_MENU:
        for rid in ids:
            if rid not in vistos:
                vistos.append(rid)
    for rid in vistos:
        ficha(doc, REC[rid], acento, "sodio")

    h1(doc, "Lista de compras de la semana", acento)
    par(doc, "Para una persona, siete días. Multiplica por los comensales.", size=11,
        italic=True, color=GRIS)
    filas = []
    for it in compras(HIPERTENSION_MENU):
        cant = f"{math.ceil(it['g']/50)} unidades" if it["u"] else (
            f"{it['g']/1000:.1f}".replace(".", ",") + " kg" if it["g"] >= 1000 else f"{round(it['g'])} g")
        filas.append([it["nombre"], cant, D["cats"][it["cat"]]])
    tabla(doc, filas, ["Producto", "Cantidad", "Rubro"], [8.0, 3.5, 5.0], size=10)

    h1(doc, "Antes de empezar", acento)
    bullets(doc, [
        "No suspendas ni cambies la medicación para la presión por este plan.",
        "Controla la presión en casa y anota los valores para tu médico.",
        "Si hay enfermedad renal, consulta las metas de sodio y potasio.",
        "Prueba la comida antes de agregar sal: la lengua se acostumbra en dos semanas.",
        "Este pack es una guía educativa y no reemplaza la consulta médica.",
    ], size=11)
    par(doc, D["hipertension"]["advertencia"], size=11, bold=True, color=ROJO)

    salida = os.path.join(BASE, "Pack_Hipertension.docx")
    doc.save(salida)
    print("DOCX:", salida)
    return salida


if __name__ == "__main__":
    pack_diabetes()
    pack_hipertension()
