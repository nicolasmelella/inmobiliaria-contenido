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
  SINTÉTICO de respaldo del campo "local" (whoosh, tick, clic, conteo, acento, musica), hecho en el motor
  (numpy + ffmpeg): sin licencias de por medio. También: python3 motor/sonido.py local whoosh --segundos 0.9 --salida x.mp3.
  En el catálogo, --local fuerza el respaldo sin llamar a la API.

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


# ---------- respaldo sintético (numpy + ffmpeg, sin API) ----------
# Efectos diseñados (no senoidales puras): whoosh de ruido con filtro pasabanda que barre y paneo; tick/clic con
# transitorio de ruido + cuerpo con caída de tono; conteo = ráfaga de ticks; campanita con parciales inarmónicos
# de campana, cada uno con su decaimiento, y una reverb corta. Salen a 48 kHz estéreo, pico −1 dBFS: el nivel en
# el video lo pone "db" en el plan de armar.py. "musica" sigue siendo una cama de acordes con ffmpeg.
SR = 48000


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


def _svf_pasabanda(x, fc, q):
    """Filtro de estado variable (Chamberlin) con frecuencia de corte que cambia muestra a muestra."""
    import numpy as np
    f = 2 * np.sin(np.pi * np.clip(fc, 20, SR / 6) / SR)
    amort = 1.0 / q
    y = np.empty_like(x)
    lp = bp = 0.0
    for i in range(len(x)):
        hp = x[i] - lp - amort * bp
        bp += f[i] * hp
        lp += f[i] * bp
        y[i] = bp
    return y


def _pasabajos(x, fc, orden=2):
    """Pasabajos sin fase (por FFT) con la respuesta de un Butterworth de ese orden. x: (n,) o (n, canales)."""
    import numpy as np
    n = x.shape[0]
    f = np.fft.rfftfreq(n, 1 / SR)
    h = 1 / np.sqrt(1 + (f / fc) ** (2 * orden))
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (h[:, None] if x.ndim > 1 else h), n=n, axis=0)


def _reverb(st, dur=0.45, mezcla=0.18, semilla=5):
    """Reverb corta (sala chica): convolución con ruido que decae (-60 dB en "dur" s), distinto por canal."""
    import numpy as np
    r = np.random.default_rng(semilla)
    m = int(SR * dur)
    tt = np.arange(m) / SR
    caida = np.exp(-6.9 * tt / dur) * np.minimum(1, tt / 0.004)
    out = np.empty_like(st)
    for c in range(st.shape[1]):
        ir = _pasabajos(r.standard_normal(m) * caida, 5000, 1)
        ir /= np.sqrt((ir ** 2).sum())
        k = st.shape[0] + m - 1
        mojado = np.fft.irfft(np.fft.rfft(st[:, c], k) * np.fft.rfft(ir, k), k)[: st.shape[0]]
        out[:, c] = st[:, c] + mezcla * mojado
    return out


def _eco(st, taps):
    """Reflexiones tempranas (sala chica): taps = [(ms, ganancia), ...]; el canal derecho va levemente corrido."""
    import numpy as np
    out = st.copy()
    for ms, g in taps:
        for c, extra in ((0, 0), (1, 0.37)):
            k = int(SR * (ms + extra * ms * 0.1) / 1000)
            out[k:, c] += st[:-k or None, 1 - c] * g if k else 0
    return out


def _guardar_np(st, salida, reverb=None):
    """st: array (n, 2) float. Aplica las reflexiones (reverb = taps de _eco), normaliza a −1 dBFS de pico
    y guarda mp3 48 kHz estéreo."""
    import subprocess
    import tempfile
    import wave
    import numpy as np
    if reverb:
        st = _eco(st, reverb)
    st = st / max(np.abs(st).max(), 1e-9) * 10 ** (-1 / 20)
    Path(salida).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "x.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((st * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ar", str(SR), "-ac", "2",
                        "-c:a", "libmp3lame", "-b:a", "256k", str(salida)], check=True)
    print(f"OK (sintético) -> {salida}")


