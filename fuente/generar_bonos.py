# -*- coding: utf-8 -*-
"""Genera el pack de bonos imprimibles (DOCX)."""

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
VERDE = RGBColor(0x2B, 0x4D, 0x38)
VERDE2 = RGBColor(0x3D, 0x6B, 0x50)
TERRA = RGBColor(0xBD, 0x62, 0x39)
GRIS = RGBColor(0x5A, 0x57, 0x4C)

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(1.8)
sec.bottom_margin = Cm(1.8)
sec.left_margin = Cm(2)
sec.right_margin = Cm(2)
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(12)
st.paragraph_format.space_after = Pt(6)


def h1(t):
    doc.add_page_break()
    p = doc.add_heading(t, level=1)
    for r in p.runs:
        r.font.size = Pt(26)
        r.font.color.rgb = VERDE
    p.paragraph_format.space_after = Pt(10)


def h2(t):
    p = doc.add_heading(t, level=2)
    for r in p.runs:
        r.font.size = Pt(17)
        r.font.color.rgb = VERDE2
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)


def par(t, size=12, bold=False, italic=False, color=None, align=None, after=6):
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


def bullets(items, size=11.5):
    for i in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(i)
        r.font.size = Pt(size)


def repetir_cabecera(t):
    tr = t.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)


def tabla(filas, cabecera, anchos, size=10.5, alto=None):
    t = doc.add_table(rows=1, cols=len(cabecera))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(cabecera):
        c = t.cell(0, i)
        c.text = ""
        p = c.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "3D6B50")
        c._tc.get_or_add_tcPr().append(shd)
    for fila in filas:
        f = t.add_row()
        for i, v in enumerate(fila):
            f.cells[i].text = ""
            p = f.cells[i].paragraphs[0]
            r = p.add_run(str(v))
            r.font.size = Pt(size)
            if alto:
                f.height = Cm(alto)
    repetir_cabecera(t)
    for i, w in enumerate(anchos):
        for c in t.columns[i].cells:
            c.width = Cm(w)
    doc.add_paragraph()
    return t


# ---------------------------------------------------------------- portada
for _ in range(5):
    doc.add_paragraph()
