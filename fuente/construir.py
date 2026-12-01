# -*- coding: utf-8 -*-
"""Genera app/datos.js y plan.json desde el modelo."""

import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import colectar  # noqa: E402

D = colectar.datos


def main():
    D["generado"] = "2026-12-01"

    os.makedirs(os.path.join(BASE, "app"), exist_ok=True)
    with open(os.path.join(BASE, "plan.json"), "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, indent=1)
    with open(os.path.join(BASE, "app", "datos.js"), "w", encoding="utf-8") as f:
        f.write("/* Generado automaticamente desde datos_plan.py - no editar a mano */\n")
        f.write("window.DATOS = ")
        json.dump(D, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    print(f"Recetas: {len(D['recetas'])}")
    for k, temps in D["resumen"].items():
        print(f"\nMenú {k}:")
        for est, filas in temps.items():
            prom = lambda key: sum(x[key] for x in filas) / len(filas)
            print(f"  -- {est}: {prom('kcal'):.0f} kcal | P {prom('prot'):.1f} g | "
                  f"Ca {prom('calcio'):.0f} mg | Carb {prom('carb'):.0f} g | "
                  f"Na {prom('sodio'):.0f} mg")


if __name__ == "__main__":
    main()
