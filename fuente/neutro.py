# -*- coding: utf-8 -*-
"""Pasa los textos de voseo rioplatense a español neutro (tuteo)."""

import re

REEMPLAZOS = [
    # verbos en voseo
    ("podés", "puedes"), ("tenés", "tienes"), ("querés", "quieres"), ("sabés", "sabes"),
    ("hacés", "haces"), ("ponés", "pones"), ("salís", "sales"), ("venís", "vienes"),
    ("decís", "dices"), ("comés", "comes"), ("tomás", "tomas"), ("vivís", "vives"),
    ("elegís", "eliges"), ("cocinás", "cocinas"), ("agregás", "agregas"), ("sumás", "sumas"),
    ("usás", "usas"), ("revisás", "revisas"), ("dejás", "dejas"), ("servís", "sirves"),
    ("probás", "pruebas"), ("buscás", "buscas"), ("empezás", "empiezas"), ("mirás", "miras"),
    ("tocás", "tocas"), ("compartís", "compartes"), ("recordás", "recuerdas"),
    ("evitás", "evitas"), ("mantenés", "mantienes"), ("llevás", "llevas"),
    ("guardás", "guardas"), ("congelás", "congelas"), ("recalculás", "recalculas"),
    # imperativos
    ("elegí", "elige"), ("cociná", "cocina"), ("agregá", "agrega"), ("sumá", "suma"),
    ("usá", "usa"), ("revisá", "revisa"), ("dejá", "deja"), ("serví", "sirve"),
    ("probá", "prueba"), ("buscá", "busca"), ("empezá", "empieza"), ("mirá", "mira"),
    ("tocá", "toca"), ("compartí", "comparte"), ("recordá", "recuerda"), ("evitá", "evita"),
    ("mantené", "mantén"), ("hacé", "haz"), ("poné", "pon"), ("andá", "ve"),
    ("vení", "ven"), ("decí", "di"), ("salí", "sal"), ("comé", "come"), ("tomá", "toma"),
    ("llevá", "lleva"), ("guardá", "guarda"), ("rotulá", "rotula"), ("congelá", "congela"),
    ("calentá", "calienta"), ("revolvé", "revuelve"), ("destapá", "destapa"),
    ("verificá", "verifica"), ("lavate", "lávate"), ("fijate", "fíjate"),
    ("acordate", "acuérdate"), ("animate", "anímate"), ("cuidate", "cuídate"),
    ("quedate", "quédate"), ("sentate", "siéntate"), ("levantate", "levántate"),
    ("prepará", "prepara"), ("mezclá", "mezcla"), ("cortá", "corta"), ("herví", "hierve"),
    ("batí", "bate"), ("colá", "cuela"), ("rallá", "ralla"), ("picá", "pica"),
    ("pelá", "pela"), ("lavá", "lava"), ("secá", "seca"), ("tapá", "tapa"),
    ("enfriá", "enfría"), ("recalentá", "recalienta"), ("descongelá", "descongela"),
    ("porcioná", "porciona"), ("etiquetá", "etiqueta"), ("almacená", "almacena"),
    ("conservá", "conserva"), ("comprá", "compra"), ("calculá", "calcula"),
    ("multiplicá", "multiplica"), ("consultá", "consulta"), ("controlá", "controla"),
    ("suplementá", "suplementa"), ("aumentá", "aumenta"), ("ofrecé", "ofrece"),
    ("limitá", "limita"), ("preferí", "prefiere"), ("incluí", "incluye"),
    ("repartí", "reparte"), ("concentrá", "concentra"), ("acompañá", "acompaña"),
    ("humedecé", "humedece"), ("eliminá", "elimina"), ("separá", "separa"),
    ("descartá", "descarta"), ("limpiá", "limpia"), ("acomodá", "acomoda"),
    ("revisá", "revisa"), ("probalo", "pruébalo"), ("mirá", "mira"),
    # marcas rioplatenses
    ("acá", "aquí"), ("allá", "allí"), ("vos", "tú"),
    ("plata", "dinero"),
]

FRASES = [
    ("En Argentina muchas personas mayores", "En muchos países, las personas mayores"),
    ("En Argentina, muchas personas mayores", "En muchos países, las personas mayores"),
    ("En la Argentina", "En muchos países"),
]


def neutro(texto):
    if not isinstance(texto, str):
        return texto
    for mal, bien in FRASES:
        texto = texto.replace(mal, bien)
    for mal, bien in REEMPLAZOS:
        texto = re.sub(r"\b" + re.escape(mal) + r"\b", bien, texto)
        cap = mal[:1].upper() + mal[1:]
        if cap != mal:
            texto = re.sub(r"\b" + re.escape(cap) + r"\b",
                           bien[:1].upper() + bien[1:], texto)
    return texto


def aplicar_neutro(obj):
    if isinstance(obj, str):
        return neutro(obj)
    if isinstance(obj, list):
        return [aplicar_neutro(x) for x in obj]
    if isinstance(obj, dict):
        return {k: aplicar_neutro(v) for k, v in obj.items()}
    if isinstance(obj, tuple):
        return tuple(aplicar_neutro(x) for x in obj)
    return obj
