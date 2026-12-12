#!/usr/bin/env python3
"""Arma el video a partir de un plan JSON: escenas (fotos animadas o clips) + cierre + voz + música + subtítulos.

Uso:
  python3 motor/armar.py plan.json                    # final en los formatos del plan (default 9:16 y 4:5)
  python3 motor/armar.py plan.json --borrador         # mitad de resolución y calidad baja, para revisar rápido
  python3 motor/armar.py plan.json --formatos 9x16    # solo un formato

Plan (rutas relativas a la carpeta del plan):
{
  "salida": "salida/video.mp4",             -> video_9x16.mp4 y video_4x5.mp4
  "formatos": ["9x16", "4x5"],              (opcional; default los dos)
  "fps": 30,
  "voz": "trabajo/voz.mp3",                 (opcional)
  "musica": "musica.mp3", "musica_db": -22,   (opcional; la música se repite en bucle y cubre también el cierre.
                                            "musica": null o "sin_musica": true -> solo voz y efectos)
  "musica_ducking": true,                   (opcional: la música baja sola cuando habla la voz; sidechain)
  "musica_cierre": {"desde": 60.4, "db": -16, "fundido": 0.6, "rampa": 0.4}
                                            (opcional: desde ese segundo -default: fin de la voz- la música sube
                                             a "db" -default: musica_db- y recién al final hace un fundido corto)
  "loudness": {"lufs": -14, "tp": -1.5},    (opcional: normalización final de la mezcla, dos pasadas; false = no)
                                            El audio sale siempre AAC estéreo a 48 kHz.
  "efectos": [{"archivo": "sonidos/whoosh.mp3", "t": 3.1, "db": -12}, ...]
                                            (opcional: efectos de sonido en ese segundo del video; ver motor/sonido.py
                                             y motor/sonidos.md: los sintéticos salen con pico −1 dBFS)
  "audio_cierre": {"efecto": "sonidos/acento.mp3", "db": -9, "antes": 0.1, "fundido": 0.5}
                                            (opcional: el efecto entra "antes" s antes de la placa de cierre y su cola
                                             la cubre; la mezcla entera hace un fundido final de "fundido" s, así el
                                             cierre no se siente mudo ni como un corte de audio. Sirve sin música)
  "subtitulos": "trabajo/subs.ass",         (opcional; se arma para 9:16 y se adapta solo al 4:5)
  "subtitulos_pos": {"4x5": 0.745},         (opcional: altura del centro de los subtítulos en ese formato, 0 a 1)
  "fuentes": "../fuentes",                  (carpeta con .ttf/.otf para los subtítulos, opcional)
  "escenas": [
    {"src": "img/foto1.jpg", "dur": 3.0, "mov": "acercar", "foco": [0.5, 0.4]},
    {"src": "escenas/{formato}/hook.mp4", "dur": 5.4},  ({formato} -> 9x16 / 4x5: un clip compuesto para cada
                                                         formato, p. ej. de motor/escenas/escenas.mjs)
    {"src": "clips/toma.mp4", "dur": 2.5, "desde": 1.0},
    {"color": "#111111", "dur": 1.5}
  ],
  "transicion": "fundido",   (opcional: fundido | deslizar | barrido | zoom | desenfoque | circulo;
                              también por escena: {"src": ..., "transicion": "zoom"} = cómo ENTRA la siguiente)
  "transicion_dur": 0.35,    (segundos; los tiempos de las escenas y los subtítulos no cambian)
  "cierre": true      -> logo, fondo, CTA y fuente salen de marca/marca.json
  (o un objeto para pisar algo: {"dur": 3, "cta": "Otro CTA", "logo": "otro.png", "fondo": "#hex",
   "nota": "Fuente: ..." -> texto chico debajo del CTA, por arriba del 75 % del alto; puede ser una lista de párrafos})
}
  "encuadre": "entera",  (opcional, también por escena: la toma entra COMPLETA, centrada, sobre una copia
                          desenfocada de sí misma; sirve para usar un video horizontal en un reel sin recortarlo)
  "logo_fijo": {"y": 0.86, "ancho": 0.32},  (opcional: logo de marca.json encima de todas las escenas,
                          menos el cierre; "y" = centro vertical del logo, de 0 a 1)
mov (fotos): acercar | alejar | izquierda | derecha | fijo.
foco [x, y] (0 a 1): qué punto de la imagen queda en el centro al recortar. Importa sobre todo en 4:5, donde el
cuadro es más bajo: si la cara o el producto quedan cortados, se corrige el foco de esa escena.
Las fotos y los clips se recortan para LLENAR el cuadro (sin franjas). El 4:5 se ARMA (escenas reencuadradas y
cierre propio), no se recorta del 9:16.
"""
import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import RAIZ, archivo_marca, cargar_marca, correr, duracion, g  # noqa: E402

