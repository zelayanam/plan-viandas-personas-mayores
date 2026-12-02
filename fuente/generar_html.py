# -*- coding: utf-8 -*-
"""Genera un único HTML autocontenido para abrir en Chrome."""

import html
import os
import sys
import base64
import io

from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colectar  # noqa: E402

D = colectar.datos
REC = {r["id"]: r for r in D["recetas"]}
TOMAS = ["desayuno", "colacion", "almuerzo", "merienda", "cena"]
NOMBRES = {"desayuno": "Desayuno", "colacion": "Colación", "almuerzo": "Almuerzo",
           "merienda": "Merienda", "cena": "Cena"}
EST = ["invierno", "otono", "primavera", "verano"]
TIPOS = [("desayuno", "Desayunos"), ("colacion", "Colaciones"), ("almuerzo", "Almuerzos"),
         ("merienda", "Meriendas"), ("cena", "Cenas"), ("postre", "Postres")]


def e(t):
    return html.escape(str(t), quote=True)


def num(v):
    return f"{v}".replace(".", ",")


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
    if q >= 1000:
        return f"{q/1000:.1f}".replace(".", ",") + " kg"
    return f"{round(q)} g"


CSS = """
:root{--verde:#2b4d38;--verde2:#3d6b50;--terra:#bd6239;--crema:#faf6ee;--arena:#f0e6d6;
--texto:#2b2a24;--gris:#6d6a5e;--blanco:#fffdf9}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:Georgia,'Times New Roman',serif;background:var(--crema);color:var(--texto);line-height:1.65}
header{position:sticky;top:0;z-index:50;background:var(--verde);color:#fff;box-shadow:0 2px 12px rgba(0,0,0,.18)}
.barra{max-width:1100px;margin:0 auto;padding:10px 18px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.marca{font-weight:bold;font-size:17px;letter-spacing:.04em;color:#fff;text-decoration:none;white-space:nowrap}
.marca span{color:#f3c877}
nav{display:flex;gap:4px;overflow-x:auto;flex:1;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
nav a{color:#dbe5d3;text-decoration:none;font-family:Arial,sans-serif;font-size:13px;padding:7px 10px;border-radius:6px;white-space:nowrap}
nav a:hover{background:rgba(255,255,255,.13);color:#fff}
.btn-print{background:#f3c877;color:#2b2a24;border:0;border-radius:999px;padding:8px 14px;font-family:Arial,sans-serif;font-weight:bold;font-size:13px;cursor:pointer}
main{max-width:1100px;margin:0 auto;padding:0 18px 80px}
section{padding-top:54px}
h1{font-size:clamp(26px,4vw,40px);color:var(--verde);margin:0 0 6px;line-height:1.15}
h2{font-size:clamp(21px,3vw,28px);color:var(--verde2);margin:38px 0 8px;border-bottom:2px solid var(--arena);padding-bottom:6px}
h3{font-size:18px;color:var(--terra);margin:24px 0 4px}
p{margin:.5em 0}
.meta{color:var(--gris);font-size:13.5px;font-style:italic}
.hero{background:var(--verde);color:#fff;border-radius:16px;padding:40px 38px;margin-top:26px;display:flex;gap:34px;align-items:center}
.hero-texto{flex:1;text-align:left}
.hero-img{width:280px;border-radius:12px;box-shadow:0 14px 34px rgba(0,0,0,.3);flex:0 0 auto}
@media(max-width:780px){.hero{flex-direction:column;text-align:center;padding:32px 24px}.hero-texto{text-align:center}.hero-img{width:70%;max-width:320px}.hero-texto .datos{justify-content:center}}
.hero .kicker{color:#f3c877;font-family:Arial,sans-serif;font-size:12px;letter-spacing:.2em;text-transform:uppercase}
.hero h1{color:#fff;font-size:clamp(28px,3.4vw,40px);margin:12px 0 10px;line-height:1.15}
.hero p{color:#dbe5d3;font-size:16px;margin:0}
.datos{display:flex;gap:8px;flex-wrap:wrap;margin-top:20px}
.datos span{background:rgba(255,255,255,.12);border-radius:999px;padding:7px 14px;font-family:Arial,sans-serif;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin-top:16px}
a.card{display:block;text-decoration:none;color:inherit;background:var(--blanco);border:1px solid #e2d8c8;border-left:5px solid var(--terra);border-radius:10px;padding:16px 18px;transition:transform .12s}
a.card:hover{transform:translateY(-2px)}
a.card h3{margin:0 0 4px;font-size:17px;color:var(--verde)}
a.card p{margin:0;color:var(--gris);font-size:13.5px}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:12px 0;background:var(--blanco)}
th{background:var(--verde2);color:#fff;text-align:left;padding:7px 8px;font-size:12.5px}
td{border:1px solid #e2d8c8;padding:6px 8px;vertical-align:top}
tr:nth-child(even) td{background:#fdfaf4}
td.dia{font-weight:bold;color:var(--verde);white-space:nowrap}
a{color:#8f4626}
.tabla-scroll{overflow-x:auto}
.receta{background:var(--blanco);border:1px solid #e2d8c8;border-radius:12px;padding:22px 24px;margin:18px 0;scroll-margin-top:80px}
.receta h2{margin-top:0;border:0;font-size:25px;color:var(--verde)}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 14px}
.chip{background:var(--arena);color:#5a5345;border-radius:999px;padding:4px 11px;font-family:Arial,sans-serif;font-size:12px}
.nutri{background:#e7efe4;border-radius:8px;padding:10px 14px;font-size:13.5px;margin-top:14px}
.box{background:#fffdf9;border:1px solid #e2d8c8;border-left:5px solid var(--terra);padding:14px 18px;margin:14px 0;border-radius:0 8px 8px 0}
.alerta{background:#fdf0e8;border-left:5px solid #b23b2e;padding:14px 18px;margin:14px 0;border-radius:0 8px 8px 0}
.volver{display:inline-block;margin-top:12px;font-family:Arial,sans-serif;font-size:13px;text-decoration:none;color:var(--terra)}
.buscador{width:100%;padding:12px 16px;border:1px solid #d8cdbb;border-radius:10px;font-size:15px;font-family:inherit;background:var(--blanco);margin:10px 0 4px}
footer{background:var(--verde);color:#dbe5d3;text-align:center;padding:28px 18px;font-size:13px;margin-top:40px}
@media print{header,nav,.btn-print,.buscador,.volver{display:none!important}section{page-break-inside:avoid}.receta{page-break-inside:avoid;border:0}body{background:#fff}}
"""


