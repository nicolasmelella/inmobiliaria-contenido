"""Apertura de Reel: mapa de Buenos Aires -> Las Cañitas -> pin -> foto propia.

Dibuja el mapa con datos de OpenStreetMap (ODbL, uso comercial permitido con atribución).
Los datos se extraen antes con apertura_datos.py. No usa IA ni APIs pagas.
  python src/apertura_mapa.py --out output/p2-mudanza/apertura --foto <foto> [--cuadros 0,60,120]
"""
import argparse, math, pickle, subprocess
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import skia
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MARCA = ROOT / "marcas/proyecto-dos"
W, H, FPS, DUR = 1080, 1920, 30, 6.8
AZUL, CELESTE = 0xFF27529E, 0xFF3DAAD2
TIERRA, AGUA, VERDE, EDIF = 0xFFECE9E3, 0xFFB9D5E8, 0xFFCFDFC3, 0xFFD3CCC2
PIN_Y = 850                       # altura en pantalla del punto exacto
T_ZOOM, T_PIN, T_TXT, T_REV = 3.5, 3.15, 3.65, 5.2
W0, W1 = 27000.0, 520.0           # ancho visible al principio y al final (unidades mercator)
INICIO = (3300.0, 4200.0)         # centro inicial, para que entre toda la ciudad y el río

def cl(x): return max(0.0, min(1.0, x))
def suave(x): x = cl(x); return x*x*x*(x*(6*x-15)+10)
def sale(x): return 1-(1-cl(x))**4
def argb(c, a): return (int(((c >> 24) & 255)*cl(a)) << 24) | (c & 0xFFFFFF)
def fuente(p, s): 
    f = skia.Font(skia.Typeface.MakeFromFile(str(MARCA/f"fonts/Poppins-{p}.ttf")), s); f.setSubpixel(True); return f

def camara(t):
    k = suave(t/T_ZOOM)
    ancho = math.exp(math.log(W0)+(math.log(W1)-math.log(W0))*k)*(1-0.03*t/DUR)
    g = (ancho-W1*.97)/(W0-W1*.97); g = cl(g)
    tilt = math.radians(38*suave((t-1.0)/2.8)); giro = math.radians(-14*suave((t-.6)/3.6)-0.8*t/DUR)
    s = W/ancho; f = 2600.0
    M = skia.Matrix.Translate(W/2, PIN_Y)
    P = skia.Matrix.MakeAll(1, 0, 0, 0, math.cos(tilt), 0, 0, -math.sin(tilt)/f, 1)
    R = skia.Matrix.RotateRad(giro) if hasattr(skia.Matrix, "RotateRad") else skia.Matrix.RotateDeg(math.degrees(giro))
    M = skia.Matrix.Concat(M, P); M = skia.Matrix.Concat(M, R)
    M = skia.Matrix.Concat(M, skia.Matrix.Scale(s, s))
    return skia.Matrix.Concat(M, skia.Matrix.Translate(-INICIO[0]*g, -INICIO[1]*g)), s, (INICIO[0]*g, INICIO[1]*g), ancho

class Mapa:
    def __init__(s, pkl):
        d = pickle.load(open(pkl, "rb"))
        def linea(c): p = skia.Path(); p.addPoly([skia.Point(*q) for q in c], False); return p
        def pol(Ps):
            p = skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd)
            for e, hs in Ps:
                for r in [e]+hs: p.addPoly([skia.Point(*q) for q in r], True)
            return p
        def capa(ps):
            b = np.array([[r.left(), r.top(), r.right(), r.bottom()] for r in (p.getBounds() for p in ps)]).reshape(-1, 4); return ps, b
        s.calles = [capa([linea(c) for k, n, c in d["roads"] if k == i]) for i in range(7)]
        s.verde = capa([pol(P) for _, P in d["green"]]); s.agua = capa([pol(P) for _, P in d["water"]])
        s.edif = capa([pol(P) for _, P in d["bld"]]); s.rio = pol(d["rio"])
    @staticmethod
    def junta(capa, c, r, minimo=0):
        ps, b = capa; out = skia.Path(); 
        if not len(ps): return out
        ok = (b[:, 2] > c[0]-r) & (b[:, 0] < c[0]+r) & (b[:, 3] > c[1]-r) & (b[:, 1] < c[1]+r)
        ok &= np.maximum(b[:, 2]-b[:, 0], b[:, 3]-b[:, 1]) > minimo
        for i in np.flatnonzero(ok): out.addPath(ps[i])
        return out