EXT_VIDEO = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
ENC = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast"]
FORMATOS = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080)}
FORMATO_DE = {}  # (ancho, alto) de render -> nombre del formato (también a mitad de resolución, para el borrador)
for _f, (_w, _h) in FORMATOS.items():
    FORMATO_DE[(_w, _h)] = _f
    FORMATO_DE[((_w // 2 + 1) // 2 * 2, (_h // 2 + 1) // 2 * 2)] = _f


def cubrir(w, h, foco=None):
    fx, fy = foco or (0.5, 0.5)
    return (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h}:(iw-{w})*{fx}:(ih-{h})*{fy},setsar=1")


def entera_filtro(w, h):
    """La toma completa centrada sobre una copia desenfocada y oscurecida (sin franjas negras, sin recorte)."""
    return (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"boxblur=30:3,eq=brightness=-0.22[bg];[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")


def foto_entera(src, w, h, tmp):
    from PIL import Image, ImageFilter, ImageEnhance
    im = Image.open(src).convert("RGB")
    k = max(w / im.width, h / im.height)
    bg = im.resize((round(im.width * k), round(im.height * k)))
    bg = bg.crop(((bg.width - w) // 2, (bg.height - h) // 2, (bg.width - w) // 2 + w, (bg.height - h) // 2 + h))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(w / 30))).enhance(0.75)
    k = min(w / im.width, h / im.height)
    fg = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    bg.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2))
    out = tmp / f"entera_{Path(src).stem}_{w}x{h}.png"
    bg.save(out)
    return out


def escena_foto(src, dur, mov, foco, w, h, fps, out):
    n = max(1, round(dur * fps))
    W, H = w * 2, h * 2  # se trabaja al doble para que el movimiento no tiemble
    z = {"acercar": f"1+0.12*on/{n}", "alejar": f"1.12-0.12*on/{n}"}.get(
        mov, "1.08" if mov in ("izquierda", "derecha") else "1")
    cx = "iw/2-(iw/zoom/2)"
    if mov == "izquierda":
        cx = f"(iw-iw/zoom)*(1-on/{n})"
    elif mov == "derecha":
        cx = f"(iw-iw/zoom)*on/{n}"
    vf = (f"{cubrir(W, H, foco)},zoompan=z='{z}':x='{cx}':y='ih/2-(ih/zoom/2)':d={n}:s={w}x{h}:fps={fps},"
          f"format=yuv420p")
    correr(["ffmpeg", "-y", "-loop", "1", "-i", str(src), "-vf", vf, "-frames:v", str(n), "-r", str(fps),
            *ENC, "-an", str(out)])


def escena_clip(src, dur, desde, foco, w, h, fps, out, entera=False):
    vf = entera_filtro(w, h) if entera else cubrir(w, h, foco)
    correr(["ffmpeg", "-y", "-ss", str(desde), "-i", str(src), "-t", str(dur),
            "-filter_complex", f"[0:v]{vf},fps={fps},format=yuv420p[v]", "-map", "[v]", *ENC, "-an", str(out)])
    real = duracion(out)
    if real < dur - 0.05:  # el clip era más corto: se congela el último cuadro
        tmp = out.with_suffix(".tmp.mp4")
        correr(["ffmpeg", "-y", "-i", str(out), "-vf", f"tpad=stop_mode=clone:stop_duration={dur - real:.3f}",
                *ENC, str(tmp)])
        tmp.replace(out)


def escena_color(color, dur, w, h, fps, out):
    correr(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={color.replace('#', '0x')}:s={w}x{h}:r={fps}:d={dur}",
            *ENC, str(out)])


def imagen_cierre(c, base, w, h, ruta):
    """Cuadro del cierre (logo + CTA + nota opcional) como PNG transparente, compuesto para ESTE formato.
    El bloque va centrado; en 9:16 nunca termina por debajo del 74 % del alto (zona segura del reel)."""
    from PIL import Image, ImageDraw
    from placa import cargar_fuente, pildora
    lienzo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lienzo)
    logo = Image.open(base / c["logo"]).convert("RGBA")
    ancho_logo = round(w * c.get("ancho_logo", 0.55))
    logo = logo.resize((ancho_logo, max(1, round(logo.height * ancho_logo / logo.width))), Image.LANCZOS)
    cta = c.get("cta")
    alto_cta = round(w * 0.11) if cta else 0
    sep = round(w * 0.06) if cta else 0
    renglones, f_nota, alto_r, sep_nota = [], None, 0, 0
    nota = c.get("nota")
    if nota:  # texto chico (p. ej. la fuente de los datos) debajo del CTA
        f_nota = cargar_fuente(c.get("fuente_nota") and str(base / c["fuente_nota"]), round(w * 0.024))
        margen = round(w * 0.1)
        for parrafo in (nota if isinstance(nota, list) else [nota]):
            actual = ""
            for palabra in parrafo.split():
                prueba = (actual + " " + palabra).strip()
                if actual and d.textlength(prueba, font=f_nota) > w - 2 * margen:
                    renglones.append(actual)
                    actual = palabra
                else:
                    actual = prueba
            renglones.append(actual)
        alto_r = round(f_nota.size * 1.45)
        sep_nota = round(w * 0.06)
    bloque = logo.height + sep + alto_cta + sep_nota + alto_r * len(renglones)
    # reel (9:16): nunca por debajo del 74 % (interfaz de Instagram); feed (4:5, 1:1): centrado
    y0 = min((h - bloque) // 2, round(h * 0.74) - bloque) if h / w > 1.5 else (h - bloque) // 2
    lienzo.alpha_composite(logo, ((w - logo.width) // 2, y0))
    y = y0 + logo.height + sep
    if cta:
        fuente = cargar_fuente(c.get("fuente_cta") and str(base / c["fuente_cta"]), round(w * 0.045), negrita=True)
        pildora(d, lienzo, cta, fuente, w // 2, y + alto_cta // 2, c.get("color_cta", "#FFFFFF"),
                c.get("estilo_cta", "contorno"), centrada=True, color_texto_rellena=c.get("color_texto_cta"))
    y += alto_cta + sep_nota
    for r in renglones:
        d.text((w // 2, y), r, font=f_nota, fill=(255, 255, 255, 175), anchor="mt")
        y += alto_r
    lienzo.save(ruta)


def escena_cierre(c, base, w, h, fps, out, tmp):
    dur = c.get("dur", 2.5)
    fondo = c.get("fondo", "#000000").replace("#", "0x")
    png = tmp / f"cierre_{w}x{h}.png"
    imagen_cierre(c, base, w, h, png)
    filtro = "[1:v]format=rgba,fade=in:st=0.15:d=0.5:alpha=1[l];[0:v][l]overlay=0:0,format=yuv420p"
    correr(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={fondo}:s={w}x{h}:r={fps}:d={dur}",
            "-loop", "1", "-i", str(png), "-filter_complex", filtro, "-t", str(dur), *ENC, str(out)])


def cierre_con_marca(c):
    """Completa el cierre con lo de marca/marca.json (lo que trae el plan manda)."""
    c = dict(c) if isinstance(c, dict) else {}
    m = cargar_marca()
    c.setdefault("logo", archivo_marca(m, g(m, "logo")))
    if not c["logo"]:
        sys.exit("El cierre necesita un logo: poné \"logo\" en marca/marca.json o en el cierre del plan")
    c.setdefault("fondo", g(m, "colores", "fondo", defecto="#000000"))
    if "cta" not in c and g(m, "cta", "texto"):
        c["cta"] = g(m, "cta", "texto")
    c.setdefault("color_cta", g(m, "cta", "color") or g(m, "colores", "acento") or "#FFFFFF")
    c.setdefault("estilo_cta", g(m, "cta", "estilo", defecto="contorno"))
    if c["estilo_cta"] == "rellena" and "color_texto_cta" not in c:  # botón relleno: texto en el color de fondo
        c["color_texto_cta"] = c["fondo"]
    c.setdefault("fuente_cta", archivo_marca(m, g(m, "fuentes", "principal")))
    c.setdefault("fuente_nota", archivo_marca(m, g(m, "fuentes", "secundaria")))
    return c


def ass_para_formato(texto, alto_nuevo, pos=None):
    """Adapta un .ass hecho para 9:16 a otro alto: mantiene tamaños y escala la posición vertical.
    pos (0 a 1): pone el centro de los subtítulos a esa altura en vez de escalar la del 9:16."""
    m = re.search(r"PlayResY:\s*(\d+)", texto)
    alto_viejo = int(m.group(1)) if m else 1920
    if alto_viejo == alto_nuevo and pos is None:
        return texto
    k = alto_nuevo / alto_viejo
    texto = re.sub(r"PlayResY:\s*\d+", f"PlayResY: {alto_nuevo}", texto)
    return re.sub(r"\\pos\(([\d.]+),([\d.]+)\)",
                  lambda mm: f"\\pos({mm.group(1)},{round(alto_nuevo * pos if pos is not None else float(mm.group(2)) * k)})",
                  texto)


XFADE = {"fundido": "fade", "deslizar": "slideleft", "barrido": "smoothleft", "zoom": "zoomin",
         "desenfoque": "hblur", "circulo": "circleopen", "corte": None}


AUDIO_HZ = 48000
ESTEREO = f"aformat=sample_fmts=fltp:sample_rates={AUDIO_HZ}:channel_layouts=stereo"


def medir_loudnorm(wav, I, tp, lra):
    """Primera pasada de loudnorm: devuelve lo medido (input_i, input_tp, ...) como dict."""
    r = correr(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af",
                f"loudnorm=I={I}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)
    return json.loads(m.group(0)) if m else None


def mezclar_audio(plan, base, total, tmp, etiqueta):
    """Mezcla voz + música (opcional) + efectos en un WAV estéreo a 48 kHz, normalizado en dos pasadas
    (por defecto −14 LUFS integrado, pico real ≤ −1,5 dBTP). Devuelve la ruta, o None si no hay audio."""
    filtros, mezcla, entradas = [], [], []
    n = 0
    musica = plan.get("musica") if not plan.get("sin_musica") else None
    voz = plan.get("voz")
    ducking = bool(voz and musica and plan.get("musica_ducking"))
    if voz:
        entradas += ["-i", str(base / voz)]
        filtros.append(f"[{n}:a]loudnorm=I=-16:TP=-1.5:LRA=11,{ESTEREO},apad"
                       + (",asplit=2[voz][vozsc]" if ducking else "[voz]"))
        mezcla.append("[voz]")
        n += 1
    if musica:
        m_db = float(plan.get("musica_db", -22))
        entradas += ["-stream_loop", "-1", "-i", str(base / musica)]
        filtros.append(f"[{n}:a]{ESTEREO},volume={m_db}dB,afade=t=in:d=0.8[mus0]")
        cola = "[mus0]"
        if ducking:  # la voz comprime la música (baja mientras se habla y vuelve en las pausas y el cierre)
            filtros.append("[vozsc]anull[sc];"
                           "[mus0][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=600:makeup=1[mus1]")
            cola = "[mus1]"
        mc = plan.get("musica_cierre")
        if mc:  # desde que termina la voz la música sube a nivel pleno y al final hace un fundido corto
            mc = mc if isinstance(mc, dict) else {}
            desde = float(mc["desde"]) if mc.get("desde") is not None else (
                duracion(base / voz) if voz else max(total - 3, 0))
            ganancia = 10 ** ((float(mc.get("db", m_db)) - m_db) / 20)
            rampa = max(float(mc.get("rampa", 0.4)), 0.01)
            fundido = float(mc.get("fundido", 0.6))
            filtros.append(f"{cola}volume='1+({ganancia:.4f}-1)*clip((t-{desde:.3f})/{rampa},0,1)':eval=frame,"
                           f"afade=t=out:st={max(total - fundido, 0):.3f}:d={fundido}[mus]")
        else:
            filtros.append(f"{cola}afade=t=out:st={max(total - 1.2, 0):.2f}:d=1.2[mus]")
        mezcla.append("[mus]")
        n += 1
    efectos = list(plan.get("efectos") or [])
    ac = plan.get("audio_cierre")
    t_cierre = total - float(cierre_con_marca(plan["cierre"]).get("dur", 2.5)) if plan.get("cierre") else total
    if ac and ac.get("efecto"):  # acento del cierre: entra con la placa final y su cola la cubre hasta el fundido
        efectos.append({"archivo": ac["efecto"], "t": max(t_cierre - float(ac.get("antes", 0.1)), 0),
                        "db": ac.get("db", -10)})
    for k, ef in enumerate(efectos):  # efectos de sonido puntuales
        if float(ef["t"]) >= total:
            continue
        entradas += ["-i", str(base / ef["archivo"])]
        ms = max(0, round(float(ef["t"]) * 1000))
        filtros.append(f"[{n}:a]{ESTEREO},volume={ef.get('db', -12)}dB,adelay={ms}|{ms},apad[ef{k}]")
        mezcla.append(f"[ef{k}]")
        n += 1
    if not mezcla:
        return None
    if len(mezcla) == 1:
        filtros.append(f"{mezcla[0]}anull[a]")
    else:
        filtros.append(f"{''.join(mezcla)}amix=inputs={len(mezcla)}:duration=longest:normalize=0[a]")
    if ac:  # fundido final de TODA la mezcla: el video no termina en un corte de audio
        fd = float(ac.get("fundido", 0.5))
        filtros[-1] = filtros[-1][:-3] + f"[a0];[a0]afade=t=out:st={max(total - fd, 0):.3f}:d={fd}:curve=qsin[a]"
    cruda = tmp / f"mezcla_{etiqueta}.wav"
    correr(["ffmpeg", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", "[a]",
            "-t", f"{total:.3f}", "-ar", str(AUDIO_HZ), "-ac", "2", "-c:a", "pcm_f32le", str(cruda)])

    ln = plan.get("loudness", {})
    if ln is False:  # sin normalización final
        return cruda
    I, tp, lra = float(ln.get("lufs", -14)), float(ln.get("tp", -1.5)), float(ln.get("lra", 11))
    medido = medir_loudnorm(cruda, I, tp, lra)
    filtro = f"loudnorm=I={I}:TP={tp}:LRA={lra}"
    if medido and float(medido.get("input_i", "-inf")) > -70:  # segunda pasada, lineal si se puede
        filtro += (f":measured_I={medido['input_i']}:measured_TP={medido['input_tp']}"
                   f":measured_LRA={medido['input_lra']}:measured_thresh={medido['input_thresh']}"
                   f":offset={medido['target_offset']}:linear=true")
    # loudnorm trabaja a 192 kHz: se vuelve a 48 kHz y un limitador de seguridad asegura el pico real
    lim = 10 ** ((tp - 0.3) / 20)
    final = tmp / f"audio_{etiqueta}.wav"
    correr(["ffmpeg", "-y", "-i", str(cruda), "-af",
            f"{filtro},aresample={AUDIO_HZ}:resampler=soxr,alimiter=limit={lim:.4f}:attack=1:release=50:level=false",
            "-ar", str(AUDIO_HZ), "-ac", "2", "-c:a", "pcm_s16le", str(final)])
    return final


def render(plan, base, w, h, fps, salida, borrador, tmp):
    partes, durs, trans = [], [], []
    T = float(plan.get("transicion_dur", 0.35))
    n_esc = len(plan["escenas"])
    hay_cierre = bool(plan.get("cierre"))
    for i, e in enumerate(plan["escenas"], 1):
        out = tmp / f"e{i:02d}_{w}x{h}.mp4"
        dur = float(e["dur"])
        tr = XFADE.get(e.get("transicion", plan.get("transicion", "corte")), "fade")
        es_ultima = i == n_esc and not hay_cierre
        durs.append(dur)
        trans.append(None if es_ultima else tr)
        if tr and not es_ultima:
            dur += T  # se estira para que el fundido no corra los tiempos de lo que sigue
        if "color" in e:
            escena_color(e["color"], dur, w, h, fps, out)
        else:
            src = base / e["src"].replace("{formato}", f"{FORMATO_DE.get((w, h), '9x16')}")
            if not src.exists():
                sys.exit(f"No existe {src}")
            foco = e.get("foco")
            entera = e.get("encuadre", plan.get("encuadre")) == "entera"
            if src.suffix.lower() in EXT_VIDEO:
                escena_clip(src, dur, e.get("desde", 0), foco, w, h, fps, out, entera)
            else:
                if entera:
                    src = foto_entera(src, w * 2, h * 2, tmp)
                    foco = None
                escena_foto(src, dur, e.get("mov", "acercar" if not entera else "fijo"), foco, w, h, fps, out)
        partes.append(out)
    if plan.get("cierre"):
        out = tmp / f"cierre_{w}x{h}.mp4"
        c_cierre = cierre_con_marca(plan["cierre"])
        escena_cierre(c_cierre, base, w, h, fps, out, tmp)
        partes.append(out)
        durs.append(float(c_cierre.get("dur", 2.5)))
        trans.append(None)

    video_base = tmp / f"base_{w}x{h}.mp4"
    if any(trans):
        # Encadena con xfade donde haya transición; donde no, concat directo
        entradas, filtro, prev, t_acum = [], [], "[n0]", 0.0
        norm = f"settb=AVTB,fps={fps},format=yuv420p"  # misma base de tiempo en todo (xfade lo exige)
        for k, p in enumerate(partes):
            entradas += ["-i", str(p)]
            filtro.append(f"[{k}:v]{norm}[n{k}]")
        for k in range(1, len(partes)):
            t_acum += durs[k - 1]
            sal = f"[v{k}]"
            if trans[k - 1]:
                filtro.append(f"{prev}[n{k}]xfade=transition={trans[k - 1]}:duration={T}:offset={t_acum:.3f}{sal}")
            else:
                # corte seco: se recorta lo anterior a su duración y se concatena
                filtro.append(f"{prev}trim=0:{t_acum:.3f},setpts=PTS-STARTPTS[a{k}];"
                              f"[n{k}]setpts=PTS-STARTPTS[b{k}];[a{k}][b{k}]concat=n=2:v=1:a=0,{norm}{sal}")
            prev = sal
        correr(["ffmpeg", "-y", *entradas, "-filter_complex", ";".join(filtro), "-map", prev,
                "-r", str(fps), *ENC, str(video_base)])
    else:
        lista = tmp / f"lista_{w}x{h}.txt"
        lista.write_text("".join(f"file '{p}'\n" for p in partes))
        correr(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(video_base)])
    total = duracion(video_base)

    audio = mezclar_audio(plan, base, total, tmp, f"{w}x{h}")
    entradas = ["-i", str(video_base)]
    filtros = []
    n = 1
    if audio:
        entradas += ["-i", str(audio)]
        n += 1

    vf = "null"
    if plan.get("subtitulos"):
        alto_real = h * 2 if borrador else h
        ass = tmp / f"subs_{alto_real}.ass"
        pos = (plan.get("subtitulos_pos") or {}).get(FORMATO_DE.get((w, h)))
        ass.write_text(ass_para_formato((base / plan["subtitulos"]).read_text(encoding="utf-8"), alto_real, pos),
                       encoding="utf-8")
        vf = f"subtitles='{str(ass).replace(':', chr(92) + ':')}'"
        carpeta_fuentes = (base / plan["fuentes"]) if plan.get("fuentes") else RAIZ / "fuentes"
        if carpeta_fuentes.exists():
            fd = str(carpeta_fuentes.resolve()).replace(":", r"\:")
            vf += f":fontsdir='{fd}'"
        if borrador:  # el .ass está pensado a resolución completa: se escala el video al revés
            vf = f"scale={w * 2}:{h * 2},{vf},scale={w}:{h}"
    lf = plan.get("logo_fijo")
    if lf:
        m = cargar_marca()
        ruta_logo = base / lf["archivo"] if lf.get("archivo") else Path(archivo_marca(m, g(m, "logo")))
        entradas += ["-i", str(ruta_logo)]
        t_fin = total - (float(cierre_con_marca(plan["cierre"]).get("dur", 2.5)) if plan.get("cierre") else 0)
        lw = round(w * lf.get("ancho", 0.32)) // 2 * 2
        filtros.append(f"[{n}:v]scale={lw}:-1[lg]")
        filtros.append(f"[0:v][lg]overlay=(W-w)/2:{h}*{lf.get('y', 0.86)}-h/2:enable='lt(t,{t_fin:.2f})'[vl]")
        filtros.append(f"[vl]{vf}[v]")
        n += 1
    else:
        filtros.append(f"[0:v]{vf}[v]")

    mapa = ["-map", "[v]"]
    if audio:
        mapa += ["-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", str(AUDIO_HZ), "-ac", "2"]

    correr(["ffmpeg", "-y", *entradas, "-filter_complex", ";".join(filtros), *mapa,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast" if borrador else "medium",
            "-crf", "28" if borrador else "18", "-r", str(fps), "-t", f"{total:.3f}", "-movflags", "+faststart",
            str(salida)])
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--borrador", action="store_true", help="mitad de resolución y calidad baja, para revisar rápido")
    ap.add_argument("--formatos", help="ej. 9x16,4x5 (pisa lo del plan)")
    ap.add_argument("--sin-musica", action="store_true", help="arma solo con voz y efectos (ignora la música del plan)")
    a = ap.parse_args()

    ruta_plan = Path(a.plan).resolve()
    base = ruta_plan.parent
    plan = json.loads(ruta_plan.read_text(encoding="utf-8"))
    fps = plan.get("fps", 30)
    if a.sin_musica:
        plan["sin_musica"] = True
    formatos = a.formatos.split(",") if a.formatos else plan.get("formatos", ["9x16", "4x5"])

    salida = base / plan.get("salida", "salida/video.mp4")
    salida.parent.mkdir(parents=True, exist_ok=True)

    tmp = Path(tempfile.mkdtemp(prefix="motor-"))
    try:
        for f in formatos:
            if f not in FORMATOS:
                sys.exit(f"Formato desconocido: {f} (válidos: {', '.join(FORMATOS)})")
            w, h = FORMATOS[f]
            if a.borrador:
                w, h = (w // 2 + 1) // 2 * 2, (h // 2 + 1) // 2 * 2  # mitad, redondeada a par (h264)
            out = salida.with_name(f"{salida.stem}_{f}{'_borrador' if a.borrador else ''}{salida.suffix}")
            total = render(plan, base, w, h, fps, out, a.borrador, tmp)
            print(f"OK {out} · {w}x{h} · {total:.2f}s")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
