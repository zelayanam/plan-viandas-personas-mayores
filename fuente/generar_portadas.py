# -*- coding: utf-8 -*-
"""Genera las portadas de la colección Viandas Mayores."""

import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = r"C:\Windows\Fonts"
W, H = 1600, 2263

VERDE = (43, 77, 56)
VERDE2 = (61, 107, 80)
TERRA = (189, 98, 57)
AMARILLO = (243, 200, 119)
CREMA = (250, 246, 238)
BLANCO = (255, 253, 249)
GRIS = (109, 106, 94)
CLARO = (219, 229, 211)


def cover(img, w, h):
    r = max(w / img.width, h / img.height)
    nw, nh = int(img.width * r), int(img.height * r)
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


def wrap(draw, texto, font, max_ancho):
    lineas = []
    for parrafo in texto.split("\n"):
        actual = ""
        for palabra in parrafo.split():
            prueba = (actual + " " + palabra).strip()
            if draw.textlength(prueba, font=font) <= max_ancho:
                actual = prueba
            else:
                if actual:
                    lineas.append(actual)
                actual = palabra
        lineas.append(actual)
    return lineas


def portada(salida, foto, kicker, titulo, subtitulo, datos, acento, sello, frase):
    img = Image.new("RGB", (W, H), CREMA)
    d = ImageDraw.Draw(img)

    # banda superior
    d.rectangle((0, 0, W, 440), fill=VERDE)
    d.rectangle((0, 0, W, 10), fill=AMARILLO)

    f_kick = ImageFont.truetype(os.path.join(FONT, "segoeuib.ttf"), 26)
    f_tit = ImageFont.truetype(os.path.join(FONT, "segoeuib.ttf"), 86)
    f_sub = ImageFont.truetype(os.path.join(FONT, "segoeui.ttf"), 33)

    d.text((90, 86), kicker, font=f_kick, fill=AMARILLO)

    y = 142
    for linea in wrap(d, titulo, f_tit, W - 180):
        d.text((90, y), linea, font=f_tit, fill=BLANCO)
        y += 96

    y += 18
    for linea in wrap(d, subtitulo, f_sub, W - 200):
        d.text((90, y), linea, font=f_sub, fill=CLARO)
        y += 46

    # imagen
    foto_img = Image.open(foto).convert("RGB")
    foto_img = cover(foto_img, 1440, 1030)
    mask = Image.new("L", (1440, 1030), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, 1440, 1030), radius=26, fill=255)
    img.paste(foto_img, (80, 480), mask)

    # barra de acento
    d.rounded_rectangle((80, 480, 96, 1510), radius=8, fill=acento)

    # línea y datos
    d.line((80, 1566, 720, 1566), fill=TERRA, width=6)

    f_dato = ImageFont.truetype(os.path.join(FONT, "segoeuib.ttf"), 40)
    f_dato2 = ImageFont.truetype(os.path.join(FONT, "segoeui.ttf"), 24)
    x = 80
    for i, (valor, etiqueta) in enumerate(datos):
        d.text((x, 1600), valor, font=f_dato, fill=VERDE)
        d.text((x, 1652), etiqueta, font=f_dato2, fill=GRIS)
        x += 480
        if i < len(datos) - 1:
            d.line((x - 70, 1598, x - 70, 1675), fill=(216, 205, 187), width=2)

    # frase
    f_frase = ImageFont.truetype(os.path.join(FONT, "segoeui.ttf"), 34)
    d.text((W // 2, 1870), frase, font=f_frase, fill=TERRA, anchor="ma")

    # sello
    d.rectangle((0, H - 96, W, H), fill=VERDE)
    f_sello = ImageFont.truetype(os.path.join(FONT, "segoeuib.ttf"), 25)
    d.text((80, H - 68), "VIANDAS MAYORES", font=f_sello, fill=AMARILLO)
    d.text((W - 80, H - 68), sello, font=ImageFont.truetype(os.path.join(FONT, "segoeui.ttf"), 24),
           fill=CLARO, anchor="ra")

    os.makedirs(os.path.join(BASE, "portadas"), exist_ok=True)
    destino = os.path.join(BASE, "portadas", salida)
    img.save(destino, "JPEG", quality=92, optimize=True)
    print(destino)


if __name__ == "__main__":
    portada(
        "portada_plan.jpg",
        os.path.join(BASE, "portadas-fotos", "unsplash1-3.jpg"),
        "COLECCIÓN VIANDAS MAYORES",
        "Comer bien después de los 65",
        "Ocho semanas de menús, recetas y cantidades para cocinar, envasar y mantener la fuerza.",
        [("8", "semanas"), ("66", "recetas"), ("4", "estaciones")],
        TERRA,
        "Plan completo · 2026",
        "Proteína, calcio y fibra en cada plato.",
    )
    portada(
        "portada_diabetes.jpg",
        os.path.join(BASE, "anuncios-fotos", "a1-final.jpg"),
        "COLECCIÓN VIANDAS MAYORES  ·  PACK DIABETES",
        "Comer rico, contar fácil",
        "Siete días de menú con carbohidratos controlados, recetas y lista de compras.",
        [("7", "días"), ("21", "recetas"), ("15 g", "por ración")],
        TERRA,
        "Pack Diabetes · 2026",
        "Cada receta indica sus raciones de 15 g.",
    )
    portada(
        "portada_hipertension.jpg",
        os.path.join(BASE, "portadas-fotos", "unsplash2-2.jpg"),
        "COLECCIÓN VIANDAS MAYORES  ·  PACK HIPERTENSIÓN",
        "Sabor sin sal",
        "Siete días de menú bajo en sodio, recetas y lista de compras para cocinar rico.",
        [("7", "días"), ("24", "recetas"), ("<2.000", "mg de sodio")],
        VERDE2,
        "Pack Hipertensión · 2026",
        "Cocina rica con menos de 2.000 mg de sodio por día.",
    )
    portada(
        "portada_bonos.jpg",
        os.path.join(BASE, "anuncios-fotos", "wm_a2-2.jpg"),
        "COLECCIÓN VIANDAS MAYORES  ·  BONOS",
        "Para arrancar hoy",
        "Menú de 7 días, planilla semanal, guía de etiquetas y tabla de equivalencias.",
        [("4", "bonos"), ("7", "días"), ("A4", "para imprimir")],
        AMARILLO,
        "Pack de bonos · 2026",
        "Imprimí, completá y colgá en la heladera.",
    )
    portada(
        "portada_ebook.jpg",
        os.path.join(BASE, "portadas-fotos", "unsplash1-3.jpg"),
        "COLECCIÓN VIANDAS MAYORES  ·  EDICIÓN DIGITAL",
        "Comer bien después de los 65",
        "El plan completo en un solo archivo: menús, recetas, compras y capítulos de salud.",
        [("8", "semanas"), ("66", "recetas"), ("PDF", "y EPUB")],
        TERRA,
        "Edición digital · 2026",
        "Navegá por secciones o buscá una receta.",
    )