def bloque_menu(est, sem):
    menu = D["menus"][sem]
    temp = menu["temporadas"][est]
    out = [f"<h3>{e(menu['nombre'])} · {e(menu['lema'])}</h3>",
           f"<p class='meta'>{e(temp['descripcion'])}</p>",
           "<div class='tabla-scroll'><table><tr><th>Día</th><th>Desayuno</th><th>Colación</th>"
           "<th>Almuerzo</th><th>Merienda</th><th>Cena</th></tr>"]
    for dia in temp["dias"]:
        out.append("<tr>")
        out.append(f"<td class='dia'>{e(dia['dia'])}</td>")
        for t in TOMAS:
            r = REC[dia[t]]
            out.append(f"<td><a href='#r_{r['id']}'>{e(r['nombre'])}</a></td>")
        out.append("</tr>")
    out.append("</table></div>")
    filas = D["resumen"][sem][est]
    prom = lambda k: sum(x[k] for x in filas) / len(filas)
    out.append(f"<p class='meta'>Promedio diario: {prom('kcal'):.0f} kcal · "
               f"{prom('prot'):.0f} g de proteína · {prom('carb'):.0f} g de carbohidratos · "
               f"{prom('calcio'):.0f} mg de calcio · {prom('sodio'):.0f} mg de sodio.</p>")
    return "\n".join(out)


