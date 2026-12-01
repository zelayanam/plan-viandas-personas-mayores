# -*- coding: utf-8 -*-
"""Genera un DOCX de letra grande para imprimir y lo convierte a PDF."""

import os
import sys

from docx import Document
from docx.enum.section import WD_SECTION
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
NOMBRES_TOMA = {"desayuno": "Desayuno", "colacion": "Colación", "almuerzo": "Almuerzo",
                "merienda": "Merienda", "cena": "Cena"}
EST = ["invierno", "otono", "primavera", "verano"]
VERDE = RGBColor(0x2B, 0x4D, 0x38)
VERDE2 = RGBColor(0x3D, 0x6B, 0x50)
TERRA = RGBColor(0xBD, 0x62, 0x39)
GRIS = RGBColor(0x5A, 0x57, 0x4C)
CREMA = "FAF6EE"

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2)
sec.bottom_margin = Cm(2)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(15)
st.paragraph_format.space_after = Pt(8)
st.paragraph_format.line_spacing = 1.25


def h1(t):
    doc.add_page_break()
    p = doc.add_heading(t, level=1)
    for r in p.runs:
        r.font.size = Pt(26)
        r.font.color.rgb = VERDE
    p.paragraph_format.space_after = Pt(14)


def h2(t):
    p = doc.add_heading(t, level=2)
    for r in p.runs:
        r.font.size = Pt(19)
        r.font.color.rgb = VERDE2
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True


def par(t, size=15, bold=False, color=None, italic=False, after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    r = p.add_run(t)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = color
    return p


def bullets(items, size=14):
    for i in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(i)
        r.font.size = Pt(size)


def tabla(filas, cabecera, anchos, size=12):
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
        tcPr = c._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "3D6B50")
        tcPr.append(shd)
    for fila in filas:
        f = t.add_row()
        for i, v in enumerate(fila):
            f.cells[i].text = ""
            p = f.cells[i].paragraphs[0]
            r = p.add_run(str(v))
            r.font.size = Pt(size)
    for i, w in enumerate(anchos):
        for c in t.columns[i].cells:
            c.width = Cm(w)
    doc.add_paragraph()


# ---------------------------------------------------------------- portada
for _ in range(6):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("PLAN DE VIANDAS")
r.font.size = Pt(20)
r.bold = True
r.font.color.rgb = TERRA

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Comer bien\ndespués de los 65")
r.font.size = Pt(44)
r.bold = True
r.font.color.rgb = VERDE

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("8 semanas de menús · 66 recetas · 4 estaciones")
r.font.size = Pt(17)
r.font.color.rgb = GRIS

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Edición revisada · letra grande para imprimir")
r.font.size = Pt(14)
r.italic = True
r.font.color.rgb = GRIS

doc.add_page_break()
h2("Cómo usar este cuaderno")
par("Está pensado para imprimir y colgar en la heladera. Cada semana tiene cinco comidas por día, "
    "con las cantidades y los datos de carbohidratos y sodio por porción.")
bullets([
    "Elegí la estación y el menú (A o B).",
    "Marcá los platos que ya probaste y los que querés repetir.",
    "Usá la lista de compras de esa semana.",
    "Si hay diabetes o hipertensión, mirá el capítulo correspondiente antes de empezar.",
])
par("Este plan es una guía educativa y no reemplaza la consulta médica ni la indicación de un "
    "nutricionista.", size=13, italic=True, color=GRIS)

