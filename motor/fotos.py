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
Portada con texto: en una foto, "portada": {"titulo": "LÍNEA 1\\nLÍNEA 2", "datos": "48 M² · COCHERA", "barrio": "RECOLETA"}
Placa de cierre: "cierre": {"titulo": "...", "lineas": ["WhatsApp ...", "mail"], "pie": "Matrícula"} (la foto va
desenfocada de fondo)
(la portada reemplaza al logo de la esquina: el logo va centrado abajo, entre dos líneas).
Salida: <salida>/<nombre>-NN.png + vista.jpg (hoja para revisar).

--original: solo desenfoca las zonas privadas y guarda cada foto entera, sin logo ni texto, como
<salida>/<nombre-de-la-foto>.jpg (sirve de insumo para otras piezas, p. ej. motor/recorrido/).
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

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


def portada(im, logo, p):
    """Texto de portada estilo aviso: degradé oscuro abajo, título en negrita, línea de datos,
    barrio y el logo centrado entre dos líneas finas. p = {"titulo", "datos", "barrio"}."""
    W, H = im.size
    k = H / 720 if W > H else W / 1080           # escala: base 1080x720 (3:2) o ancho 1080
    f_tit = ImageFont.truetype(str(RAIZ / "fuentes/Poppins-Bold.ttf"), round(40 * k))
    f_dat = ImageFont.truetype(str(RAIZ / "fuentes/Poppins-Regular.ttf"), round(27 * k))
    f_bar = ImageFont.truetype(str(RAIZ / "fuentes/Poppins-SemiBold.ttf"), round(27 * k))
    lineas = [(l, f_tit) for l in p["titulo"].upper().split("\n")]
    lineas += [(l, f_dat) for l in p.get("datos", "").upper().split("\n") if l]
    if p.get("barrio"):
        lineas.append((p["barrio"].upper(), f_bar))
    d = ImageDraw.Draw(im)
    alto_txt = sum(d.textbbox((0, 0), l, font=f)[3] + round(6 * k) for l, f in lineas)
    lw = round(150 * k)
    lg = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    pie = round(28 * k) + lg.height + round(26 * k)
    y0 = H - pie - alto_txt
    # degradé desde un poco arriba del texto hasta abajo
    franja = H - y0 + round(110 * k)
    grad = Image.new("L", (1, franja))
    for i in range(franja):
        grad.putpixel((0, i), round(225 * min(1, (i / franja) * 1.35) ** 1.5))
    im.paste(Image.new("RGB", (W, franja), (6, 10, 22)), (0, H - franja), grad.resize((W, franja)))
    d = ImageDraw.Draw(im)
    y = y0
    for l, f in lineas:
        bb = d.textbbox((0, 0), l, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), l, font=f, fill="white")
        y += bb[3] + round(6 * k)
    # logo entre dos líneas
    yl = H - round(26 * k) - lg.height
    im.paste(lg, ((W - lg.width) // 2, yl), lg)
    ym = yl + lg.height // 2
    margen, hueco = round(W * 0.08), round(lg.width / 2 + 24 * k)
    d.line([(margen, ym), (W / 2 - hueco, ym)], fill="white", width=max(1, round(1.5 * k)))
    d.line([(W / 2 + hueco, ym), (W - margen, ym)], fill="white", width=max(1, round(1.5 * k)))
    return im


def placa_cierre(im, logo, c):
    """Placa final: la foto desenfocada y oscura de fondo, título, líneas de contacto y logo entre líneas.
    c = {"titulo": "LÍNEA 1\\nLÍNEA 2", "lineas": ["WhatsApp ...", "mail"], "pie": "CUCICBA ..."}"""
    from PIL import ImageEnhance
    W, H = im.size
    k = H / 720 if W > H else W / 1080
    im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(28 * k))).enhance(0.38)
    f_tit = ImageFont.truetype(str(RAIZ / "fuentes/Poppins-Bold.ttf"), round(46 * k))
    f_lin = ImageFont.truetype(str(RAIZ / "fuentes/Poppins-Medium.ttf"), round(32 * k))
    f_pie = ImageFont.truetype(str(RAIZ / "fuentes/Poppins-Regular.ttf"), round(20 * k))
    d = ImageDraw.Draw(im)
    bloques = [(l, f_tit, round(8 * k)) for l in c["titulo"].upper().split("\n")]
    bloques[-1] = (bloques[-1][0], f_tit, round(30 * k))
    bloques += [(l, f_lin, round(12 * k)) for l in c.get("lineas", [])]
    lw = round(190 * k)
    lg = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    alto = sum(d.textbbox((0, 0), l, font=f)[3] + sep for l, f, sep in bloques)
    pie_alto = round(40 * k) + lg.height + (round(34 * k) if c.get("pie") else 0)
    y = (H - alto - pie_alto) / 2
    for l, f, sep in bloques:
        bb = d.textbbox((0, 0), l, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), l, font=f, fill="white")
        y += bb[3] + sep
    yl = round(y + 40 * k)
    im.paste(lg, ((W - lg.width) // 2, yl), lg)
    ym = yl + lg.height // 2
    margen, hueco = round(W * 0.12), round(lg.width / 2 + 24 * k)
    d.line([(margen, ym), (W / 2 - hueco, ym)], fill="white", width=max(1, round(1.5 * k)))
    d.line([(W / 2 + hueco, ym), (W - margen, ym)], fill="white", width=max(1, round(1.5 * k)))
    if c.get("pie"):
        bb = d.textbbox((0, 0), c["pie"], font=f_pie)
        d.text(((W - bb[2]) / 2, yl + lg.height + round(14 * k)), c["pie"], font=f_pie, fill=(220, 220, 220))
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("seleccion")
    ap.add_argument("--salida")
    ap.add_argument("--formato", default=None, choices=TAMANOS, help="default: el del json o 4x5")
    ap.add_argument("--sin-recorte", action="store_true", help="la foto entra entera (o \"sin_recorte\": true en el json)")
    ap.add_argument("--original", action="store_true", help="solo desenfoque, foto entera en JPG, sin logo")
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

    if a.original:
        vistas = set()
        for f in sel["fotos"]:
            if f["src"] in vistas or f.get("cierre"):
                continue
            vistas.add(f["src"])
            im = desenfocar(Image.open(base / f["src"]).convert("RGB"), f.get("desenfocar", []))
            im.save(salida / (Path(f["src"]).stem + ".jpg"), quality=90)
        print(f"OK {len(vistas)} fotos originales (con desenfoque) -> {salida}")
        return

    hechas = []
    for i, f in enumerate(sel["fotos"], 1):
        im = Image.open(base / f["src"]).convert("RGB")
        im = desenfocar(im, f.get("desenfocar", []))
        im = (entera(im, ancho, alto) if a.sin_recorte
              else recortar(im, ancho, alto, f.get("foco", [0.5, 0.5])))
        if f.get("cierre"):
            im = placa_cierre(im, logo, f["cierre"])
        elif f.get("portada"):
            im = portada(im, logo, f["portada"])
        elif f.get("logo", True):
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