def _env(n, ataque, caida):
    """Envolvente exponencial: subida en "ataque" s y caída con constante "caida" s."""
    import numpy as np
    t = np.arange(n) / SR
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-np.maximum(t - ataque, 0) / caida)


def _tick(d, f0=1700, f1=1100, brillo=1.0, semilla=1):
    """Tick/clic corto: transitorio de ruido pasaaltos (1–2 ms) + cuerpo senoidal con caída de tono (~10 ms)."""
    import numpy as np
    rng = np.random.default_rng(semilla)
    n = int(SR * d)
    t = np.arange(n) / SR
    ruido = np.diff(rng.standard_normal(n + 1))  # pasaaltos simple
    trans = ruido * _env(n, 0.0004, 0.0016) * 0.35 * brillo
    fase = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / 0.006)) / SR
    cuerpo = np.sin(fase) * _env(n, 0.0008, 0.011)
    sub = np.sin(2 * np.pi * f1 / 2 * t) * _env(n, 0.001, 0.02) * 0.25
    return trans + cuerpo + sub


def local(tipo, segundos, salida):
    import numpy as np
    d = float(segundos or 1)
    n = int(SR * d)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    if tipo == "whoosh":  # aire que pasa: ruido con pasabanda que barre de grave a agudo, paneo izq. -> der.
        pico = 0.72  # asimétrico: sube lento hasta el 72 % y cae rápido (se siente que "llega" y se corta)
        u = t / d
        fc = 260 * (3200 / 260) ** np.clip(u / pico, 0, 1) * np.where(u > pico, 1 - 0.35 * (u - pico) / (1 - pico), 1)
        sube = np.clip(u / pico, 0, 1)
        env = np.where(u < pico, sube ** 2.6 * (3 - 2 * sube), np.exp(-(u - pico) / 0.055))
        capas = []
        for c, sem in ((0, 11), (1, 12)):  # ruido distinto por canal = ancho estéreo
            x = np.random.default_rng(sem).standard_normal(n)
            capas.append(_svf_pasabanda(_svf_pasabanda(x, fc * (1 + 0.04 * c), 1.4), fc * (1 + 0.04 * c), 1.4))
        cuerpo = _svf_pasabanda(_svf_pasabanda(rng.standard_normal(n), fc * 0.45, 0.9), fc * 0.45, 0.9)  # aire grave
        capas = [x / np.abs(x).max() for x in capas]
        cuerpo = cuerpo / np.abs(cuerpo).max() * 0.55
        pan = np.clip(0.15 + 0.7 * u, 0, 1)
        izq = (capas[0] * 0.8 + cuerpo) * env * np.cos(pan * np.pi / 2)
        der = (capas[1] * 0.8 + cuerpo) * env * np.sin(pan * np.pi / 2)
        st = _pasabajos(np.stack([izq, der], 1), 9000, 2)  # sin el siseo de arriba de 9 kHz
        _guardar_np(st, salida, [(23, 0.22), (41, 0.14)])
    elif tipo in ("clic", "tick"):
        x = _tick(d, 1500, 950, 0.8) if tipo == "clic" else _tick(d, 2300, 1600, 1.1)
        x2 = np.concatenate([np.zeros(int(SR * 0.0007)), x])[:n] * 0.92  # leve desfase: no suena "al medio" seco
        _guardar_np(np.stack([x, x2], 1), salida, [(17, 0.18)])
    elif tipo == "conteo":  # contador que gira: ticks cada ~55 ms que se apagan, con variación de tono
        x = np.zeros(n)
        k = 0
        while (ini := int(SR * k * 0.055)) < n - int(SR * 0.03):
            tk = _tick(0.04, 2200 + 120 * (k % 3), 1500, 1.0, semilla=k + 3)
            fin = min(n, ini + len(tk))
            x[ini:fin] += tk[:fin - ini] * (0.55 + 0.45 * np.exp(-k / 6)) * (1 - 0.6 * ini / n)
            k += 1
        _guardar_np(np.stack([x, np.roll(x, 30) * 0.9], 1), salida, [(19, 0.18)])
    elif tipo == "acento":  # campanita: dos golpes (do5 y sol5: grave, no suena a notificación), parciales de campana con su propio decaimiento
        def campana(f0, amp, retardo, semilla):
            r = np.random.default_rng(semilla)
            tt = np.maximum(t - retardo, 0)
            on = (t >= retardo)
            parciales = [(1.0, 1.0, 1.25), (2.0, 0.45, 0.8), (2.76, 0.32, 0.55), (4.07, 0.18, 0.32),
                         (5.40, 0.10, 0.22), (8.93, 0.05, 0.12)]
            s = np.zeros(n)
            for ratio, a, tau in parciales:
                f = f0 * ratio * (1 + r.uniform(-0.002, 0.002))
                s += a * np.sin(2 * np.pi * f * tt + r.uniform(0, 6.28)) * np.exp(-tt / tau)
            s += 0.25 * np.sin(2 * np.pi * f0 * 0.5 * tt) * np.exp(-tt / 0.6)  # calidez (octava abajo)
            ataque = np.minimum(1, tt / 0.003)
            golpe = np.diff(r.standard_normal(n + 1)) * np.exp(-tt / 0.003) * 0.08  # el "toc" del badajo
            return (s * ataque + golpe) * on * amp
        a1 = campana(523.25, 1.0, 0.0, 1)
        a2 = campana(784.0, 0.8, 0.11, 2)
        izq = a1 * 0.95 + a2 * 0.65
        der = a1 * 0.75 + a2 * 0.95
        fade = np.minimum(1, (d - t) / (0.25 * d))
        st = _pasabajos(np.stack([izq, der], 1), 7000, 2)  # sin el brillo de "notificación"
        st = _reverb(st, 0.5, 0.22) * fade[:, None]  # sala corta: cola natural, no eco
        _guardar_np(st, salida, [(47, 0.20), (79, 0.14), (113, 0.10)])
    elif tipo == "musica":  # cama ambiental: Cmaj9 - Am9 - Fmaj9 - G6, 8 s cada uno, en bucle
        acordes = [[130.81, 196.00, 246.94, 293.66], [110.00, 164.81, 196.00, 246.94],
                   [87.31, 130.81, 164.81, 196.00], [98.00, 146.83, 196.00, 246.94]]
        m = max(1, round(d / 8))
        partes = [f"aevalsrc='{_acorde(acordes[i % 4], 8.6)}':d=8.6[c{i}]" for i in range(m)]
        cadena, prev = [], "[c0]"
        for i in range(1, m):  # cada acorde se funde con el siguiente
            cadena.append(f"{prev}[c{i}]acrossfade=d=0.6[x{i}]")
            prev = f"[x{i}]"
        _ff(";".join(partes + cadena + [f"{prev}lowpass=f=1800,aecho=0.8:0.7:180|360:0.3|0.2,volume=1.4"]), salida, d)
        return "sintético (ffmpeg)"
    else:
        sys.exit(f"tipo sintético desconocido: {tipo}")
    return "sintético (numpy v4)"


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
    lo = sub.add_parser("local", help="un efecto sintético sin API")
    lo.add_argument("tipo", choices=["whoosh", "tick", "clic", "conteo", "acento", "musica"])
    lo.add_argument("--segundos", type=float, default=1.0)
    lo.add_argument("--salida", required=True)
    c = sub.add_parser("catalogo")
    c.add_argument("json")
    c.add_argument("--carpeta", required=True)
    c.add_argument("--rehacer", action="store_true", help="regenera aunque el archivo ya exista")
    c.add_argument("--local", action="store_true", help="usa el respaldo sintético sin llamar a la API")
    a = ap.parse_args()

    if a.modo == "musica":
        print("endpoint:", musica(a.prompt, a.segundos, a.salida))
    elif a.modo == "local":
        print("origen:", local(a.tipo, a.segundos, a.salida))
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
