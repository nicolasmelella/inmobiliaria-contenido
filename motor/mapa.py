#!/usr/bin/env python3
"""Mapa de la zona para la ficha de una propiedad: mapa base oficial de la Ciudad (USIG, con subtes) en modo
oscuro con la paleta de la marca, y la posición de la propiedad y de cada punto de interés.

Uso:
    python3 motor/mapa.py <pieza.json> --salida <carpeta> [--zoom 16]

Lee "zona" de la pieza:
  "zona": {
    "centro": {"direccion": "Agüero 1650"},              # o {"lat": .., "lon": ..}: la cuadra, no la unidad exacta
    "items": [{"nombre": "...", "direccion": "Av. Pueyrredón 1640"}, {"nombre": "...", "lat": .., "lon": ..}]
  }
Las direcciones se geocodifican con USIG (servicio oficial de la Ciudad) y las coordenadas se guardan en la
pieza (así la próxima vez no se consulta). Un ítem sin dirección ni coordenadas va en la lista pero no en el mapa.
Salida: <salida>/mapa.jpg y <salida>/mapa.json (posición de cada punto en % de la imagen).
Las teselas se guardan en trabajo/cache-mapas/ para no bajarlas de nuevo.
"""
import argparse
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
CACHE = RAIZ / "trabajo" / "cache-mapas" / "usig"
TESELA = "https://servicios.usig.buenosaires.gob.ar/mapcache/tms/1.0.0/amba_con_transporte_3857@GoogleMapsCompatible/{z}/{x}/{y}.png"
GEOCODER = "https://servicios.usig.buenosaires.gob.ar/normalizar/?"
ATRIBUCION = "Mapa base: USIG · Gobierno de la Ciudad de Buenos Aires"
UA = {"User-Agent": "motor-contenido/1.0"}


def geocodificar(direccion):
    q = urllib.parse.urlencode({"direccion": f"{direccion}, caba", "geocodificar": "true"})
    with urllib.request.urlopen(urllib.request.Request(GEOCODER + q, headers=UA), timeout=20) as r:
        d = json.load(r)
    res = d.get("direccionesNormalizadas") or []
    if not res or not res[0].get("coordenadas"):
        raise SystemExit(f"✗ USIG no encontró «{direccion}»: corregila o poné lat/lon a mano")
    c = res[0]["coordenadas"]
    print(f"  geocodificada: {direccion} -> {res[0]['direccion']}")
    return round(float(c["y"]), 6), round(float(c["x"]), 6)


def a_pixel(lat, lon, z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def tesela(z, x, y):
    f = CACHE / str(z) / str(x) / f"{y}.png"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        ytms = 2 ** z - 1 - y  # el servicio usa TMS (y invertida)
        with urllib.request.urlopen(urllib.request.Request(TESELA.format(z=z, x=x, y=ytms), headers=UA), timeout=30) as r:
            f.write_bytes(r.read())
    return Image.open(f).convert("RGB")


def oscuro(im):
    """Modo oscuro dentro de la paleta de la marca: manzanas azul muy oscuro, calles en gris azulado y textos claros.
    Lo que en el mapa base tiene color (parques, avenidas, líneas de subte) pasa a la familia del azul/celeste:
    los parques a un azul petróleo apagado; avenidas y líneas de subte a un azul grisáceo apagado."""
    a = np.asarray(im).astype(np.float32)
    mx, mn = a.max(2), a.min(2)
    L, S = (mx + mn) / 2, mx - mn
    nl = np.where(L >= 200, 9 + (L - 200) / 55 * 32, 205 - L * 0.72)
    gris = nl[..., None] * np.array([0.78, 0.9, 1.2]) + np.array([2, 4, 10])  # gris con el azul de la marca
    verde = (a[..., 1] > a[..., 0] + 12) & (a[..., 1] >= a[..., 2])          # parques y espacios verdes
    v = (a.mean(2) / 255.0)[..., None]                                       # brillo original del color
    parque = np.array([16, 40, 74]) * (0.7 + 0.5 * v)                        # azul petróleo apagado
    linea = np.array([40, 56, 88]) + v * np.array([14, 22, 34])              # avenidas y subtes: azul grisáceo apagado
    color = np.where(verde[..., None], parque, linea)
    out = np.where((S > 40)[..., None], color, gris)
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pieza")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--zoom", type=int, default=16)
    a = ap.parse_args()
    pieza_path = Path(a.pieza)
    pieza = json.loads(pieza_path.read_text())
    zona = pieza["zona"]
    cambios = False
    puntos = [zona["centro"]] + zona["items"]
    for p in puntos:
        if "lat" not in p and p.get("direccion"):
            p["lat"], p["lon"] = geocodificar(p["direccion"])
            cambios = True
    if cambios:
        pieza_path.write_text(json.dumps(pieza, ensure_ascii=False, indent=2) + "\n")
        print(f"  coordenadas guardadas en {pieza_path}")

    z = a.zoom
    con = [p for p in puntos if "lat" in p]
    px = [a_pixel(p["lat"], p["lon"], z) for p in con]
    cx, cy = px[0]
    # caja: todos los puntos + margen, al menos ~1 km alrededor de la propiedad, proporción entre 1:1 y 4:3
    x0, x1 = min(p[0] for p in px), max(p[0] for p in px)
    y0, y1 = min(p[1] for p in px), max(p[1] for p in px)
    minimo = 260 * 2 ** (z - 16)
    x0, x1 = min(x0, cx - minimo), max(x1, cx + minimo)
    y0, y1 = min(y0, cy - minimo), max(y1, cy + minimo)
    mx, my = (x1 - x0) * 0.09 + 40, (y1 - y0) * 0.09 + 40
    x0, x1, y0, y1 = x0 - mx, x1 + mx, y0 - my, y1 + my
    w, h = x1 - x0, y1 - y0
    if w / h > 4 / 3:
        d = (w * 3 / 4 - h) / 2; y0, y1 = y0 - d, y1 + d
    elif w / h < 1:
        d = (h - w) / 2; x0, x1 = x0 - d, x1 + d
    tx0, tx1, ty0, ty1 = int(x0 // 256), int(x1 // 256), int(y0 // 256), int(y1 // 256)
    lienzo = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            lienzo.paste(tesela(z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    caja = (round(x0 - tx0 * 256), round(y0 - ty0 * 256), round(x1 - tx0 * 256), round(y1 - ty0 * 256))
    im = oscuro(lienzo.crop(caja))
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    im.save(salida / "mapa.jpg", quality=86, optimize=True)
    pos = lambda p: None if "lat" not in p else [round((a_pixel(p["lat"], p["lon"], z)[0] - x0) / (x1 - x0) * 100, 2),
                                                 round((a_pixel(p["lat"], p["lon"], z)[1] - y0) / (y1 - y0) * 100, 2)]
    info = {"archivo": "mapa.jpg", "ancho": im.width, "alto": im.height, "centro": pos(zona["centro"]),
            "items": [pos(p) for p in zona["items"]], "atribucion": ATRIBUCION}
    (salida / "mapa.json").write_text(json.dumps(info, ensure_ascii=False))
    print(f"OK mapa {im.width}x{im.height} (zoom {z}, {len(con) - 1} puntos) -> {salida / 'mapa.jpg'}")


if __name__ == "__main__":
    main()
