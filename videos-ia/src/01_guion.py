"""Paso 1: guion y escenas.

El guion lo escribe Claude (Claude Code en el chat, o la API) a partir del brief.
Este script:
  --prompt          imprime el prompt para pedirle el shots.json a Claude
  --shots ARCHIVO   valida el shots.json y lo copia a la carpeta de la corrida
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from common import ROOT, load_yaml, palabras

PALABRAS_POR_SEG_MAX = 2.8  # ≈2,5 en español, con un poco de tolerancia

PROMPT = """Sos guionista de anuncios para Reels/TikTok en español rioplatense.
Con este brief, devolvé SOLO un JSON válido con la forma:
{{"locucion": str, "escenas": [{{"id": int, "duracion_seg": int, "texto_locucion": str,
  "prompt_imagen": str, "prompt_video": str, "texto_pantalla": str}}]}}

Reglas:
- {escenas} escenas que suman {duracion} segundos.
- Hook en los primeros 2 segundos; la oferta concreta antes de la mitad; CTA al final.
- Cada texto_locucion entra en su duración (máx. 2,5 palabras por segundo).
- "locucion" es la unión de todos los texto_locucion, en orden.
- prompt_imagen: vertical 9:16, NUNCA pide texto ni logos, y repite siempre este bloque de estilo:
  "{estilo}"
- prompt_video describe solo MOVIMIENTO (un movimiento de cámara simple + acción), no la escena.
- No uses estas palabras: {prohibido}.

Brief:
{brief}
"""


def validar(data: dict, brief: dict, brand: dict) -> list[str]:
    errores: list[str] = []
    esc = data.get("escenas", [])
    if not esc:
        return ["shots.json no tiene escenas"]
    campos = ["id", "duracion_seg", "texto_locucion", "prompt_imagen", "prompt_video", "texto_pantalla"]
    for e in esc:
        for c in campos:
            if c not in e:
                errores.append(f"escena {e.get('id')}: falta '{c}'")
    if errores:
        return errores

    total = sum(e["duracion_seg"] for e in esc)
    if abs(total - brief["duracion_seg"]) > 2:
        errores.append(f"las escenas suman {total}s y el brief pide {brief['duracion_seg']}s")
    if len(esc) != brief.get("escenas", len(esc)):
        errores.append(f"hay {len(esc)} escenas y el brief pide {brief['escenas']}")

    unido = " ".join(e["texto_locucion"].strip() for e in esc)
    if palabras(unido) != palabras(data.get("locucion", "")):
        errores.append("'locucion' no coincide con la unión de los texto_locucion")

    for e in esc:
        n = len(palabras(e["texto_locucion"]))
        if n / e["duracion_seg"] > PALABRAS_POR_SEG_MAX:
            errores.append(f"escena {e['id']}: {n} palabras en {e['duracion_seg']}s, no entra")
        pi = e["prompt_imagen"].lower()
        if brand.get("nombre", "").lower() in pi.split():
            errores.append(f"escena {e['id']}: prompt_imagen menciona la marca (el texto va en edición)")
        if "sin texto" not in pi and "no text" not in pi:
            errores.append(f"escena {e['id']}: prompt_imagen debería decir 'sin texto'")

    todo = (unido + " " + " ".join(e["texto_pantalla"] for e in esc)).lower()
    for p in brand.get("prohibido", []):
        if p.lower() in palabras(todo):
            errores.append(f"aparece la palabra prohibida '{p}'")

    # hook en los primeros 2 s: la primera escena tiene que arrancar hablando
    if len(palabras(esc[0]["texto_locucion"])) < 3:
        errores.append("la escena 1 casi no tiene locución: falta el hook")
    return errores


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", required=True, type=Path)
    ap.add_argument("--prompt", action="store_true", help="imprimir el prompt para Claude")
    ap.add_argument("--shots", type=Path, help="shots.json escrito por Claude")
    ap.add_argument("--out", type=Path, help="carpeta de la corrida (se copia todo ahí)")
    args = ap.parse_args()

    b = load_yaml(args.brief)
    marca = load_yaml(ROOT / "marcas" / b["marca"] / "brand.yaml")

    if args.prompt:
        print(PROMPT.format(escenas=b["escenas"], duracion=b["duracion_seg"],
                            estilo=" ".join(b["estilo_visual"].split()),
                            prohibido=", ".join(marca.get("prohibido", [])),
                            brief=args.brief.read_text(encoding="utf-8")))
        return

    if not args.shots:
        sys.exit("Pasá --shots shots.json (o --prompt para ver el prompt)")
    data = json.loads(args.shots.read_text(encoding="utf-8"))
    errores = validar(data, b, marca)
    if errores:
        print("El guion no pasa la validación:")
        for e in errores:
            print("  -", e)
        sys.exit(1)
    print(f"Guion OK: {len(data['escenas'])} escenas, {len(palabras(data['locucion']))} palabras.")

    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        if args.shots.resolve() != (args.out / "shots.json").resolve():
            shutil.copy(args.shots, args.out / "shots.json")
        shutil.copy(args.brief, args.out / "brief.yaml")
        shutil.copy(ROOT / "marcas" / b["marca"] / "brand.yaml", args.out / "brand.yaml")


if __name__ == "__main__":
    main()
