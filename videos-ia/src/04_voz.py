"""Paso 4: locución en UNA sola toma con ElevenLabs → audio/voz.mp3 + audio/palabras.json.

- Aplica la pronunciación de brand.yaml (Cool → Cul) solo al texto que va a la voz.
- Pide los tiempos por carácter (endpoint with-timestamps) y arma:
    palabras.json  cada palabra tal como se ve en pantalla, con inicio/fin y escena
    escenas.json   inicio/fin de cada escena según la voz (para cortar los clips)
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
from pathlib import Path

import requests

from common import aplicar_pronunciacion, brand, brief, config, log_costo, shots

API = "https://api.elevenlabs.io/v1"


def tokens(texto: str) -> list[tuple[int, int]]:
    """Posiciones (inicio, fin) de cada palabra separada por espacios."""
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", texto)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--voice-id", help="pisa el voice_id de brand.yaml")
    ap.add_argument("--modelo", help="pisa voz.modelo de config.yaml")
    args = ap.parse_args()

    out: Path = args.out
    cfg = config()
    marca = brand(out)
    pron = marca.get("pronunciacion", {})
    voice_id = args.voice_id or brief(out).get("voice_id") or marca.get("voz", {}).get("voice_id")
    if not voice_id:
        sys.exit("Falta voz.voice_id en brand.yaml")
    modelo = args.modelo or cfg["voz"]["modelo"]

    esc = shots(out)["escenas"]
    visibles = [e["texto_locucion"].strip() for e in esc]
    habladas = [aplicar_pronunciacion(t, pron) for t in visibles]
    texto = " ".join(habladas)

    # Sin clave en el entorno se manda una de relleno: sirve cuando un proxy la inyecta.
    key = os.getenv("ELEVENLABS_API_KEY") or "proxy-injected"
    r = requests.post(f"{API}/text-to-speech/{voice_id}/with-timestamps",
                      headers={"xi-api-key": key, "Content-Type": "application/json"},
                      json={"text": texto, "model_id": modelo,
                            "voice_settings": cfg["voz"]["voice_settings"]},
                      timeout=300)
    if r.status_code != 200:
        sys.exit(f"ElevenLabs respondió {r.status_code}: {r.text[:300]}")
    data = r.json()
    audio = out / "audio"
    audio.mkdir(exist_ok=True)
    (audio / "voz.mp3").write_bytes(base64.b64decode(data["audio_base64"]))
    (audio / "texto_enviado_a_la_voz.txt").write_text(texto, encoding="utf-8")
    log_costo(out, "elevenlabs", f"locución {len(texto)} caracteres ({modelo})",
              len(texto) / 1000 * cfg["precios"]["elevenlabs_1k_caracteres"])

    al = data.get("normalized_alignment") or data["alignment"]
    al = data["alignment"] if len(data["alignment"]["characters"]) == len(texto) else al
    ini, fin = al["character_start_times_seconds"], al["character_end_times_seconds"]
    if len(ini) != len(texto):
        sys.exit("La alineación no coincide con el texto enviado; no puedo armar subtítulos exactos.")

    palabras, rangos, offset = [], [], 0
    for e, vis, hab in zip(esc, visibles, habladas):
        tv, th = vis.split(), tokens(hab)
        if len(tv) != len(th):
            sys.exit(f"Escena {e['id']}: la pronunciación cambió la cantidad de palabras")
        for palabra, (a, b) in zip(tv, th):
            palabras.append({"texto": palabra, "inicio": ini[offset + a], "fin": fin[offset + b - 1],
                             "escena": e["id"]})
        rangos.append({"id": e["id"], "inicio": ini[offset + th[0][0]], "fin": fin[offset + th[-1][1] - 1]})
        offset += len(hab) + 1

    (audio / "palabras.json").write_text(json.dumps(palabras, ensure_ascii=False, indent=1), encoding="utf-8")
    (audio / "escenas.json").write_text(json.dumps(rangos, indent=1), encoding="utf-8")
    total = fin[-1]
    print(f"Voz lista: audio/voz.mp3 ({total:.1f}s, modelo {modelo}).")
    print("⚠️  Escuchala completa antes de seguir: que diga bien la marca y no corte palabras.")


if __name__ == "__main__":
    main()
