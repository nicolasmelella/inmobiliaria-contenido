"""Paso 3: animar cada imagen → clips/N.mp4.

Motores (config.yaml → videos.motor, o --motor):
  kenburns  zoom/paneo lento con ffmpeg. Gratis e instantáneo.
  grok      Grok Imagine image-to-video (necesita XAI_API_KEY). Asincrónico: POST + polling.
  --final   con grok usa el modelo final (1.5); sin --final usa lite (más barato)
"""
from __future__ import annotations

import argparse
import base64
import math
import sys
import time
from pathlib import Path

import requests

from common import api_key, config, escenas, ffmpeg, log_costo, out_arg

XAI = "https://api.x.ai/v1"

# Movimientos alternados para que no todas las escenas hagan lo mismo.
KB_MOVES = [
    "z='min(zoom+0.0009,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",           # zoom in centro
    "z='1.12':x='(iw-iw/zoom)*on/{f}':y='ih/2-(ih/zoom/2)'",                         # paneo izq→der
    "z='max(1.15-0.0009*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",          # zoom out
    "z='1.12':x='(iw-iw/zoom)*(1-on/{f})':y='ih/2-(ih/zoom/2)'",                     # paneo der→izq
]


# Movimientos con nombre, con aceleración suave (smoothstep). E = progreso 0→1.
_E = "(min(on/{f},1)*min(on/{f},1)*(3-2*min(on/{f},1)))"
MOVES = {
    "push_in": "z='1+{a}*{E}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
    "pull_out": "z='1+{a}-{a}*{E}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
    "pan_der": "z='1+{a}':x='(iw-iw/zoom)*{E}':y='ih/2-(ih/zoom/2)'",
    "pan_izq": "z='1+{a}':x='(iw-iw/zoom)*(1-{E})':y='ih/2-(ih/zoom/2)'",
    "tilt_arriba": "z='1+{a}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-{E})'",
    "tilt_abajo": "z='1+{a}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*{E}'",
    "deriva": "z='1+{a}*0.5+{a}*0.5*{E}':x='(iw-iw/zoom)*(0.35+0.3*{E})':y='ih/2-(ih/zoom/2)'",
}


def kenburns(img: Path, dst: Path, seg: float, idx: int, fps: int,
             movimiento: str | None = None, amplitud: float = 0.10) -> None:
    frames = int(seg * fps)
    if movimiento:
        move = MOVES[movimiento].format(a=amplitud, E=_E.format(f=frames))
    else:
        move = KB_MOVES[idx % len(KB_MOVES)].format(f=frames)
    ffmpeg("-loop", "1", "-i", str(img), "-t", f"{seg}", "-vf",
           f"scale=2160:3840,zoompan={move}:d={frames}:s=1080x1920:fps={fps},format=yuv420p",
           "-c:v", "libx264", "-crf", "18", "-an", str(dst))


def _buscar_url(d) -> str | None:
    """Busca la URL del video en la respuesta, venga donde venga (⚠️ campo exacto sin verificar)."""
    if isinstance(d, dict):
        for k, v in d.items():
            if k == "url" and isinstance(v, str) and v.startswith("http"):
                return v
            u = _buscar_url(v)
            if u:
                return u
    if isinstance(d, list):
        for v in d:
            u = _buscar_url(v)
            if u:
                return u
    return None


