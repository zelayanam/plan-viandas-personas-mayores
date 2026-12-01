# -*- coding: utf-8 -*-
"""Reune todos los textos del plan en una estructura para procesarlos."""

import datos_plan as D
import recetas_a as RA
import recetas_b as RB
import recetas_verano as RV
import menus as M

ALIMENTOS = dict(D.ALIMENTOS)
ALIMENTOS.update({
    "infusion": dict(kcal=0, p=0, ca=0, fb=0, fe=0, ch=0, na=0, cat="almacen"),
    "leche": dict(kcal=62, p=3.3, ca=120, fb=0, fe=0.05, ch=4.8, na=44, taza=240, cat="lacteos"),
    "hojas verdes": dict(kcal=20, p=1.8, ca=45, fb=2.0, fe=1.5, ch=3.0, na=50, cat="verduleria"),
    "verduras de estacion": dict(kcal=35, p=1.8, ca=30, fb=2.5, fe=0.8, ch=6.0, na=20, cat="verduleria"),
    "aceitunas": dict(kcal=145, p=1.0, ca=60, fb=3.0, fe=3.3, ch=4.0, na=1500, cat="almacen"),
})


def fraccion(x):
    """Convierte una cantidad de tazas a una fracción legible."""
    if x <= 0:
        return None
    comunes = [(0.25, "1/4"), (0.33, "1/3"), (0.5, "1/2"), (0.66, "2/3"),
               (0.75, "3/4"), (1.0, "1"), (1.25, "1 1/4"), (1.5, "1 1/2"),
               (2.0, "2")]
    for valor, texto in comunes:
        if abs(x - valor) <= 0.09:
            return texto
    if x < 1:
        return None
    return None


def calcular(receta):
    receta = dict(receta)
    ings_src = list(receta["ingredientes"])
    # Sal explicita: las comidas principales llevan 1 g si no la declaran.
    if receta.get("tipo") in ("almuerzo", "cena") and not any(i["n"] == "sal" for i in ings_src):
        ings_src = ings_src + [dict(n="sal", q=0.5, t="0,5 g (una pizca)")]

    tot = dict(kcal=0.0, p=0.0, ca=0.0, fb=0.0, fe=0.0, ch=0.0, na=0.0)
    ings = []
    porciones = receta.get("porciones", 1)
    for ing in ings_src:
        base = ALIMENTOS[ing["n"]]
        q = ing["q"]
        for k in tot:
            tot[k] += base.get(k, 0) * q / 100.0 / porciones
        taza_g = base.get("taza")
        ings.append(dict(
            n=ing["n"], q=q, t=ing["t"], est=ing.get("est"),
            cat=base.get("cat", "otros"),
            oz=round(q / 28.35, 1) if q >= 5 else None,
            taza=fraccion(q / taza_g) if taza_g else None,
        ))
    out = dict(receta)
    out["ingredientes"] = ings
    out["porciones"] = porciones
    out["nutricion"] = dict(
        kcal=round(tot["kcal"]), prot=round(tot["p"], 1), calcio=round(tot["ca"]),
        fibra=round(tot["fb"], 1), hierro=round(tot["fe"], 1),
        carb=round(tot["ch"], 1), sodio=round(tot["na"]),
    )
    return out


RECETAS = [calcular(r) for r in (RA.RECETAS + RB.RECETAS_B + RV.RECETAS_VERANO)]
REC = {r["id"]: r for r in RECETAS}

# Verificar que todos los menus referencien recetas existentes
for k, menu in M.MENUS.items():
    for est, temp in menu["temporadas"].items():
        for d in temp["dias"]:
            for t, _n, _h in M.TOMAS:
                if d[t] not in REC:
                    raise SystemExit(f"Falta receta {d[t]} en menu {k} / {est} / {d['dia']} / {t}")

resumen = {}
for k, menu in M.MENUS.items():
    resumen[k] = {}
    for est, temp in menu["temporadas"].items():
        filas = []
        for d in temp["dias"]:
            acc = dict(kcal=0, prot=0.0, calcio=0.0, fibra=0.0, hierro=0.0, carb=0.0, sodio=0.0)
            for t, _n, _h in M.TOMAS:
                n = REC[d[t]]["nutricion"]
                for campo in acc:
                    acc[campo] += n[campo]
            filas.append(dict(dia=d["dia"], **{k2: round(v) for k2, v in acc.items()}))
        resumen[k][est] = filas

datos = dict(
    meta=D.META,
    estaciones=D.ESTACIONES,
    estacional=D.ESTACIONAL,
    tomas=[dict(id=a, nombre=b, hora=c) for a, b, c in M.TOMAS],
    menus=M.MENUS,
    recetas=RECETAS,
    guia=M.GUIA_VIANDAS,
    nutricion=M.NUTRICION,
    gapa=M.GAPA,
    tips=M.TIPS_VIANDA,
    diabetes=M.DIABETES,
    hipertension=M.HIPERTENSION,
    texturas=M.TEXTURAS,
    alergias=M.ALERGIAS,
    equivalencias=D.EQUIVALENCIAS,
    glosario=D.GLOSARIO_MEDIDAS,
    inversion=D.INVERSION_ESTACIONES,
    resumen=resumen,
    cats={
        "verduleria": "Verdulería y frutería",
        "carniceria": "Carnicería y pescadería",
        "lacteos": "Lácteos y huevos",
        "almacen": "Almacén",
        "panaderia": "Panadería",
        "congelados": "Congelados",
        "otros": "Otros",
    },
    etiquetas_est={
        "fruta": "Fruta de estación",
        "fruta2": "Fruta de estación",
        "hojas": "Hojas verdes",
        "hojas2": "Hojas verdes",
        "verdura_horno": "Verduras para horno",
        "verdura_salteado": "Verduras para salteado",
        "verdura_sopa": "Verduras para sopa",
    },
)

from neutro import aplicar_neutro  # noqa: E402
from acentuar import acentuar_datos  # noqa: E402

datos = aplicar_neutro(datos)
datos = acentuar_datos(datos)
RECETAS = datos["recetas"]
REC = {r["id"]: r for r in RECETAS}