# ---------------------------------------------------------------- menús
h1("Menús por estación")
for est in EST:
    e_ = D["estaciones"][est]
    h2(e_["nombre"])
    par(f"Hemisferio sur: {e_['meses']}. Hemisferio norte: {e_.get('meses_norte','')}.",
        size=13, italic=True, color=GRIS)
    for sem in ["A", "B"]:
        menu = D["menus"][sem]
        temp = menu["temporadas"][est]
        par(f"Menú {sem} · {menu['lema']}", size=17, bold=True, color=TERRA)
        par(temp["descripcion"], size=13, italic=True, color=GRIS)
        for dia in temp["dias"]:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(dia["dia"].upper())
            r.bold = True
            r.font.size = Pt(14)
            r.font.color.rgb = VERDE
            for t in TOMAS:
                r_ = REC[dia[t]]
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.5)
                p.paragraph_format.space_after = Pt(1)
                rr = p.add_run(f"{NOMBRES_TOMA[t]}: ")
                rr.bold = True
                rr.font.size = Pt(13)
                carb = f"{r_['nutricion']['carb']}".replace(".", ",")
                rr = p.add_run(f"{r_['nombre']} ({carb} g carbohidratos)")
                rr.font.size = Pt(13)
        filas = D["resumen"][sem][est]
        prom = lambda k: sum(x[k] for x in filas) / len(filas)
        par(f"Promedio diario: {prom('kcal'):.0f} kcal · {prom('prot'):.0f} g de proteína · "
            f"{prom('carb'):.0f} g de carbohidratos · {prom('calcio'):.0f} mg de calcio · "
            f"{prom('sodio'):.0f} mg de sodio.", size=12, italic=True, color=GRIS)

# ---------------------------------------------------------------- recetas
h1("Recetas")
par("Cada receta indica las cantidades en gramos, tazas y onzas, y los nutrientes por porción.",
    size=13, italic=True, color=GRIS)
for r in D["recetas"]:
    n = r["nutricion"]
    doc.add_page_break()
    p = doc.add_paragraph()
    r_ = p.add_run(r["nombre"])
    r_.bold = True
    r_.font.size = Pt(24)
    r_.font.color.rgb = VERDE
    par(f"{r['tipo'].capitalize()} · {r['tiempo']} min · {r['dificultad']}", size=13,
        italic=True, color=GRIS)
    h2("Ingredientes")
    filas = []
    for i in r["ingredientes"]:
        cant = i["t"]
        extra = []
        if i.get("taza"):
            extra.append(f"{i['taza']} taza")
        if i.get("oz"):
            extra.append(f"{i['oz']} oz".replace(".", ","))
        if extra:
            cant = cant + " (" + ", ".join(extra) + ")"
        filas.append((i["n"].capitalize(), cant))
    tabla(filas, ["Ingrediente", "Cantidad"], [9.0, 7.0], size=13)
    h2("Preparación")
    for idx, paso in enumerate(r["pasos"], 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.9)
        p.paragraph_format.space_after = Pt(6)
        rr = p.add_run(f"{idx}.  ")
        rr.bold = True
        rr.font.size = Pt(14)
        rr.font.color.rgb = VERDE
        rr = p.add_run(paso)
        rr.font.size = Pt(14)
    if r.get("tips"):
        h2("Consejos")
        bullets(r["tips"], size=13)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    num = lambda v: f"{v}".replace(".", ",")
    rr = p.add_run(f"Por porción: {n['kcal']} kcal · {num(n['prot'])} g de proteína · "
                   f"{num(n['carb'])} g de carbohidratos · {n['calcio']} mg de calcio · "
                   f"{n['sodio']} mg de sodio · {num(n['fibra'])} g de fibra.")
    rr.bold = True
    rr.font.size = Pt(13)
    rr.font.color.rgb = VERDE

# ---------------------------------------------------------------- compras
h1("Listas de compras")


def compras(semana, estacion):
    mapa = {}
    for dia in D["menus"][semana]["temporadas"][estacion]["dias"]:
        for t in TOMAS:
            r = REC[dia[t]]
            for ing in r["ingredientes"]:
                if ing["n"] == "infusion":
                    continue
                nombre = ing["n"]
                if ing.get("est"):
                    v = D["estacional"][ing["est"]].get(estacion)
                    if v:
                        nombre = v
                    et = D["etiquetas_est"].get(ing["est"])
                    if et:
                        nombre = f"{et}: {nombre}"
                clave = (nombre.lower(), ing["cat"])
                prev = mapa.get(clave)
                if prev is None:
                    mapa[clave] = dict(nombre=nombre, cat=ing["cat"], g=ing["q"],
                                       u=(ing["n"] == "huevo"))
                else:
                    prev["g"] += ing["q"]
    orden = ["verduleria", "carniceria", "lacteos", "panaderia", "almacen", "otros"]
    res = []
    for k in orden:
        res.extend(sorted([v for v in mapa.values() if v["cat"] == k], key=lambda x: x["nombre"]))
    return res


