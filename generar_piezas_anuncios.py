# -*- coding: utf-8 -*-
"""Genera las piezas 1080x1350 para los anuncios A1, A2 y A4."""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
FONT_DIR = r"C:\Windows\Fonts"
AMARILLO = (243, 200, 119)
BLANCO = (255, 255, 255)
CREMA = (240, 235, 222)

PIEZAS = [
    dict(
        id="A1", archivo="A1_la_semana_resuelta.jpg", foto="a1-final.jpg",
        kicker="PARA PERSONAS MAYORES",
        titulo="La semana,\nresuelta.",
        sub="8 semanas de menús, con proteína para el músculo\ny calcio para los huesos.",
        cta="PROBÁ LA APP",
    ),
    dict(
        id="A2", archivo="A2_lo_que_come_mi_mama.jpg", foto="wm_a2-2.jpg",
        kicker="PARA EL QUE COCINA PARA SUS VIEJOS",
        titulo="Lo que come\nmi mamá.",
        sub="No era falta de apetito.\nEra falta de plan.",
        cta="VER EL PLAN",
    ),
    dict(
        id="A4", archivo="A4_verano_sin_horno.jpg", foto="wm_a4-1.jpg",
        kicker="VERANO · SIN HORNO",
        titulo="35 grados.\nCero horno.",
        sub="7 cenas frescas, listas en 15 minutos.",
        cta="VER MENÚ DE VERANO",
    ),
]


def cover(img, w, h):
    r = max(w / img.width, h / img.height)
    nw, nh = int(img.width * r), int(img.height * r)
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = int((nh - h) * 0.35)
    return img.crop((left, top, left + w, top + h))


def fuente(nombre, tam):
    return ImageFont.truetype(os.path.join(FONT_DIR, nombre), tam)


def envolver(draw, texto, font, max_ancho):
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


def generar(p):
    base = Image.open(os.path.join("anuncios-fotos", p["foto"])).convert("RGB")
    img = cover(base, W, H)

    # overlay degradado
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    inicio = 430
    for y in range(inicio, H):
        t = (y - inicio) / (H - inicio)
        a = int(252 * (t ** 0.72))
        od.line((0, y, W, y), fill=(18, 26, 20, a))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(img)

    # marca
    d.text((64, 54), "VIANDAS MAYORES", font=fuente("segoeuib.ttf", 24), fill=BLANCO,
           stroke_width=1, stroke_fill=(0, 0, 0, 90))
    d.line((64, 92, 260, 92), fill=AMARILLO, width=4)

    # kicker
    d.text((64, 790), p["kicker"], font=fuente("segoeuib.ttf", 26), fill=AMARILLO,
           stroke_width=1, stroke_fill=(0, 0, 0, 110))

    # titulo
    tam = 92
    while tam > 54:
        f = fuente("segoeuib.ttf", tam)
        lineas = envolver(d, p["titulo"], f, W - 128)
        if len(lineas) <= 3 and all(d.textlength(l, font=f) <= W - 128 for l in lineas):
            break
        tam -= 4
    y = 846
    for linea in lineas:
        d.text((64, y), linea, font=f, fill=BLANCO, stroke_width=2, stroke_fill=(0, 0, 0, 120))
        y += tam + 6

    # subtitulo
    fs = fuente("segoeui.ttf", 33)
    for linea in p["sub"].split("\n"):
        d.text((64, y + 18), linea, font=fs, fill=CREMA, stroke_width=1, stroke_fill=(0, 0, 0, 100))
        y += 46

    # CTA
    fc = fuente("segoeuib.ttf", 30)
    ancho = int(d.textlength(p["cta"], font=fc)) + 64
    bx, by = 64, H - 118
    d.rounded_rectangle((bx, by, bx + ancho, by + 64), radius=32, fill=AMARILLO)
    d.text((bx + 32, by + 15), p["cta"], font=fc, fill=(35, 30, 20))

    # pie
    d.text((W - 64, H - 44), "viandasmayores.app", font=fuente("segoeui.ttf", 20),
           fill=(230, 225, 210), anchor="ra")

    os.makedirs("anuncios", exist_ok=True)
    salida = os.path.join("anuncios", p["archivo"])
    img.save(salida, "JPEG", quality=90, optimize=True)
    print(salida)


if __name__ == "__main__":
    for p in PIEZAS:
        generar(p)
