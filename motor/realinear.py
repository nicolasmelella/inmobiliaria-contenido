#!/usr/bin/env python3
"""Realinea plan y escenas a una voz NUEVA (otra toma u otra voz con el mismo texto), palabra por palabra.

Uso:
  python3 motor/realinear.py --viejas trabajo/palabras_viejas.json --nuevas trabajo/palabras.json \
         [--plan piezas/x/plan.json] [--escenas piezas/x/escenas.json] [--pegar-cortes 1.0]

Cuándo: el plan (dur de cada escena, t de los efectos) y las escenas (t / t_* relativos a cada escena) estaban
alineados a mano a una voz, y se regraba con otra (otra voz de ElevenLabs, otra velocidad, la voz propia). Antes de
regrabar, guardá el palabras.json viejo; después corré Whisper sobre la voz nueva y este script.

Cómo mapea: empareja las dos transcripciones (palabras normalizadas, sin signos; los tramos distintos, ej. «8 .000»
contra «ocho», se emparejan por sus bordes) y arma un mapa lineal por tramos con el inicio y el fin de cada palabra.
Un tiempo dentro de una palabra cae en la misma proporción de la palabra nueva; uno dentro de una pausa, en la misma
proporción de la pausa nueva. Antes de la primera palabra y después de la última se conserva la distancia.

Efectos del plan a menos de --pegar-cortes s (1,0) de un cambio de escena conservan su distancia al cambio (un whoosh
que arrancaba 0,4 s antes del corte sigue arrancando 0,4 s antes del corte nuevo). Los -1 (visible desde el cuadro 0)
y las duraciones de las animaciones no se tocan. Escribe en el mismo archivo.
"""
import argparse
import bisect
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pausas import remapear_escenas  # noqa: E402


def normal(p):
    p = unicodedata.normalize("NFD", p.lower())
    p = "".join(c for c in p if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w%]", "", p)


class MapaPalabras:
    """Tiempo de la voz vieja -> tiempo de la voz nueva."""

    def __init__(self, viejas, nuevas):
        a = [normal(w["palabra"]) for w in viejas]
        b = [normal(w["palabra"]) for w in nuevas]
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        anclas = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    anclas += [(viejas[i]["inicio"], nuevas[j]["inicio"]), (viejas[i]["fin"], nuevas[j]["fin"])]
            elif op == "replace":  # tramo distinto: solo sus bordes
                anclas += [(viejas[i1]["inicio"], nuevas[j1]["inicio"]), (viejas[i2 - 1]["fin"], nuevas[j2 - 1]["fin"])]
        anclas.sort()
        self.x, self.y = [], []
        for x, y in anclas:  # monótono estricto
            if (not self.x or x > self.x[-1]) and (not self.y or y >= self.y[-1]):
                self.x.append(x)
                self.y.append(y)
        self.coinciden = sum(i2 - i1 for op, i1, i2, _, _ in sm.get_opcodes() if op == "equal")
        self.total = len(a)

    def __call__(self, t):
        x, y = self.x, self.y
        if t <= x[0]:
            return round(y[0] + (t - x[0]), 3)
        if t >= x[-1]:
            return round(y[-1] + (t - x[-1]), 3)
        k = bisect.bisect_right(x, t)
        x0, x1, y0, y1 = x[k - 1], x[k], y[k - 1], y[k]
        return round(y0 + (t - x0) * (y1 - y0) / (x1 - x0), 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--viejas", required=True, help="palabras.json de la voz vieja")
    ap.add_argument("--nuevas", required=True, help="palabras.json de la voz nueva (Whisper)")
    ap.add_argument("--plan")
    ap.add_argument("--escenas")
    ap.add_argument("--pegar-cortes", type=float, default=1.0,
                    help="efectos a menos de esto (s) de un cambio de escena conservan su distancia al cambio")
    a = ap.parse_args()
    if not (a.plan or a.escenas):
        sys.exit("Nada para realinear: --plan y/o --escenas")
    leer = lambda r: json.loads(Path(r).read_text(encoding="utf-8"))  # noqa: E731
    m = MapaPalabras(leer(a.viejas), leer(a.nuevas))
    pct = 100 * m.coinciden / max(1, m.total)
    print(f"Palabras emparejadas: {m.coinciden}/{m.total} ({pct:.0f} %)")
    if pct < 70:
        print("AVISO: menos del 70 % coincide; revisá que las dos voces digan el mismo texto")
    if a.plan:
        p = leer(a.plan)
        cortes_v, t = [], 0.0
        for e in p["escenas"]:
            t += float(e["dur"])
            cortes_v.append(t)
        remapear_escenas(p["escenas"], m)
        for ef in p.get("efectos") or []:
            tv = float(ef["t"])
            c = min(cortes_v, key=lambda c: abs(c - tv))
            ef["t"] = round(m(c) + (tv - c), 3) if abs(c - tv) <= a.pegar_cortes else m(tv)
        Path(a.plan).write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK {a.plan}: escenas {[e['dur'] for e in p['escenas']]} · efectos {[e['t'] for e in p.get('efectos') or []]}")
    if a.escenas:
        p = leer(a.escenas)
        remapear_escenas(p["escenas"], m, relativos=True)
        Path(a.escenas).write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK {a.escenas}: escenas {[e['dur'] for e in p['escenas']]}")


if __name__ == "__main__":
    main()