def fmt(q):
    return f"{round(q)} g" if q < 1000 else f"{q/1000:.1f}".replace(".", ",") + " kg"


for est in EST:
    h2(D["estaciones"][est]["nombre"])
    for sem in ["A", "B"]:
        par(f"Menú {sem}", size=15, bold=True, color=TERRA)
        filas = []
        for it in compras(sem, est):
            cant = f"{__import__('math').ceil(it['g']/50)} unidades" if it["u"] else fmt(it["g"])
            filas.append((it["nombre"], cant, D["cats"][it["cat"]]))
        tabla(filas, ["Producto", "Cantidad", "Rubro"], [7.5, 3.5, 5.0], size=12)

# ---------------------------------------------------------------- secciones
h1("Nutrición")
par(D["nutricion"]["intro"], size=14)
for n in D["nutricion"]["claves"]:
    par(n["nutriente"], size=16, bold=True, color=VERDE2)
    par(n["meta"], size=13, italic=True, color=GRIS)
    par(n["para"], size=13)
    par("Dónde: " + n["fuentes"], size=13, color=GRIS)
    par(n["como"], size=13)

h1("Diabetes")
par(D["diabetes"]["intro"], size=14)
bullets(D["diabetes"]["puntos"], size=13)
h2("Una porción = 15 g de carbohidratos")
tabla([(a, b, c) for a, b, c in D["diabetes"]["intercambios"]],
      ["Porción", "Equivale a", "Carbohidratos"], [3.0, 10.0, 3.0], size=12)
par(D["diabetes"]["advertencia"], size=13, bold=True, color=TERRA)

h1("Hipertensión")
par(D["hipertension"]["intro"], size=14)
bullets(D["hipertension"]["reglas"], size=13)
h2("En vez de… usa…")
tabla([(a, b) for a, b in D["hipertension"]["sustituciones"]],
      ["En vez de", "Usa"], [7.0, 9.0], size=12)
par(D["hipertension"]["advertencia"], size=13, bold=True, color=TERRA)

h1("Texturas y disfagia")
par(D["texturas"]["intro"], size=14)
tabla([(a, b, c) for a, b, c in D["texturas"]["niveles"]],
      ["Nivel", "Qué es", "Ejemplos"], [3.0, 7.0, 6.0], size=12)
h2("Señales de alerta")
bullets(D["texturas"]["senales"], size=13)
h2("Cómo adaptar los platos")
bullets(D["texturas"]["adaptaciones"], size=13)
par(D["texturas"]["advertencia"], size=13, bold=True, color=TERRA)

h1("Alergias e intolerancias")
par(D["alergias"]["intro"], size=14)
h2("Sin lactosa")
bullets(D["alergias"]["lactosa"], size=13)
h2("Sin gluten")
bullets(D["alergias"]["gluten"], size=13)
h2("Otras alergias")
tabla([(a, b) for a, b in D["alergias"]["otras"]], ["Alergia", "Sustitución"], [5.0, 11.0], size=12)
par(D["alergias"]["advertencia"], size=13, bold=True, color=TERRA)

h1("Equivalencias y medidas")
h2("Ingredientes")
tabla([(a, b) for a, b, _ in D["equivalencias"]], ["En Argentina", "En otros países"], [6.0, 10.0], size=12)
h2("Medidas")
tabla([(a, b, c) for a, b, c in D["glosario"]], ["Medida", "Equivalencia", "Detalle"], [5.0, 5.0, 6.0], size=12)
h2("Estaciones según el hemisferio")
tabla([(a, b, c) for a, b, c in D["inversion"]], ["Hemisferio sur", "Hemisferio norte", "Menú"], [5.0, 6.0, 5.0], size=12)

h1("Autoría y fuentes")
par(D["meta"].get("autor", ""), size=14)
par(D["meta"].get("revision", ""), size=13, color=GRIS)
h2("Fuentes")
bullets(D["meta"].get("fuentes", []), size=13)
par(D["meta"].get("aviso", ""), size=13, bold=True, color=TERRA)
par("Versión 2.0 · diciembre de 2026.", size=12, italic=True, color=GRIS)

salida = os.path.join(BASE, "Plan_Alimentario_Letra_Grande.docx")
doc.save(salida)
print("DOCX:", salida)