def bloque_receta(r):
    n = r["nutricion"]
    tipo = NOMBRES.get(r["tipo"], r["tipo"])
    out = [f"<article class='receta' id='r_{r['id']}'>",
           f"<h2>{e(r['nombre'])}</h2>",
           f"<div class='chips'><span class='chip'>{e(tipo)}</span>"
           f"<span class='chip'>{r['tiempo']} min</span>"
           f"<span class='chip'>{e(r['dificultad'])}</span>"
           f"<span class='chip'>{'Apta para vianda' if r['apto_vianda'] else 'Para servir'}</span>"
           f"<span class='chip'>{r['porciones']} porción{'es' if r['porciones'] > 1 else ''}</span></div>",
           "<table><tr><th>Ingrediente</th><th>Cantidad</th></tr>"]
    for i in r["ingredientes"]:
        cant = i["t"]
        extra = []
        if i.get("taza"):
            extra.append(f"{i['taza']} taza")
        if i.get("oz"):
            extra.append(f"{num(i['oz'])} oz")
        if extra:
            cant += " (" + ", ".join(extra) + ")"
        nombre = i["n"] + (" (según estación)" if i.get("est") else "")
        out.append(f"<tr><td>{e(nombre.capitalize())}</td><td>{e(cant)}</td></tr>")
    out.append("</table><h3>Preparación</h3><ol>")
    for p in r["pasos"]:
        out.append(f"<li>{e(p)}</li>")
    out.append("</ol>")
    if r.get("tips"):
        out.append("<div class='box'><strong>Consejos</strong>")
        for t in r["tips"]:
            out.append(f"<p>💡 {e(t)}</p>")
        out.append("</div>")
    out.append(f"<div class='nutri'>Por porción: <strong>{n['kcal']} kcal</strong> · "
               f"{num(n['prot'])} g de proteína · {num(n['carb'])} g de carbohidratos · "
               f"{n['calcio']} mg de calcio · {n['sodio']} mg de sodio · "
               f"{num(n['fibra'])} g de fibra · {num(n['hierro'])} mg de hierro.</div>")
    out.append("<a class='volver' href='#menus'>↑ Volver a los menús</a></article>")
    return "\n".join(out)


