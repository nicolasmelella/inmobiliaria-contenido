#!/usr/bin/env python3
"""Acorta las pausas largas de una locución y reajusta los tiempos que dependían de ella.

Uso:
  # 1) acortar: cada silencio de más de --max s (0.35) queda en --pausa s (0.3). Deja <salida>.cortes.json.
  python3 motor/pausas.py acortar trabajo/voz.mp3 trabajo/voz_corta.mp3 [--max 0.35] [--pausa 0.3] [--umbral -22]

  # 2) reajustar tiempos ya alineados a la voz vieja (opcional: si después corrés Whisper sobre la voz nueva, los
  #    palabras.json salen bien solos; esto sirve para el plan y las escenas, que se habían alineado a mano)
  python3 motor/pausas.py remapear trabajo/voz_corta.cortes.json [--palabras palabras.json] [--plan plan.json]
         [--escenas escenas.json]

También desde voz.py: python3 motor/voz.py --texto ... --salida trabajo/voz.mp3 --acortar-pausas

Orden recomendado: voz -> acortar -> transcribir (Whisper sobre la voz corta) -> subtítulos -> plan. Así Whisper ya
alinea contra el audio final.

Cómo detecta las pausas: nivel RMS en ventanas de 10 ms; es silencio lo que queda --umbral dB por debajo del nivel de
la voz (percentil 95 de las ventanas; con ElevenLabs, -22 dB ≈ -35 dBFS). De cada pausa larga se conserva la mitad de
--pausa al principio y la mitad al final (no se comen colas de consonantes ni respiraciones de arranque) y se une
con un fundido cruzado de 15 ms. Los silencios del principio y del final no se tocan.

remapear: en palabras.json corre "inicio"/"fin"; en el plan, "dur" de cada escena y "t" de "efectos"; en las escenas
(motor/escenas), "dur" de cada escena y todo "t" o "t_*" >= 0 (relativos a su escena: se pasan a tiempo absoluto, se
corren y se vuelven a relativos). Los valores negativos (-1 = visible desde el cuadro 0) y las duraciones de las
animaciones no se tocan. Escribe en el mismo archivo.
"""
import argparse
import bisect
import json
import subprocess
import sys
from pathlib import Path

VENTANA = 0.01  # s
FUNDIDO = 0.015  # s


def leer(ruta, sr=44100):
    import numpy as np
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                           check=True, capture_output=True).stdout
    return np.frombuffer(crudo, np.float32).copy()


def escribir(x, sr, ruta):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    codec = ["-c:a", "libmp3lame", "-b:a", "192k"] if ruta.suffix.lower() == ".mp3" else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", *codec, str(ruta)],
                   input=x.astype("float32").tobytes(), check=True)