MAPA = FOTO = LOGO = None
def preparar(pkl, foto, cx):
    global MAPA, FOTO, LOGO
    MAPA = Mapa(pkl)
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGBA"); w = int(im.height*9/16); x = int((im.width-w)*cx)
    im = im.crop((x, 0, x+w, im.height)).resize((1296, 2304), Image.LANCZOS)
    FOTO = skia.Image.fromarray(np.asarray(im).copy())
    l = Image.open(MARCA/"logo_simbolo.png").convert("RGBA"); LOGO = skia.Image.fromarray(np.asarray(l.crop(l.getbbox())).copy())

def texto(c, s, y, f, col, esp=0.0, x=None):
    an = [f.measureText(ch)+esp for ch in s]; x = W/2-(sum(an)-esp)/2 if x is None else x
    p = skia.Paint(AntiAlias=True, Color=col)
    if not esp: c.drawString(s, x, y, f, p); return
    for ch, a in zip(s, an): c.drawString(ch, x, y, f, p); x += a

def cuadro(t, dir_, zona):
    sup = skia.Surface(W, H); c = sup.getCanvas(); c.clear(TIERRA)
    M, s, ctr, ancho = camara(t); r = ancho*2.6
    A = lambda col, **k: skia.Paint(AntiAlias=True, Color=col, **k)
    c.save(); c.concat(M)
    px = 1/s
    c.drawPath(MAPA.rio, A(AGUA))
    c.drawPath(MAPA.junta(MAPA.verde, ctr, r, 5*px), A(VERDE))
    c.drawPath(MAPA.junta(MAPA.agua, ctr, r, 3*px), A(AGUA))
    ae = cl((s-.5)/.7)
    if ae > 0: c.drawPath(MAPA.junta(MAPA.edif, ctr, r), A(argb(EDIF, ae)))
    # (ancho real en metros, mínimo en px, escala a la que empieza a verse)
    est = [(26, 2.6, 0), (22, 1.9, 0), (18, 1.3, .045), (14, 1.0, .07), (11, .9, .12), (7, .8, .35), (2.5, .8, .9)]
    for paso in (0, 1):
        for i in (6, 5, 4, 3, 2, 1, 0):
            m, mn, s0 = est[i]; a = cl((s-s0)/(s0*.9)) if s0 else 1
            if a <= 0: continue
            an = max(mn*px, m)
            cerca = cl((s-.10)/.25)
            if paso == 0:
                if cerca <= 0 or i > 5: continue
                p = A(argb(0xFFD8D3CA, a*cerca)); an += 2.4*px
            else:
                lejos = {0: 0xFF8FA3C8, 1: 0xFFAAB8D2}.get(i, 0xFFD2D0CD); k = cl((s-.05)/.16)
                col = 0xFF000000 | sum(int(((lejos >> b) & 255)*(1-k)+255*k) << b for b in (0, 8, 16)); p = A(argb(col, a))
            p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(an); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
            c.drawPath(MAPA.junta(MAPA.calles[i], ctr, r), p)
    c.restore()
    # bruma en el horizonte y velo claro para leer la dirección
    def velo(y0, y1, a0, a1):
        c.drawRect(skia.Rect(0, min(y0, y1), W, max(y0, y1)), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [argb(0xFFF8F7F4, a0), argb(0xFFF8F7F4, a1)])))
    velo(0, 420, .8*suave((t-1)/2), 0)
    vt = suave((t-T_TXT+.35)/.7); velo(960, 1130, 0, .93*vt); velo(1130, 1330, .93*vt, .93*vt); velo(1330, H, .93*vt, .45*vt)
    a = suave(t/.35)*(1-suave((t-1.1)/.6)) if t > 0 else 0
    a = max(a, 1-suave((t-1.1)/.6)) if t < 1.1 else a
    texto(c, "BUENOS AIRES", 470, fuente("SemiBold", 62), argb(AZUL, a), 14)
    a = suave((t-2.0)/.45)*(1-suave((t-T_PIN)/.35))
    if a > 0: texto(c, zona, PIN_Y-70, fuente("SemiBold", 64), argb(AZUL, a), 1)
    # pin
    k = cl((t-T_PIN)/.55)
    if k > 0:
        cae = 1-(1-k)**3; reb = math.sin(cl((t-T_PIN-.55)/.45)*math.pi)*-9 if t > T_PIN+.55 else 0
        y = PIN_Y-(1-cae)*420+reb; al = cl(k*3)
        for d in (0, .8):
            q = (t-T_PIN-.5-d)/1.5
            if 0 < q < 1:
                rr = 30+190*sale(q); c.drawOval(skia.Rect(W/2-rr, PIN_Y-rr*.78, W/2+rr, PIN_Y+rr*.78), A(argb(CELESTE, .75*(1-q)), Style=skia.Paint.kStroke_Style, StrokeWidth=4))
        c.drawOval(skia.Rect(W/2-44*cae, PIN_Y-12, W/2+44*cae, PIN_Y+14), A(argb(0xFF080808, .30*cae), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
        R = 92; cy = y-R*1.72; p = skia.Path(); an = math.degrees(math.acos(R/(y-cy)))
        p.arcTo(skia.Rect(W/2-R, cy-R, W/2+R, cy+R), 90+an, 360-2*an, True); p.lineTo(W/2, y); p.close()
        g = skia.GradientShader.MakeLinear([skia.Point(W/2-R, cy-R), skia.Point(W/2+R, y)], [argb(CELESTE, al), argb(AZUL, al)], [0, .62])
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=g))
        h = 92; w = h*LOGO.width()/LOGO.height()
        c.drawImageRect(LOGO, skia.Rect(W/2-w/2, cy-h/2, W/2+w/2, cy+h/2), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(AntiAlias=True, Alphaf=al))
    else: cy = PIN_Y-158
    for i, (tx, f, y, col, e) in enumerate([(dir_, fuente("SemiBold", 66), 1210, AZUL, 0), (zona.upper()+"  ·  BUENOS AIRES", fuente("Medium", 30), 1282, 0xFF606060, 5)]):
        q = sale((t-T_TXT-.16*i)/.7)
        if t > T_TXT+.16*i: texto(c, tx, y+26*(1-q), f, argb(col, q), e)
    texto(c, "© Colaboradores de OpenStreetMap", 1530, fuente("Regular", 25), 0xFF606060)
    # la foto se abre desde el pin
    q = (t-T_REV)/.95
    if q > 0:
        rr = 1650*suave(q)**1.15; o = skia.Path(); o.addCircle(W/2, 692+(960-692)*suave(q), rr)
        c.save(); c.clipPath(o, skia.ClipOp.kIntersect, True)
        z = 1.13-.09*sale((t-T_REV)/(DUR-T_REV+1.2)); w, h = W*z, H*z
        c.drawImageRect(FOTO, skia.Rect(W/2-w/2, H/2-h/2, W/2+w/2, H/2+h/2), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        c.restore()
        if q < 1: c.drawPath(o, A(argb(0xFFFFFFFF, 1-q*.6), Style=skia.Paint.kStroke_Style, StrokeWidth=10))
    return sup.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]

def tarea(a): i, d, z, dst = a; Image.fromarray(cuadro(i/FPS, d, z)).save(dst, compress_level=1); return i

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, required=True); ap.add_argument("--foto", type=Path, required=True)
    ap.add_argument("--cx", type=float, default=0.0, help="recorte horizontal de la foto: 0 izquierda, 1 derecha")
    ap.add_argument("--direccion", default="Av. Luis María Campos 559"); ap.add_argument("--zona", default="Las Cañitas"); ap.add_argument("--cuadros")
    x = ap.parse_args(); fr = x.out/"cuadros"; fr.mkdir(parents=True, exist_ok=True); n = round(DUR*FPS)
    ids = [int(v) for v in x.cuadros.split(",")] if x.cuadros else range(n)
    with Pool(4, preparar, (x.out/"mapa.pkl", x.foto, x.cx)) as p:
        for _ in p.imap_unordered(tarea, [(i, x.direccion, x.zona, fr/f"{i:04d}.png") for i in ids]): pass
    if not x.cuadros:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fr/"%04d.png"), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(x.out/"apertura_9x16.mp4")], check=True)
        print("Listo:", x.out/"apertura_9x16.mp4")
if __name__ == "__main__": main()
