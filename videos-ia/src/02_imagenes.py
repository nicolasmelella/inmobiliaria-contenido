"""Paso 2: imágenes de cada escena → img/N.png (1080x1920).

Motores (config.yaml → imagenes.motor):
  manual  poné tus imágenes en <out>/img/raw/N.png (o .jpg/.webp): de ChatGPT web, Hangar, fotos, etc.
  openai  genera con la Images API (necesita OPENAI_API_KEY)
  xai     genera con Grok Imagine (necesita XAI_API_KEY); registra el costo real que informa la API

Iteración con OpenAI:
  --opciones 3        genera 3 opciones baratas por escena en img/opciones/N_1.png ...
  --elegir 2=3        usa la opción 3 para la escena 2 (o pasá ninguna y genera la final en calidad alta)
"""
from __future__ import annotations

import argparse
import base64
import shutil
import sys
from pathlib import Path

import requests

from common import (ROOT, api_key, brand_dir, config, escenas, log_costo, out_arg,
                    recortar_vertical)

EXT = (".png", ".jpg", ".jpeg", ".webp")
OPENAI = "https://api.openai.com/v1"


def buscar_raw(raw: Path, n: int) -> Path | None:
    for ext in EXT:
        p = raw / f"{n}{ext}"
        if p.exists():
            return p
    return None


def openai_generar(prompt: str, calidad: str, cfg: dict, refs: list[Path], prueba: bool = False) -> bytes:
    headers = {"Authorization": f"Bearer {api_key('OPENAI_API_KEY')}"}
    modelo = cfg["modelo_prueba"] if prueba else cfg["modelo_final"]
    body = {"model": modelo, "prompt": prompt, "size": cfg["tamano"], "quality": calidad, "n": 1}
    if refs:  # ⚠️ endpoint de edición con imágenes de referencia
        files = [("image[]", (p.name, p.read_bytes(), "image/png")) for p in refs]
        r = requests.post(f"{OPENAI}/images/edits", headers=headers,
                          data={k: str(v) for k, v in body.items()}, files=files, timeout=300)
    else:
        r = requests.post(f"{OPENAI}/images/generations", headers=headers, json=body, timeout=300)
    if r.status_code != 200:
        sys.exit(f"OpenAI respondió {r.status_code}: {r.text[:300]}")
    return base64.b64decode(r.json()["data"][0]["b64_json"])


def xai_generar(prompt: str, cfg: dict) -> tuple[bytes, float]:
    r = requests.post("https://api.x.ai/v1/images/generations",
                      headers={"Authorization": f"Bearer {api_key('XAI_API_KEY')}"},
                      json={"model": cfg["modelo"], "prompt": prompt, "n": 1,
                            "response_format": "b64_json", "aspect_ratio": cfg.get("aspect_ratio", "9:16")},
                      timeout=300)
    if r.status_code != 200:
        sys.exit(f"xAI respondió {r.status_code}: {r.text[:300]}")
    usd = r.json().get("usage", {}).get("cost_in_usd_ticks", 0) / 1e10  # 1 tick = 1e-10 USD
    return base64.b64decode(r.json()["data"][0]["b64_json"]), usd


def encuadrar_foto(src: Path, dst: Path, enc: dict) -> None:
    """Recorta una foto real a 9:16 según encuadre {zoom, cx, cy} (cx/cy = centro, 0-1). Sin IA."""
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    W, H = im.size
    z, cx, cy = enc.get("zoom", 1.0), enc.get("cx", 0.5), enc.get("cy", 0.5)
    ch = min(H, W * 16 / 9) / z
    cw = ch * 9 / 16
    x0 = min(max(cx * W - cw / 2, 0), W - cw)
    y0 = min(max(cy * H - ch / 2, 0), H - ch)
    fr = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((1440, 2560), Image.LANCZOS)
    fr.save(dst)


def listar_modelos() -> None:
    r = requests.get(f"{OPENAI}/models", headers={"Authorization": f"Bearer {api_key('OPENAI_API_KEY')}"},
                     timeout=60)
    r.raise_for_status()
    for m in sorted(x["id"] for x in r.json()["data"] if "image" in x["id"]):
        print(m)


def main() -> None:
    ap = argparse.ArgumentParser()
    out_arg(ap)
    ap.add_argument("--opciones", type=int, default=0, help="N opciones baratas por escena")
    ap.add_argument("--elegir", action="append", default=[], help="escena=opción, ej. 2=3")
    ap.add_argument("--listar-modelos", action="store_true")
    args = ap.parse_args()

    if args.listar_modelos:
        return listar_modelos()

    cfg = config()["imagenes"]
    precios = config()["precios"]["openai_imagen"]
    out: Path = args.out
    raw, opc, img = out / "img" / "raw", out / "img" / "opciones", out / "img"
    for d in (raw, opc):
        d.mkdir(parents=True, exist_ok=True)
    elegidas = dict(e.split("=") for e in args.elegir)
    refs = sorted(p for p in (brand_dir(out) / "refs").glob("*") if p.suffix.lower() in EXT) \
        if cfg["openai"].get("usar_refs") else []

    faltan = []
    for e in escenas(out, args.solo_escena):
        n = e["id"]
        if e.get("foto"):  # foto real: solo encuadre, sin generación
            encuadrar_foto(ROOT / e["foto"], img / f"{n}.png", e.get("encuadre", {}))
            print(f"Escena {n}: img/{n}.png (foto real {Path(e['foto']).name})")
            continue
        if str(n) in elegidas:
            src = opc / f"{n}_{elegidas[str(n)]}.png"
            shutil.copy(src, raw / f"{n}.png")
        elif cfg["motor"] == "xai" and (not buscar_raw(raw, n) or args.solo_escena):
            datos, usd = xai_generar(e["prompt_imagen"], cfg["xai"])
            (raw / f"{n}.png").write_bytes(datos)
            log_costo(out, "xai", f"imagen escena {n} ({cfg['xai']['modelo']})", usd)
        elif cfg["motor"] == "openai" and (args.opciones or not buscar_raw(raw, n) or args.solo_escena):
            if args.opciones:
                q = cfg["openai"]["calidad_prueba"]
                for k in range(1, args.opciones + 1):
                    (opc / f"{n}_{k}.png").write_bytes(openai_generar(e["prompt_imagen"], q, cfg["openai"], refs, prueba=True))
                    log_costo(out, "openai", f"imagen escena {n} opción {k} ({q})", precios.get(q, 0))
                print(f"Escena {n}: {args.opciones} opciones en {opc}")
                continue
            q = cfg["openai"]["calidad_final"]
            (raw / f"{n}.png").write_bytes(openai_generar(e["prompt_imagen"], q, cfg["openai"], refs))
            log_costo(out, "openai", f"imagen escena {n} ({q})", precios.get(q, 0))

        src = buscar_raw(raw, n)
        if not src:
            faltan.append(n)
            continue
        recortar_vertical(src, img / f"{n}.png")
        print(f"Escena {n}: img/{n}.png listo")

    if faltan:
        print(f"\nFaltan imágenes para las escenas {faltan}. Ponelas en {raw}/N.png "
              "(prompts en shots.json → prompt_imagen) y volvé a correr este paso.")
        sys.exit(2)


if __name__ == "__main__":
    main()