par("PACK DE BONOS", size=18, bold=True, color=TERRA, align=WD_ALIGN_PARAGRAPH.CENTER)
par("Para arrancar hoy", size=40, bold=True, color=VERDE,
    align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
par("Menú de 7 días · planilla semanal · guía de etiquetas · equivalencias",
    size=15, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
par("Complemento del libro «Comer bien después de los 65»",
    size=12, italic=True, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
par("Viandas Mayores · 2026", size=12, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER)

# ---------------------------------------------------------------- bono 1
h1("Bono 1 · Menú de arranque de 7 días")
par("Una semana completa para empezar sin pensar. Es el menú A de verano: platos frescos, "
    "sin horno y con la lista de compras al final.", size=12)
par("Si estás en otra estación, cambia al menú de esa estación en el libro.", size=11,
    italic=True, color=GRIS)

menu = D["menus"]["A"]["temporadas"]["verano"]
filas = []
for dia in menu["dias"]:
    filas.append([dia["dia"]] + [REC[dia[t]]["nombre"] for t in TOMAS])
tabla(filas, ["Día", "Desayuno", "Colación", "Almuerzo", "Merienda", "Cena"],
      [2.0, 3.2, 3.0, 3.4, 3.2, 3.2], size=9)

h2("Lista de compras de la semana")
mapa = {}
for dia in menu["dias"]:
    for t in TOMAS:
        for ing in REC[dia[t]]["ingredientes"]:
            if ing["n"] == "infusion":
                continue
            nombre = ing["n"]
            if ing.get("est"):
                v = D["estacional"][ing["est"]].get("verano")
                if v:
                    nombre = v
                et = D["etiquetas_est"].get(ing["est"])
                if et:
                    nombre = f"{et}: {nombre}"
            clave = (nombre.lower(), ing["cat"])
            if clave in mapa:
                mapa[clave]["g"] += ing["q"]
            else:
                mapa[clave] = dict(nombre=nombre, cat=ing["cat"], g=ing["q"],
                                   u=(ing["n"] == "huevo"))
orden = ["verduleria", "carniceria", "lacteos", "panaderia", "almacen", "otros"]
filas = []
for k in orden:
    for it in sorted([v for v in mapa.values() if v["cat"] == k], key=lambda x: x["nombre"]):
        cant = f"{__import__('math').ceil(it['g']/50)} unidades" if it["u"] else (
            f"{it['g']/1000:.1f}".replace(".", ",") + " kg" if it["g"] >= 1000 else f"{round(it['g'])} g")
        filas.append([it["nombre"], cant, D["cats"][k]])
tabla(filas, ["Producto", "Cantidad", "Rubro"], [8.0, 3.5, 5.0], size=10)

# ---------------------------------------------------------------- bono 2
h1("Bono 2 · Planilla semanal")
par("Imprime esta página y complétala a mano. Una planilla por semana.", size=12)
par("Semana del ______ al ______     Estación: ____________     Menú: A / B",
    size=13, bold=True, after=12)
for idx, titulo in enumerate(["Semana 1", "Semana 2"]):
    if idx == 1:
        doc.add_page_break()
    h2(titulo)
    t = doc.add_table(rows=8, cols=7)
    t.style = "Table Grid"
    cab = ["Día", "Desayuno", "Colación", "Almuerzo", "Merienda", "Cena", "¿Vianda?"]
    for i, h in enumerate(cab):
        c = t.cell(0, i)
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "3D6B50")
        c._tc.get_or_add_tcPr().append(shd)
    dias = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    for i, d in enumerate(dias, 1):
        t.cell(i, 0).text = d
        for j in range(1, 7):
            t.cell(i, j).text = ""
        t.rows[i].height = Cm(1.4)
    for i, w in enumerate([2.2, 3.4, 2.6, 3.4, 3.0, 3.4, 2.0]):
        for c in t.columns[i].cells:
            c.width = Cm(w)
    repetir_cabecera(t)
    doc.add_paragraph()

h2("Para completar antes de cocinar")
bullets([
    "¿Qué preparaciones cocino una sola vez y me duran toda la semana?",
    "¿Qué compro de más para congelar?",
    "¿Qué día voy a la verdulería y qué día a la carnicería?",
    "¿Qué plato dejé listo para el día que no tenga ganas de cocinar?",
], size=11.5)

# ---------------------------------------------------------------- bono 3
h1("Bono 3 · Guía de etiquetas")
par("En el supermercado, la etiqueta es la única información confiable. Aprende a leerla en "
    "tres pasos: porción, por 100 g e ingredientes.", size=12)

h2("Los tres números que importan")
tabla([
    ["Sodio", "Menos de 120 mg por 100 g", "Entre 120 y 600 mg", "Más de 600 mg"],
    ["Azúcar", "Menos de 5 g por 100 g", "Entre 5 y 15 g", "Más de 15 g"],
    ["Grasas saturadas", "Menos de 1,5 g por 100 g", "Entre 1,5 y 5 g", "Más de 5 g"],
], ["Nutriente", "Bajo (elegir)", "Medio (cuidado)", "Alto (evitar)"],
    [3.5, 4.5, 4.0, 4.0], size=10)

h2("Cómo leerla sin que te engañen")
bullets([
    "Compara siempre por 100 g, no por porción: las porciones suelen ser chicas a propósito.",
    "Los ingredientes van en orden de cantidad: si el azúcar o la sal están primeros, es mucho.",
    "«Sin colesterol» no significa saludable: puede tener mucha sal o azúcar.",
    "«Light» solo indica que tiene menos de algo, no que sea bueno para todos.",
    "«Natural» no es una garantía nutricional: es una palabra de marketing.",
    "Si tiene más de cinco ingredientes y no reconoces la mitad, probablemente sea ultraprocesado.",
], size=11.5)

h2("Los que más sodio esconden")
tabla([
    ["Quesos duros", "600-1.200 mg", "Usar queso fresco o ricota"],
    ["Caldo en cubo", "800-1.200 mg", "Caldo casero sin sal"],
    ["Pan de molde", "400-500 mg", "Pan artesanal o integral sin sal agregada"],
    ["Embutidos", "800-1.500 mg", "Pollo, huevo o pescado"],
    ["Aceitunas y encurtidos", "1.500-2.000 mg", "Enjuagar y usar poco"],
    ["Snacks salados", "500-1.000 mg", "Frutos secos sin sal"],
], ["Producto", "Sodio aproximado por 100 g", "Alternativa"],
    [4.5, 5.5, 6.0], size=10)

par("Regla de oro: si el envase tiene más de 5 ingredientes o la lista incluye «sal», "
    "«sodio» o «azúcar» entre los primeros tres, déjalo en la góndola.", size=11.5,
    bold=True, color=TERRA)

# ---------------------------------------------------------------- bono 4
h1("Bono 4 · Tabla de equivalencias")
h2("Medidas de cocina")
tabla([(a, b, c) for a, b, c in D["glosario"]],
      ["Medida", "Equivalencia", "Detalle"], [5.0, 5.0, 6.0], size=11)

h2("Ingredientes de otros países")
tabla([(a, b, c) for a, b, c in D["equivalencias"]],
      ["En Argentina", "En otros países", "Nota"], [4.5, 7.0, 4.5], size=10)

h2("Estaciones según el hemisferio")
tabla([(a, b, c) for a, b, c in D["inversion"]],
      ["Hemisferio sur", "Hemisferio norte", "Qué menú usar"], [5.0, 6.0, 5.0], size=11)

doc.add_paragraph()
par("Este pack es un complemento educativo del libro. No reemplaza la consulta médica ni la "
    "indicación de un nutricionista.", size=10.5, italic=True, color=GRIS)

salida = os.path.join(BASE, "Bonus_Viandas_Mayores.docx")
doc.save(salida)
print("DOCX:", salida)
