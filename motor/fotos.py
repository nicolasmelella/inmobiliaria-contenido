#!/usr/bin/env python3
"""Fotos de una propiedad listas para Instagram: recorte 4:5 (o 1:1 / 9:16), logo de la marca y
desenfoque de zonas privadas (portarretratos, patentes, carteles de otras inmobiliarias).

Uso:
    python3 motor/fotos.py <seleccion.json> [--salida carpeta] [--formato 4x5|1x1|9x16|3x2] [--sin-recorte]

seleccion.json:
{
  "nombre": "depto-1637",
  "carpeta": "../mis-imagenes/propiedades/depto-1637",   # relativa al json
  "logo": {"posicion": "arriba-izq", "ancho": 0.30},      # opcional
  "fotos": [
    {"src": "living.jpg", "foco": [0.45, 0.5]},           # foco x,y (0 a 1) que queda centrado al recortar
    {"src": "comedor.jpg", "desenfocar": [[0.31, 0.55, 0.43, 0.65]]}  # cajas x0,y0,x1,y1 (0 a 1, sobre la foto original)
  ]
}
Salida: <salida>/<nombre>-NN.png + vista.jpg (hoja para revisar).
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
TAMANOS = {"4x5": (1080, 1350), "1x1": (1080, 1080), "9x16": (1080, 1920), "3x2": (1080, 720)}


def recortar(im, ancho, alto, foco):
    w, h = im.size
    escala = max(ancho / w, alto / h)
    im = im.resize((round(w * escala), round(h * escala)), Image.LANCZOS)
    w, h = im.size
    fx, fy = foco
    x = min(max(round(fx * w - ancho / 2), 0), w - ancho)
    y = min(max(round(fy * h - alto / 2), 0), h - alto)
    return im.crop((x, y, x + ancho, y + alto))


def entera(im, ancho, alto):
    """Sin recortar: la foto entra completa y el sobrante se rellena con la misma foto desenfocada
    (en fotos 3:2 el relleno es de pocos píxeles). Instagram recorta el carrusel a la proporción de
    la primera foto, así que todas tienen que salir con el mismo tamaño."""
    fondo = recortar(im, ancho, alto, (0.5, 0.5)).filter(ImageFilter.GaussianBlur(30))
    escala = min(ancho / im.width, alto / im.height)
    im = im.resize((round(im.width * escala), round(im.height * escala)), Image.LANCZOS)
    fondo.paste(im, ((ancho - im.width) // 2, (alto - im.height) // 2))
    return fondo


def desenfocar(im, cajas):
    w, h = im.size
    for x0, y0, x1, y1 in cajas:
        caja = (round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h))
        zona = im.crop(caja).filter(ImageFilter.GaussianBlur(max(w, h) / 90))
        im.paste(zona, caja)
    return im


def con_logo(im, logo, posicion, ancho_rel):
    W, H = im.size
    lw = round(W * ancho_rel)
    lg = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    margen = round(W * 0.06)
    arriba = posicion.startswith("arriba")
    # degradé suave detrás del logo para que se lea sobre cualquier foto
    franja = round(H * 0.22)
    grad = Image.new("L", (1, franja))
    for i in range(franja):
        t = i / franja if not arriba else 1 - i / franja
        grad.putpixel((0, i), round(165 * t ** 1.4))
    grad = grad.resize((W, franja))
    negro = Image.new("RGB", (W, franja), (8, 20, 45))
    im.paste(negro, (0, 0 if arriba else H - franja), grad)
    x = margen if posicion.endswith("izq") else W - margen - lg.width
    y = margen if arriba else H - margen - lg.height
    im.paste(lg, (x, y), lg)
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("seleccion")
    ap.add_argument("--salida")
    ap.add_argument("--formato", default=None, choices=TAMANOS, help="default: el del json o 4x5")
    ap.add_argument("--sin-recorte", action="store_true", help="la foto entra entera (o \"sin_recorte\": true en el json)")
    a = ap.parse_args()

    sel_path = Path(a.seleccion).resolve()
    sel = json.loads(sel_path.read_text())
    base = (sel_path.parent / sel.get("carpeta", ".")).resolve()
    salida = Path(a.salida or RAIZ / "salida" / "fotos" / sel["nombre"])
    salida.mkdir(parents=True, exist_ok=True)
    cfg = sel.get("logo", {})
    logo = Image.open(RAIZ / "marca" / cfg.get("archivo", "logo-horizontal-blanco.png")).convert("RGBA")
    a.formato = a.formato or sel.get("formato", "4x5")
    a.sin_recorte = a.sin_recorte or sel.get("sin_recorte", False)
    ancho, alto = TAMANOS[a.formato]

    hechas = []
    for i, f in enumerate(sel["fotos"], 1):
        im = Image.open(base / f["src"]).convert("RGB")
        im = desenfocar(im, f.get("desenfocar", []))
        im = (entera(im, ancho, alto) if a.sin_recorte
              else recortar(im, ancho, alto, f.get("foco", [0.5, 0.5])))
        if f.get("logo", True):
            im = con_logo(im, logo, f.get("logo_posicion", cfg.get("posicion", "arriba-izq")),
                          f.get("logo_ancho", cfg.get("ancho", 0.30)))
        out = salida / f"{sel['nombre']}-{i:02d}.png"
        im.save(out)
        hechas.append(out)
        print("✓", out.relative_to(RAIZ) if out.is_relative_to(RAIZ) else out)

    # hoja de revisión
    cols = 5
    tw, th = 270, round(270 * alto / ancho)
    filas = (len(hechas) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * (tw + 8) + 8, filas * (th + 30) + 8), "white")
    d = ImageDraw.Draw(hoja)
    for k, p in enumerate(hechas):
        x, y = 8 + (k % cols) * (tw + 8), 8 + (k // cols) * (th + 30)
        hoja.paste(Image.open(p).resize((tw, th)), (x, y + 22))
        d.text((x, y + 4), f"{k + 1:02d} · {sel['fotos'][k]['src']}", fill="black")
    hoja.save(salida / "vista.jpg", quality=88)
    print(f"OK {len(hechas)} fotos -> {salida}")


if __name__ == "__main__":
    main()
