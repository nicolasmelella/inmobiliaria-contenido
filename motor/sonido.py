#!/usr/bin/env python3
"""Música de fondo y efectos de sonido con ElevenLabs, para usarlos en armar.py ("musica" y "efectos").

Uso:
  python3 motor/sonido.py musica --prompt "..." --segundos 60 --salida trabajo/x/musica.mp3
  python3 motor/sonido.py efecto --prompt "..." --segundos 1.2 --salida trabajo/x/whoosh.mp3 [--influencia 0.6]
  python3 motor/sonido.py catalogo piezas/<pieza>/sonidos.json --carpeta trabajo/<pieza>/sonidos [--rehacer]

- musica: POST /v1/music (instrumental). Si el plan de ElevenLabs no tiene música, prueba un loop instrumental con
  /v1/sound-generation (máx. 30 s; armar.py lo repite en bucle) y avisa.
- efecto: POST /v1/sound-generation (0,5 a 30 s).
- catalogo: genera lo que falte de un JSON {"musica": {"prompt", "segundos", "local"?}, "efectos": {"id": {"prompt",
  "segundos", "influencia"?, "local"?}}} -> <carpeta>/musica.mp3 y <carpeta>/<id>.mp3, y anota en
  <carpeta>/origen.json con qué se hizo cada uno. Los prompts quedan en el repo (el JSON) para poder regenerarlos;
  los .mp3 no se commitean. Catálogo de prompts: motor/sonidos.md.
- Si la clave de ElevenLabs no tiene permiso (401: music_generation / sound_generation), el catálogo usa el sonido
  SINTÉTICO de respaldo del campo "local" (whoosh, conteo, clic, acento, musica), hecho con ffmpeg: discreto,
  sin licencias de por medio. --local fuerza el respaldo sin llamar a la API.

Necesita ELEVENLABS_API_KEY (en .env o en el entorno; en la nube la inyecta el proxy).
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import cargar_env  # noqa: E402

API = "https://api.elevenlabs.io/v1"


def pedir(ruta, cuerpo):
    clave = os.environ.get("ELEVENLABS_API_KEY")
    if not clave:
        sys.exit("Falta ELEVENLABS_API_KEY en .env")
    req = urllib.request.Request(f"{API}/{ruta}", data=json.dumps(cuerpo).encode(), method="POST",
                                 headers={"xi-api-key": clave, "Content-Type": "application/json",
                                          "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def guardar(audio, salida):
    Path(salida).parent.mkdir(parents=True, exist_ok=True)
    Path(salida).write_bytes(audio)
    print(f"OK -> {salida} ({len(audio) // 1024} KB)")


def efecto(prompt, segundos, salida, influencia=0.5):
    cuerpo = {"text": prompt, "prompt_influence": influencia}
    if segundos:
        cuerpo["duration_seconds"] = max(0.5, min(30.0, float(segundos)))
    guardar(pedir("sound-generation?output_format=mp3_44100_128", cuerpo), salida)
    return "sound-generation"


def musica(prompt, segundos, salida):
    try:
        audio = pedir("music?output_format=mp3_44100_128",
                      {"prompt": prompt, "music_length_ms": int(float(segundos) * 1000), "force_instrumental": True})
        guardar(audio, salida)
        return "music"
    except urllib.error.HTTPError as e:
        detalle = e.read()[:300].decode(errors="replace")
        print(f"AVISO /v1/music no disponible ({e.code}: {detalle}); pruebo un loop con /v1/sound-generation",
              file=sys.stderr)
        efecto(f"{prompt}. Seamless instrumental music loop, no vocals.", min(30.0, float(segundos)), salida, 0.4)
        return "sound-generation (loop)"  # si esto también da 401, el catálogo cae al respaldo sintético


# ---------- respaldo sintético (ffmpeg, sin API) ----------
def _ff(filtro, salida, d):
    import subprocess
    Path(salida).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-filter_complex", filtro, "-t", f"{d:.3f}", "-ar", "44100",
                    "-ac", "2", "-b:a", "160k", str(salida)], check=True)
    print(f"OK (sintético) -> {salida}")


def _acorde(freqs, d):
    """Pad suave: senos (con una octava abajo) que entran y salen despacio."""
    voces = "+".join(f"0.16*sin(2*PI*{f}*t)+0.05*sin(2*PI*{f * 2.001}*t)" for f in freqs)
    return f"({voces})*min(1,t/1.6)*min(1,({d}-t)/1.6)"


def local(tipo, segundos, salida):
    d = float(segundos or 1)
    if tipo == "whoosh":  # ruido rosa filtrado con envolvente: aire que pasa
        _ff(f"anoisesrc=c=pink:d={d}:a=0.5,highpass=f=350,lowpass=f=3200,"
            f"afade=t=in:d={d * .45:.2f}:curve=qsin,afade=t=out:st={d * .45:.2f}:d={d * .55:.2f}:curve=qsin,volume=0.7",
            salida, d)
    elif tipo == "conteo":  # tics rápidos y apagados
        _ff(f"aevalsrc='0.35*sin(2*PI*2100*t)*exp(-70*mod(t,0.065))':d={d},lowpass=f=5000,"
            f"afade=t=out:st={d * .6:.2f}:d={d * .4:.2f}", salida, d)
    elif tipo == "clic":
        _ff(f"aevalsrc='0.55*sin(2*PI*1400*t)*exp(-80*t)+0.25*sin(2*PI*2800*t)*exp(-120*t)':d={d}", salida, d)
    elif tipo == "acento":  # campanita cálida (la mayor) con cola
        _ff(f"aevalsrc='0.26*sin(2*PI*880*t)*exp(-2.4*t)+0.18*sin(2*PI*1108.7*t)*exp(-2.8*t)+"
            f"0.14*sin(2*PI*1318.5*t)*exp(-3.2*t)+0.06*sin(2*PI*1760*t)*exp(-4*t)':d={d},"
            f"aecho=0.8:0.6:60|120:0.25|0.15,afade=t=out:st={d * .7:.2f}:d={d * .3:.2f}", salida, d)
    elif tipo == "musica":  # cama ambiental: Cmaj9 - Am9 - Fmaj9 - G6, 8 s cada uno, en bucle
        acordes = [[130.81, 196.00, 246.94, 293.66], [110.00, 164.81, 196.00, 246.94],
                   [87.31, 130.81, 164.81, 196.00], [98.00, 146.83, 196.00, 246.94]]
        n = max(1, round(d / 8))
        partes = [f"aevalsrc='{_acorde(acordes[i % 4], 8.6)}':d=8.6[c{i}]" for i in range(n)]
        cadena, prev = [], "[c0]"
        for i in range(1, n):  # cada acorde se funde con el siguiente
            cadena.append(f"{prev}[c{i}]acrossfade=d=0.6[x{i}]")
            prev = f"[x{i}]"
        _ff(";".join(partes + cadena + [f"{prev}lowpass=f=1800,aecho=0.8:0.7:180|360:0.3|0.2,volume=1.4"]), salida, d)
    else:
        sys.exit(f"tipo sintético desconocido: {tipo}")
    return "sintético (ffmpeg)"


def main():
    cargar_env()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="modo", required=True)
    m = sub.add_parser("musica")
    m.add_argument("--prompt", required=True)
    m.add_argument("--segundos", type=float, default=60)
    m.add_argument("--salida", required=True)
    e = sub.add_parser("efecto")
    e.add_argument("--prompt", required=True)
    e.add_argument("--segundos", type=float)
    e.add_argument("--influencia", type=float, default=0.5)
    e.add_argument("--salida", required=True)
    c = sub.add_parser("catalogo")
    c.add_argument("json")
    c.add_argument("--carpeta", required=True)
    c.add_argument("--rehacer", action="store_true", help="regenera aunque el archivo ya exista")
    c.add_argument("--local", action="store_true", help="usa el respaldo sintético sin llamar a la API")
    a = ap.parse_args()

    if a.modo == "musica":
        print("endpoint:", musica(a.prompt, a.segundos, a.salida))
    elif a.modo == "efecto":
        print("endpoint:", efecto(a.prompt, a.segundos, a.salida, a.influencia))
    else:
        cat = json.loads(Path(a.json).read_text(encoding="utf-8"))
        carpeta = Path(a.carpeta)
        reg = carpeta / "origen.json"
        origen = json.loads(reg.read_text()) if reg.exists() else {}

        def hacer(nombre, x, fn):
            out = carpeta / f"{nombre}.mp3"
            if out.exists() and not a.rehacer:
                return
            if not a.local:
                try:
                    origen[nombre] = fn(out)
                    return
                except urllib.error.HTTPError as e:
                    print(f"AVISO {nombre}: ElevenLabs respondió {e.code} ({e.read()[:160].decode(errors='replace')})",
                          file=sys.stderr)
            if not x.get("local"):
                sys.exit(f"{nombre}: sin API y sin respaldo \"local\" en el catálogo")
            origen[nombre] = local(x["local"], x.get("segundos"), out)

        if cat.get("musica"):
            x = cat["musica"]
            hacer("musica", x, lambda out: musica(x["prompt"], x.get("segundos", 60), out))
        for nombre, x in (cat.get("efectos") or {}).items():
            hacer(nombre, x, lambda out, x=x: efecto(x["prompt"], x.get("segundos"), out, x.get("influencia", 0.5)))
        carpeta.mkdir(parents=True, exist_ok=True)
        reg.write_text(json.dumps(origen, ensure_ascii=False, indent=2))
        for k, v in origen.items():
            print(f"  {k}: {v}")

if __name__ == "__main__":
    main()