def _cover_b64():
    img = Image.open(os.path.join(BASE, "portadas", "portada_ebook.jpg")).convert("RGB")
    r = 760 / img.width
    img = img.resize((760, int(img.height * r)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


COVER = _cover_b64()


def construir():
    partes = []
    # hero
    partes.append(f"""
<section id="inicio">
<div class="hero">
  <div class="hero-texto">
    <div class="kicker">Edición revisada · 2026</div>
    <h1>Comer bien después de los 65</h1>
    <p>8 semanas de menús, 66 recetas y listas de compras para cada estación.</p>
    <div class="datos">
      <span>2 menús</span><span>4 estaciones</span><span>66 recetas</span>
      <span>Carbohidratos y sodio por porción</span><span>Diabetes · Hipertensión · Texturas</span>
    </div>
  </div>
  <img class="hero-img" src="{COVER}" alt="Portada de Viandas Mayores">
</div>
<div class="grid">
  <a class="card" href="#menus"><h3>Menús por estación</h3><p>Invierno, otoño, primavera y verano, con dos semanas cada uno.</p></a>
  <a class="card" href="#recetas"><h3>Las 66 recetas</h3><p>Ingredientes en gramos, tazas y onzas, y nutrientes por porción.</p></a>
  <a class="card" href="#compras"><h3>Listas de compras</h3><p>Por estación y por menú, con cantidades.</p></a>
  <a class="card" href="#diabetes"><h3>Diabetes</h3><p>Conteo de carbohidratos y porciones de 15 g.</p></a>
  <a class="card" href="#hipertension"><h3>Hipertensión</h3><p>Sodio por porción y sabor sin sal.</p></a>
  <a class="card" href="#texturas"><h3>Texturas y disfagia</h3><p>Niveles, señales de alerta y adaptaciones.</p></a>
</div>
</section>""")

    # menús
    partes.append("<section id='menus'><h1>Menús por estación</h1>"
                  "<p class='meta'>Toca cualquier plato para ir a su receta. Los meses están "
                  "escritos para el hemisferio sur; en el hemisferio norte usa el menú de la "
                  "estación opuesta.</p>")
    for est in EST:
        e_ = D["estaciones"][est]
        partes.append(f"<h2>{e(e_['nombre'])}</h2>")
        partes.append(f"<p class='meta'>Hemisferio sur: {e(e_['meses'])} · "
                      f"Hemisferio norte: {e(e_.get('meses_norte',''))}</p>")
        for sem in ["A", "B"]:
            partes.append(bloque_menu(est, sem))
    partes.append("</section>")

    # recetas
    partes.append("<section id='recetas'><h1>Recetas</h1>"
                  "<p class='meta'>66 recetas. Busca por nombre o filtra por tipo.</p>")
    partes.append("<input class='buscador' id='buscar' type='search' "
                  "placeholder='Buscar una receta… (ej: pollo, lentejas, sopa)'>")
    partes.append("<p class='meta' id='contador'></p>")
    for tipo, nombre in TIPOS:
        recs = [r for r in D["recetas"] if r["tipo"] == tipo]
        if not recs:
            continue
        partes.append(f"<h2 data-tipo>{e(nombre)}</h2>")
        for r in sorted(recs, key=lambda x: x["nombre"]):
            partes.append(bloque_receta(r))
    partes.append("</section>")

    # compras
    partes.append("<section id='compras'><h1>Listas de compras</h1>"
                  "<p class='meta'>Calculadas para una persona y una semana.</p>")
    for est in EST:
        partes.append(f"<h2>{e(D['estaciones'][est]['nombre'])}</h2>")
        for sem in ["A", "B"]:
            partes.append(f"<h3>Menú {sem}</h3><div class='tabla-scroll'><table>"
                          "<tr><th>Producto</th><th>Cantidad</th><th>Rubro</th></tr>")
            for it in compras(sem, est):
                cant = f"{__import__('math').ceil(it['g']/50)} unidades" if it["u"] else fmt(it["g"])
                partes.append(f"<tr><td>{e(it['nombre'])}</td><td>{e(cant)}</td>"
                              f"<td>{e(D['cats'][it['cat']])}</td></tr>")
            partes.append("</table></div>")
    partes.append("</section>")

    # viandas y nutrición
    partes.append("<section id='viandas'><h1>Guía de viandas</h1>")
    for s in D["guia"]["secciones"]:
        partes.append(f"<h2>{e(s['titulo'])}</h2><ul>")
        for i in s["items"]:
            partes.append(f"<li>{e(i)}</li>")
        partes.append("</ul>")
    partes.append("<h2>Cuánto dura en el freezer</h2><table><tr><th>Preparación</th>"
                  "<th>Duración</th><th>Consejo</th></tr>")
    for f in D["guia"]["congelado"]:
        partes.append(f"<tr><td>{e(f[0])}</td><td>{e(f[1])}</td><td>{e(f[2])}</td></tr>")
    partes.append("</table></section>")

    partes.append("<section id='nutricion'><h1>Nutrición</h1>"
                  f"<p>{e(D['nutricion']['intro'])}</p>")
    for n in D["nutricion"]["claves"]:
        partes.append(f"<h3>{e(n['nutriente'])} <span class='meta'>· {e(n['meta'])}</span></h3>"
                      f"<p>{e(n['para'])}</p><p class='meta'>Dónde: {e(n['fuentes'])}</p>"
                      f"<p>{e(n['como'])}</p>")
    partes.append("<h2>Cobertura por estación</h2><div class='tabla-scroll'><table>"
                  "<tr><th>Menú</th><th>Estación</th><th>kcal</th><th>Proteína</th>"
                  "<th>Carbohidratos</th><th>Calcio</th><th>Sodio</th></tr>")
    for sem in ["A", "B"]:
        for est in EST:
            filas = D["resumen"][sem][est]
            prom = lambda k: sum(x[k] for x in filas) / len(filas)
            partes.append(f"<tr><td>{sem}</td><td>{e(D['estaciones'][est]['nombre'])}</td>"
                          f"<td>{prom('kcal'):.0f}</td><td>{prom('prot'):.0f} g</td>"
                          f"<td>{prom('carb'):.0f} g</td><td>{prom('calcio'):.0f} mg</td>"
                          f"<td>{prom('sodio'):.0f} mg</td></tr>")
    partes.append("</table></div></section>")

    # diabetes
    d = D["diabetes"]
    partes.append(f"<section id='diabetes'><h1>{e(d['titulo'])}</h1><p>{e(d['intro'])}</p>"
                  "<h2>Reglas prácticas</h2><ul>")
    for p in d["puntos"]:
        partes.append(f"<li>{e(p)}</li>")
    partes.append("</ul><h2>Una porción = 15 g de carbohidratos</h2><div class='tabla-scroll'><table>"
                  "<tr><th>Porción</th><th>Equivale a</th><th>Carbohidratos</th></tr>")
    for it in d["intercambios"]:
        partes.append(f"<tr><td>{e(it[0])}</td><td>{e(it[1])}</td><td>{e(it[2])}</td></tr>")
    partes.append(f"</table></div><div class='alerta'>{e(d['advertencia'])}</div></section>")

    # hipertensión
    h = D["hipertension"]
    filas = [x for sem in ("A", "B") for est in EST for x in D["resumen"][sem][est]]
    prom_sodio = sum(x["sodio"] for x in filas) / len(filas)
    partes.append(f"<section id='hipertension'><h1>{e(h['titulo'])}</h1><p>{e(h['intro'])}</p>"
                  f"<div class='box'>El plan promedia <strong>{prom_sodio:.0f} mg de sodio por día</strong> "
                  "(menos de 2.000 mg).</div><h2>Reglas prácticas</h2><ul>")
    for p in h["reglas"]:
        partes.append(f"<li>{e(p)}</li>")
    partes.append("</ul><h2>En vez de… usa…</h2><table><tr><th>En vez de</th><th>Usa</th></tr>")
    for a, b in h["sustituciones"]:
        partes.append(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>")
    partes.append(f"</table><div class='alerta'>{e(h['advertencia'])}</div></section>")

    # texturas
    t = D["texturas"]
    partes.append(f"<section id='texturas'><h1>{e(t['titulo'])}</h1><p>{e(t['intro'])}</p>"
                  "<h2>Niveles de textura</h2><div class='tabla-scroll'><table>"
                  "<tr><th>Nivel</th><th>Qué es</th><th>Ejemplos</th></tr>")
    for n, d_, ej in t["niveles"]:
        partes.append(f"<tr><td><strong>{e(n)}</strong></td><td>{e(d_)}</td><td>{e(ej)}</td></tr>")
    partes.append("</table></div><h2>Señales de alerta</h2><ul>")
    for s in t["senales"]:
        partes.append(f"<li>{e(s)}</li>")
    partes.append("</ul><h2>Cómo adaptar los platos</h2><ul>")
    for a in t["adaptaciones"]:
        partes.append(f"<li>{e(a)}</li>")
    partes.append(f"</ul><div class='alerta'>{e(t['advertencia'])}</div></section>")

    # alergias
    a = D["alergias"]
    partes.append(f"<section id='alergias'><h1>{e(a['titulo'])}</h1><p>{e(a['intro'])}</p>"
                  "<h2>Sin lactosa</h2><ul>")
    for x in a["lactosa"]:
        partes.append(f"<li>{e(x)}</li>")
    partes.append("</ul><h2>Sin gluten</h2><ul>")
    for x in a["gluten"]:
        partes.append(f"<li>{e(x)}</li>")
    partes.append("</ul><h2>Otras alergias</h2><table><tr><th>Alergia</th><th>Sustitución</th></tr>")
    for k, v in a["otras"]:
        partes.append(f"<tr><td>{e(k)}</td><td>{e(v)}</td></tr>")
    partes.append(f"</table><div class='alerta'>{e(a['advertencia'])}</div></section>")

    # equivalencias
    partes.append("<section id='equivalencias'><h1>Equivalencias y medidas</h1>"
                  "<h2>Ingredientes</h2><table><tr><th>En Argentina</th><th>En otros países</th>"
                  "<th>Nota</th></tr>")
    for x, y, z in D["equivalencias"]:
        partes.append(f"<tr><td>{e(x)}</td><td>{e(y)}</td><td>{e(z)}</td></tr>")
    partes.append("</table><h2>Medidas</h2><table><tr><th>Medida</th><th>Equivalencia</th>"
                  "<th>Detalle</th></tr>")
    for x, y, z in D["glosario"]:
        partes.append(f"<tr><td>{e(x)}</td><td>{e(y)}</td><td>{e(z)}</td></tr>")
    partes.append("</table><h2>Estaciones según el hemisferio</h2><table><tr>"
                  "<th>Hemisferio sur</th><th>Hemisferio norte</th><th>Qué menú usar</th></tr>")
    for x, y, z in D["inversion"]:
        partes.append(f"<tr><td>{e(x)}</td><td>{e(y)}</td><td>{e(z)}</td></tr>")
    partes.append("</table></section>")

    # autoría
    m = D["meta"]
    partes.append("<section id='autoria'><h1>Autoría y fuentes</h1>"
                  f"<p><strong>Autor:</strong> {e(m.get('autor',''))}</p>"
                  f"<p><strong>Revisión:</strong> {e(m.get('revision',''))}</p>"
                  "<h2>Fuentes</h2><ul>")
    for f in m.get("fuentes", []):
        partes.append(f"<li>{e(f)}</li>")
    partes.append(f"</ul><div class='alerta'>{e(m.get('aviso',''))}</div>"
                  "<p class='meta'>Versión 2.0 · diciembre de 2026.</p></section>")

    nav = "".join([
        "<a href='#menus'>Menús</a>", "<a href='#recetas'>Recetas</a>",
        "<a href='#compras'>Compras</a>", "<a href='#viandas'>Viandas</a>",
        "<a href='#nutricion'>Nutrición</a>", "<a href='#diabetes'>Diabetes</a>",
        "<a href='#hipertension'>Hipertensión</a>", "<a href='#texturas'>Texturas</a>",
        "<a href='#alergias'>Alergias</a>", "<a href='#equivalencias'>Equivalencias</a>",
        "<a href='#autoria'>Autoría</a>",
    ])

    js = """
<script>
const input = document.getElementById('buscar');
const contador = document.getElementById('contador');
const recetas = [...document.querySelectorAll('.receta')];
const titulos = [...document.querySelectorAll('h2[data-tipo]')];
const total = recetas.length;
function filtrar() {
  const q = input.value.trim().toLowerCase();
  let visibles = 0;
  recetas.forEach(r => {
    const ok = !q || r.textContent.toLowerCase().includes(q);
    r.style.display = ok ? '' : 'none';
    if (ok) visibles++;
  });
  titulos.forEach(h => {
    let n = h.nextElementSibling, hay = false;
    while (n && !n.hasAttribute('data-tipo')) {
      if (n.classList && n.classList.contains('receta') && n.style.display !== 'none') { hay = true; break; }
      n = n.nextElementSibling;
    }
    h.style.display = hay ? '' : 'none';
  });
  contador.textContent = q ? visibles + ' de ' + total + ' recetas' : total + ' recetas';
}
input.addEventListener('input', filtrar);
filtrar();
</script>
"""

    doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Viandas Mayores · Comer bien después de los 65</title>
<style>{CSS}</style>
</head>
<body>
<header>
  <div class="barra">
    <a class="marca" href="#inicio">VIANDAS <span>MAYORES</span></a>
    <nav>{nav}</nav>
    <button class="btn-print" onclick="window.print()">Imprimir</button>
  </div>
</header>
<main>
{''.join(partes)}
</main>
<footer>Guía educativa. No reemplaza la consulta médica ni la indicación de un nutricionista.<br>
Viandas Mayores · 2026 · Edición revisada</footer>
{js}
</body>
</html>"""

    salida = os.path.join(BASE, "Viandas_Mayores.html")
    with open(salida, "w", encoding="utf-8") as f:
        f.write(doc)
    print("HTML:", salida, len(doc), "caracteres")


if __name__ == "__main__":
    construir()
