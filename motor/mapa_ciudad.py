#!/usr/bin/env python3
"""Mapa de TODA la Ciudad con los límites de los barrios, para escenas de datos por zona (norte vs. sur, barrios
foco). Mismo mapa base oficial que motor/mapa.py (USIG, en modo oscuro con la paleta de la marca) + los polígonos
oficiales de los 48 barrios (datos abiertos del GCBA) convertidos a trazos SVG en píxeles de la imagen.

Uso:
    python3 motor/mapa_ciudad.py --salida <carpeta> [--zoom 14] [--barrios <url o .geojson>]

Salida:
  <salida>/mapa-ciudad.jpg   mapa base recortado a la Ciudad (+ margen)
  <salida>/mapa-ciudad.json  {"ancho", "alto", "atribucion", "barrios": {clave: {"nombre", "d", "centro", "caja"}}}
                             clave = nombre normalizado (sin tildes, minúsculas: "nunez", "villa urquiza");
                             "d" = trazo SVG en px de la imagen; "centro" = punto para el rótulo; "caja" = x0,y0,x1,y1.
El .geojson y las teselas quedan en trabajo/cache-mapas/ (no se bajan de nuevo).
Lo usa motor/escenas/escenas.mjs para las escenas de tipo "mapa".
"""
import argparse
import json
import sys
import unicodedata
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mapa import UA, a_pixel, oscuro, tesela  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
BARRIOS = ("https://cdn.buenosaires.gob.ar/datosabiertos/datasets/ministerio-de-educacion/barrios/barrios.geojson")
CACHE = RAIZ / "trabajo" / "cache-mapas" / "barrios.geojson"
ATRIBUCION = "Mapa base: USIG · Límites de barrios: datos abiertos GCBA"


def clave(nombre):
    s = unicodedata.normalize("NFD", nombre.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace(".", "").strip()


def leer_barrios(fuente):
    if fuente and Path(fuente).exists():
        return json.loads(Path(fuente).read_text(encoding="utf-8"))
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(fuente or BARRIOS, headers=UA), timeout=60) as r:
            CACHE.write_bytes(r.read())
    return json.loads(CACHE.read_text(encoding="utf-8"))


def anillos(geom):
    if geom["type"] == "Polygon":
        return geom["coordinates"]
    if geom["type"] == "MultiPolygon":
        return [a for pol in geom["coordinates"] for a in pol]
    return []


def area(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) / 2


def centroide(r, x0, y0):
    """Centroide del polígono (fórmula del área), en px de la imagen."""
    r = [(x - x0, y - y0) for x, y in r]  # coordenadas locales: más precisión
    x0 = y0 = 0
    a = area(r) or 1e-9
    cx = sum((r[i - 1][0] + r[i][0]) * (r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1]) for i in range(len(r))) / (6 * a)
    cy = sum((r[i - 1][1] + r[i][1]) * (r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1]) for i in range(len(r))) / (6 * a)
    return cx - x0, cy - y0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--zoom", type=int, default=14)
    ap.add_argument("--barrios", help="url o archivo .geojson (default: datos abiertos GCBA)")
    ap.add_argument("--margen", type=float, default=0.03, help="margen alrededor de la Ciudad (fracción)")
    a = ap.parse_args()

    geo = leer_barrios(a.barrios)
    z = a.zoom
    feats = []
    for f in geo["features"]:
        nombre = f["properties"].get("nombre") or f["properties"].get("BARRIO") or "?"
        feats.append((nombre, [[a_pixel(lat, lon, z) for lon, lat, *_ in anillo] for anillo in anillos(f["geometry"])]))
    xs = [p[0] for _, an in feats for anillo in an for p in anillo]
    ys = [p[1] for _, an in feats for anillo in an for p in anillo]
    mx, my = (max(xs) - min(xs)) * a.margen, (max(ys) - min(ys)) * a.margen
    x0, x1, y0, y1 = min(xs) - mx, max(xs) + mx, min(ys) - my, max(ys) + my

    tx0, tx1, ty0, ty1 = int(x0 // 256), int(x1 // 256), int(y0 // 256), int(y1 // 256)
    print(f"  bajando {(tx1 - tx0 + 1) * (ty1 - ty0 + 1)} teselas (zoom {z}, con caché)...")
    lienzo = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            lienzo.paste(tesela(z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    caja = (round(x0 - tx0 * 256), round(y0 - ty0 * 256), round(x1 - tx0 * 256), round(y1 - ty0 * 256))
    im = oscuro(lienzo.crop(caja))
    W, H = im.size

    barrios = {}
    for nombre, an in feats:
        trazos, px_all = [], []
        for anillo in an:
            pts, ult = [], None
            for x, y in anillo:
                p = (round(x - x0, 1), round(y - y0, 1))
                if ult is None or abs(p[0] - ult[0]) + abs(p[1] - ult[1]) >= 2.0:  # simplifica a ~2 px
                    pts.append(p)
                    ult = p
            if len(pts) >= 3:
                trazos.append("M" + "L".join(f"{x:g},{y:g}" for x, y in pts) + "Z")
                px_all += pts
        if not px_all:
            continue
        bx0, bx1 = min(p[0] for p in px_all), max(p[0] for p in px_all)
        by0, by1 = min(p[1] for p in px_all), max(p[1] for p in px_all)
        cx, cy = centroide(max(an, key=lambda r: abs(area(r))), x0, y0)  # centro del rótulo: el del anillo mayor
        barrios[clave(nombre)] = {"nombre": nombre, "d": "".join(trazos), "centro": [round(cx, 1), round(cy, 1)],
                                  "caja": [bx0, by0, bx1, by1]}

    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    im.save(salida / "mapa-ciudad.jpg", quality=88, optimize=True)
    info = {"archivo": "mapa-ciudad.jpg", "ancho": W, "alto": H, "zoom": z, "atribucion": ATRIBUCION,
            "barrios": barrios}
    (salida / "mapa-ciudad.json").write_text(json.dumps(info, ensure_ascii=False))
    print(f"OK mapa de la Ciudad {W}x{H} · {len(barrios)} barrios -> {salida / 'mapa-ciudad.jpg'}")


if __name__ == "__main__":
    main()