def pausas(x, sr, umbral_rel=-22.0):
    """Silencios internos [(inicio, fin)] en segundos."""
    import numpy as np
    n = int(sr * VENTANA)
    f = x[: len(x) // n * n].reshape(-1, n)
    db = 10 * np.log10((f.astype("float64") ** 2).mean(1) + 1e-12)
    umbral = np.percentile(db, 95) + umbral_rel
    sil = db < umbral
    res, k = [], 0
    while k < len(sil):
        if sil[k]:
            j = k
            while j < len(sil) and sil[j]:
                j += 1
            if k > 0 and j < len(sil):  # solo internos
                res.append((k * VENTANA, j * VENTANA))
            k = j
        else:
            k += 1
    return res


def acortar(entrada, salida, maximo=0.35, pausa=0.3, umbral=-22.0, sr=44100):
    """Acorta las pausas > maximo a pausa. Devuelve (cortes, segundos_ahorrados). Escribe salida y salida.cortes.json."""
    import numpy as np
    x = leer(entrada, sr)
    cortes = []
    for a, b in pausas(x, sr, umbral):
        if b - a > maximo:
            cortes.append({"t": round(a + pausa / 2, 4), "quitado": round((b - a) - pausa, 4)})
    nf = int(FUNDIDO * sr)
    trozos, pos = [], 0
    rampa = np.linspace(0, 1, nf, dtype=np.float32)
    for c in cortes:
        i0, i1 = int(c["t"] * sr), int((c["t"] + c["quitado"]) * sr)
        a = x[pos:i0 + nf].copy()
        b = x[i1:i1 + nf]
        a[-nf:] = a[-nf:] * (1 - rampa) + b * rampa  # fundido cruzado en la unión
        trozos.append(a)
        pos = i1 + nf
    trozos.append(x[pos:])
    y = np.concatenate(trozos)
    escribir(y, sr, salida)
    ahorro = sum(c["quitado"] for c in cortes)
    info = {"origen": str(entrada), "max": maximo, "pausa": pausa, "umbral": umbral,
            "duracion_antes": round(len(x) / sr, 3), "duracion_despues": round(len(y) / sr, 3), "cortes": cortes}
    Path(salida).with_suffix(".cortes.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return cortes, ahorro, info


class Mapa:
    """Tiempo de la voz vieja -> tiempo de la voz corta."""

    def __init__(self, cortes):
        self.c = sorted(cortes, key=lambda c: c["t"])
        self.t = [c["t"] for c in self.c]

    def __call__(self, t):
        out = t
        for c in self.c[: bisect.bisect_right(self.t, t)]:
            out -= min(c["quitado"], t - c["t"])  # dentro de un corte: queda pegado a la unión
        return round(out, 3)


def _remapear_t(obj, inicio_viejo, inicio_nuevo, m):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if (k == "t" or k.startswith("t_")) and isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0:
                obj[k] = round(m(inicio_viejo + v) - inicio_nuevo, 2)
            else:
                _remapear_t(v, inicio_viejo, inicio_nuevo, m)
    elif isinstance(obj, list):
        for v in obj:
            _remapear_t(v, inicio_viejo, inicio_nuevo, m)


def remapear_escenas(escenas, m, relativos=False):
    """Recalcula "dur" de cada escena (y, si relativos, sus t/t_*) con los cortes."""
    viejo = 0.0
    for e in escenas:
        d = float(e["dur"])
        ini_n, fin_n = m(viejo), m(viejo + d)
        if relativos:
            _remapear_t(e, viejo, ini_n, m)  # "dur" no es un t: no se toca acá
        e["dur"] = round(fin_n - ini_n, 2)
        viejo += d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("acortar")
    a1.add_argument("entrada")
    a1.add_argument("salida")
    a1.add_argument("--max", type=float, default=0.35, help="pausas más largas que esto se acortan (s)")
    a1.add_argument("--pausa", type=float, default=0.3, help="largo al que quedan (s)")
    a1.add_argument("--umbral", type=float, default=-22.0, help="dB por debajo del nivel de la voz que cuentan como silencio")
    a2 = sub.add_parser("remapear")
    a2.add_argument("cortes")
    a2.add_argument("--palabras")
    a2.add_argument("--plan")
    a2.add_argument("--escenas")
    a = ap.parse_args()

    if a.cmd == "acortar":
        cortes, ahorro, info = acortar(a.entrada, a.salida, a.max, a.pausa, a.umbral)
        print(f"OK pausas: {len(cortes)} acortadas, -{ahorro:.2f} s ({info['duracion_antes']:.2f} -> "
              f"{info['duracion_despues']:.2f} s) -> {a.salida} (+ {Path(a.salida).with_suffix('.cortes.json')})")
        return

    info = json.loads(Path(a.cortes).read_text(encoding="utf-8"))
    m = Mapa(info["cortes"])
    if not (a.palabras or a.plan or a.escenas):
        sys.exit("Nada para remapear: --palabras, --plan y/o --escenas")
    if a.palabras:
        p = json.loads(Path(a.palabras).read_text(encoding="utf-8"))
        for w in p:
            w["inicio"], w["fin"] = m(w["inicio"]), m(w["fin"])
        Path(a.palabras).write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"OK {a.palabras} ({len(p)} palabras)")
    if a.plan:
        p = json.loads(Path(a.plan).read_text(encoding="utf-8"))
        remapear_escenas(p["escenas"], m)
        for ef in p.get("efectos") or []:
            ef["t"] = m(float(ef["t"]))
        Path(a.plan).write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK {a.plan}: escenas {[e['dur'] for e in p['escenas']]}")
    if a.escenas:
        p = json.loads(Path(a.escenas).read_text(encoding="utf-8"))
        remapear_escenas(p["escenas"], m, relativos=True)
        Path(a.escenas).write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK {a.escenas}: escenas {[e['dur'] for e in p['escenas']]}")


if __name__ == "__main__":
    main()