def grok(img: Path, prompt: str, dst: Path, seg: int, modelo: str, cfg: dict) -> None:
    headers = {"Authorization": f"Bearer {api_key('XAI_API_KEY')}"}
    data_uri = "data:image/png;base64," + base64.b64encode(img.read_bytes()).decode()
    # resolution: por defecto la API genera en 480p. generate_audio: la voz y la música van aparte.
    body = {"model": modelo, "prompt": prompt, "image": {"url": data_uri}, "duration": seg,
            "resolution": cfg.get("resolucion", "720p"), "generate_audio": False}  # "image" ⚠️ forma sin verificar en la doc
    r = requests.post(f"{XAI}/videos/generations", headers=headers, json=body, timeout=120)
    if r.status_code >= 300:
        raise RuntimeError(f"xAI respondió {r.status_code}: {r.text[:300]}")
    req_id = r.json().get("request_id") or r.json().get("id")
    inicio = time.time()
    while time.time() - inicio < cfg["timeout_seg"]:
        time.sleep(cfg["polling_seg"])
        s = requests.get(f"{XAI}/videos/{req_id}", headers=headers, timeout=60)
        s.raise_for_status()
        d = s.json()
        estado = str(d.get("status", "")).lower()
        if estado in ("failed", "error", "expired"):
            raise RuntimeError(f"generación fallida: {str(d)[:300]}")
        url = _buscar_url(d)
        if url and estado not in ("pending", "processing", "queued", "in_progress"):
            dst.write_bytes(requests.get(url, timeout=300).content)
            return
    raise RuntimeError("timeout esperando el video")


def duraciones_por_voz(out: Path) -> dict[int, float]:
    """Duración de cada escena según la voz (misma regla que 05_edicion). Vacío si no hay voz."""
    p = out / "audio" / "escenas.json"
    if not p.exists():
        return {}
    import json
    t = json.loads(p.read_text())
    res = {}
    for i, r in enumerate(t):
        ini = 0.0 if i == 0 else r["inicio"]
        fin = t[i + 1]["inicio"] if i + 1 < len(t) else r["fin"] + config()["edicion"]["cola_final_seg"]
        res[r["id"]] = fin - ini
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    out_arg(ap)
    ap.add_argument("--motor", choices=["kenburns", "grok"])
    ap.add_argument("--final", action="store_true", help="grok: usar el modelo final (no lite)")
    args = ap.parse_args()

    cfg = config()
    vcfg = cfg["videos"]
    motor = args.motor or vcfg["motor"]
    out: Path = args.out
    (out / "clips").mkdir(exist_ok=True)
    voz = duraciones_por_voz(out)

    for e in escenas(out, args.solo_escena):
        n = e["id"]
        img = out / "img" / f"{n}.png"
        if not img.exists():
            sys.exit(f"Falta img/{n}.png: corré antes el paso 2")
        seg = e["duracion_seg"] + vcfg["segundos_extra"]
        if motor == "kenburns" and n in voz:  # con la voz ya generada, el clip dura lo que dura su frase
            seg = round(voz[n] + cfg["edicion"].get("fundido_seg", 0) + 0.3, 2)
        dst = out / "clips" / f"{n}.mp4"

        if motor == "kenburns":
            kenburns(img, dst, seg, n - 1, cfg["edicion"]["fps"], e.get("movimiento"), e.get("amplitud", 0.10))
            print(f"Escena {n}: clips/{n}.mp4 (Ken Burns, {seg}s)")
            continue

        g = vcfg["grok"]
        modelo = g["modelo_final"] if args.final else g["modelo_prueba"]
        seg = min(math.ceil(seg), g["duracion_max"])
        for intento in range(1, g["reintentos"] + 2):
            try:
                grok(img, e["prompt_video"], dst, seg, modelo, g)
                precio = cfg["precios"]["grok_video_seg"].get(modelo, 0) * seg
                log_costo(out, "xai", f"video escena {n} {modelo} {seg}s", precio)
                print(f"Escena {n}: clips/{n}.mp4 ({modelo}, {seg}s)")
                break
            except Exception as err:  # noqa: BLE001
                log_costo(out, "xai", f"video escena {n} intento {intento} FALLÓ", 0)
                print(f"Escena {n}, intento {intento}: {err}")
        else:
            sys.exit(f"Escena {n}: falló después de {g['reintentos'] + 1} intentos. Revisá el prompt o la imagen.")


if __name__ == "__main__":
    main()
