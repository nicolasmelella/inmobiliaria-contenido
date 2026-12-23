"""Paso 5: edición → final_9x16.mp4 y final_4x5.mp4.

1. Corta cada clip al ritmo de la voz (cada escena dura hasta que empieza la siguiente frase).
2. Agrega una placa final con logo + CTA (si hay logo.png y placa_final_seg > 0).
3. Mezcla voz + música (si hay musica.mp3) con fade out.
4. Quema logo y subtítulos (2-4 palabras por bloque, zona segura) en 9x16 y 4x5.
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from common import brand, brand_dir, brief, config, duracion, ffmpeg, shots

FORMATOS = {"9x16": (1080, 1920), "4x5": (1080, 1350)}
CROP_4X5 = "crop=1080:1350:0:285"


def ass_color(hex_rgb: str) -> str:
    h = hex_rgb.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def ts(s: float) -> str:
    h, rem = divmod(max(s, 0), 3600)
    m, sec = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{sec:05.2f}"


def bloques(palabras: list[dict], por_bloque: int) -> list[dict]:
    out, actual = [], []
    for p in palabras:
        actual.append(p)
        abreviatura = p["texto"].lower() in ("av.", "dr.", "sr.", "sra.")
        corte = (p["texto"][-1] in ".,;:?!" and not abreviatura) or len(actual) >= por_bloque
        if corte:
            out.append(actual)
            actual = []
    if actual:
        out.append(actual)
    res = []
    for i, b in enumerate(out):
        fin = out[i + 1][0]["inicio"] if i + 1 < len(out) else b[-1]["fin"] + 0.3
        texto = " ".join(x["texto"] for x in b)
        if not texto.lower().endswith("av."):  # abreviaturas conservan el punto
            texto = texto.rstrip(".,;:")
        res.append({"texto": texto, "inicio": b[0]["inicio"],
                    "fin": min(fin, b[-1]["fin"] + 0.6)})
    return res


ROTULOS = {  # tipo: (tamaño, color de caja, y en 9x16, mayúsculas)
    "titulo": (88, "principal", 640, True),
    "etiqueta": (60, "celeste", 700, True),
    "direccion": (50, "oscuro", 1290, False),
}


def escribir_ass(path: Path, subs: list[dict], fmt: str, marca: dict, mayus: bool,
                 rotulos: list[dict] | None = None) -> None:
    w, h = FORMATOS[fmt]
    caja = marca.get("estilo_video", {}).get("subs_caja")
    size, margen = (78, 430) if fmt == "9x16" else (66, 90)
    font = marca.get("tipografia_subs", "Inter")
    blanco = ass_color(marca["colores"].get("claro", "#FFFFFF"))
    acento = ass_color(marca["colores"].get("principal", "#FF5A1F"))
    lineas = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        (f"Style: Sub,{font},{size},{blanco},{acento},{ass_color(caja)},&H00000000,-1,0,0,0,100,100,0,0,3,16,0,2,80,80,{margen},1"
         if caja else
         f"Style: Sub,{font},{size},{blanco},{acento},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,{margen},1"),
    ]
    for tipo, (tam, color, _, _) in ROTULOS.items():
        caja = ass_color(marca["colores"].get(color, marca["colores"].get("principal", "#000000")))
        tam = tam if fmt == "9x16" else int(tam * 0.85)
        lineas.append(f"Style: {tipo},{font},{tam},{blanco},{blanco},{caja},&H00000000,-1,0,0,0,100,100,1,0,3,22,0,5,60,60,0,1")
    lineas += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for r in rotulos or []:
        _, _, y, may = ROTULOS[r["tipo"]]
        y = y if fmt == "9x16" else y - 285  # el 4x5 es un recorte desde y=285
        t = r["texto"].upper() if may else r["texto"]
        lineas.append(f"Dialogue: 1,{ts(r['inicio'])},{ts(r['fin'])},{r['tipo']},,0,0,0,,"
                      f"{{\\an5\\pos(540,{y})\\fad(250,200)}}{t}")
    for s in subs:
        t = s["texto"].upper() if mayus else s["texto"]
        lineas.append(f"Dialogue: 0,{ts(s['inicio'])},{ts(s['fin'])},Sub,,0,0,0,,{t}")
    path.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def ruta_filtro(p: Path) -> str:
    return str(p).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def placa(out: Path, logo: Path, seg: float, marca: dict, cta: str, fps: int, fontfile: Path | None) -> Path:
    dst = out / "norm" / "placa.mp4"
    estilo = marca.get("estilo_video", {})
    fondo = marca["colores"].get("placa", marca["colores"].get("oscuro", "#1A1A1A")).lstrip("#")
    grad = estilo.get("placa_gradiente")
    fuente = (f"gradients=s=1080x1920:c0=0x{grad[0].lstrip('#')}:c1=0x{grad[1].lstrip('#')}:n=2"
              f":x0=0:y0=0:x1=1080:y1=1920:speed=0.00001:r={fps}:d={seg}"
              if grad else f"color=c=0x{fondo}:s=1080x1920:r={fps}:d={seg}")
    texto = cta.replace("'", "’").replace(":", r"\:")
    font = f"fontfile='{ruta_filtro(fontfile)}':" if fontfile else "font='Inter':"
    web = estilo.get("placa_web", "").replace(":", r"\:")
    color_web = marca["colores"].get("arena", "#FFFFFF").lstrip("#")
    extra = (f"drawtext={font}text='{web}':fontsize=40:fontcolor=0x{color_web}:x=(w-text_w)/2:y=h/2+240,"
             if web else "")
    ffmpeg("-f", "lavfi", "-i", fuente, "-i", str(logo),
           "-filter_complex",
           f"[1:v]scale=520:-1[l];[0:v][l]overlay=(W-w)/2:(H-h)/2-160,"
           f"drawtext={font}text='{texto}':fontsize=76:fontcolor=white:x=(w-text_w)/2:y=h/2+120,{extra}"
           f"fade=t=in:st=0:d=0.4,format=yuv420p",
           "-t", f"{seg}", "-c:v", "libx264", "-crf", "18", str(dst))
    return dst


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    out: Path = args.out
    cfg = config()["edicion"]
    fps = cfg["fps"]
    marca, b, bdir = brand(out), brief(out), brand_dir(out)
    logo = bdir / "logo.png"
    musica = bdir / "musica.mp3"
    fonts = sorted(p for p in (bdir / "fonts").glob("*") if p.suffix.lower() in (".ttf", ".otf"))
    # logo de la esquina: logo_esquina.png si existe (ej. horizontal), si no logo.png
    logo_esq = bdir / "logo_esquina.png" if (bdir / "logo_esquina.png").exists() else logo
    esq = marca.get("logo_esquina", {})
    estilo = {**marca.get("estilo_video", {}), **b.get("estilo_video", {})}
    marca = {**marca, "estilo_video": estilo}
    d = float(estilo.get("fundido_seg", 0))
    voz = out / "audio" / "voz.mp3"
    tiempos = {r["id"]: r for r in json.loads((out / "audio" / "escenas.json").read_text())}
    palabras = json.loads((out / "audio" / "palabras.json").read_text(encoding="utf-8"))

    norm = out / "norm"
    if norm.exists():
        shutil.rmtree(norm)
    norm.mkdir()

    # 1. duración de cada escena = desde que empieza su frase hasta que empieza la siguiente
    esc = shots(out)["escenas"]
    ids = [e["id"] for e in esc]
    tinte = None
    if estilo.get("tinte"):
        h = estilo["tinte"].lstrip("#")
        r_, g_, b_ = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        op, velo = estilo.get("tinte_opacidad", 0.35), estilo.get("velo_inferior", 0.55)
        tinte = norm / "tinte.png"
        ffmpeg("-f", "lavfi", "-i", "color=c=black:s=1080x1920,format=rgba", "-vf",
               f"geq=r='if(lt(Y,H*0.5),{r_},0)':g='if(lt(Y,H*0.5),{g_},0)':b='if(lt(Y,H*0.5),{b_},0)'"
               f":a='if(lt(Y,H*0.5),255*{op}*(1-Y/(H*0.5)),if(gt(Y,H*0.55),255*{velo}*(Y-H*0.55)/(H*0.45),0))'",
               "-frames:v", "1", str(tinte))
    grade = f",{estilo['grade']}" if estilo.get("grade") else ""
    lista, durs, rotulos = [], [], []
    for i, n in enumerate(ids):
        inicio = 0.0 if i == 0 else tiempos[n]["inicio"]
        fin = tiempos[ids[i + 1]]["inicio"] if i + 1 < len(ids) else tiempos[n]["fin"] + cfg["cola_final_seg"]
        dur = round(fin - inicio, 3)
        durs.append(dur)
        r = esc[i].get("rotulo")
        if r:
            rotulos.append({"tipo": r["tipo"], "texto": r["texto"], "inicio": inicio + 0.25, "fin": fin - 0.1})
        largo = dur + d  # cada clip se pisa d segundos con el siguiente (fundido)
        dst = norm / f"{n}.mp4"
        base = (f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={fps},"
                f"tpad=stop_mode=clone:stop_duration=5,trim=duration={largo},setpts=PTS-STARTPTS{grade}")
        if tinte:
            ffmpeg("-i", str(out / "clips" / f"{n}.mp4"), "-i", str(tinte), "-an", "-filter_complex",
                   f"[0:v]{base}[v];[v][1:v]overlay=0:0,format=yuv420p", "-c:v", "libx264", "-crf", "18", str(dst))
        else:
            ffmpeg("-i", str(out / "clips" / f"{n}.mp4"), "-an", "-vf", f"{base},format=yuv420p",
                   "-c:v", "libx264", "-crf", "18", str(dst))
        lista.append(dst)

    # 2. placa final
    con_placa = logo.exists() and cfg["placa_final_seg"] > 0
    if con_placa:
        lista.append(placa(out, logo, cfg["placa_final_seg"], marca, b.get("cta_placa", ""), fps,
                           fonts[0] if fonts else None))

    mudo = out / "video_mudo.mp4"
    if d > 0:  # fundidos: cada plano arranca justo cuando empieza su frase
        entradas, cadena, prev, acum = [], [], "[0:v]", 0.0
        for p in lista:
            entradas += ["-i", str(p)]
        for k in range(1, len(lista)):
            acum += durs[k - 1]
            cadena.append(f"{prev}[{k}:v]xfade=transition=fade:duration={d}:offset={acum:.3f}[x{k}]")
            prev = f"[x{k}]"
        ffmpeg(*entradas, "-filter_complex", ";".join(cadena), "-map", prev, "-c:v", "libx264",
               "-crf", "18", "-pix_fmt", "yuv420p", str(mudo))
    else:
        (norm / "lista.txt").write_text("".join(f"file '{p.name}'\n" for p in lista))
        ffmpeg("-f", "concat", "-safe", "0", "-i", str(norm / "lista.txt"), "-c", "copy", str(mudo))
    total = duracion(mudo)
    fin_logo = total - cfg["placa_final_seg"] if con_placa else total + 1

    # 3. voz + música
    con_audio = out / "con_audio.mp4"
    if musica.exists():
        fx = (f"[2:a]volume={cfg['musica_volumen']},atrim=0:{total},afade=t=out:st={max(total - 2, 0):.2f}:d=2[m];"
              f"[1:a]apad[v];[v][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total}[a]")
        ffmpeg("-i", str(mudo), "-i", str(voz), "-stream_loop", "-1", "-i", str(musica),
               "-filter_complex", fx, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
               "-c:a", "aac", "-b:a", "192k", "-t", f"{total}", str(con_audio))
    else:
        print("(sin musica.mp3: el video va solo con voz)")
        ffmpeg("-i", str(mudo), "-i", str(voz), "-filter_complex", f"[1:a]apad,atrim=0:{total}[a]",
               "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(con_audio))

    # 4. subtítulos + logo por formato
    subs = bloques(palabras, cfg["palabras_por_subtitulo"])
    # mientras hay un título grande en pantalla no se muestra el subtítulo (dirían lo mismo)
    titulos = [(r["inicio"] - 0.3, r["fin"] + 0.2) for r in rotulos if r["tipo"] == "titulo"]
    subs = [x for x in subs if not any(a <= (x["inicio"] + x["fin"]) / 2 <= z for a, z in titulos)]
    fontsdir = f":fontsdir='{ruta_filtro(bdir / 'fonts')}'" if fonts else ""
    for fmt in b.get("formatos", ["9x16"]):
        ass = out / f"subs_{fmt}.ass"
        escribir_ass(ass, subs, fmt, marca, cfg["subtitulos_mayusculas"], rotulos)
        base = "[0:v]" if fmt == "9x16" else f"[0:v]{CROP_4X5}[c];[c]"
        sub = f"subtitles='{ruta_filtro(ass)}'{fontsdir}"
        if logo.exists():
            ancho = esq.get("ancho", 220) if fmt == "9x16" else int(esq.get("ancho", 220) * 0.85)
            mx, my = (60, 260) if fmt == "9x16" else (45, 45)
            x = f"{mx}" if esq.get("lado") == "izquierda" else f"W-w-{mx}"
            fx = f"[1:v]scale={ancho}:-1[logo];{base}[logo]overlay={x}:{my}:enable='lt(t,{fin_logo:.2f})',{sub}[v]"
            entradas = ["-i", str(con_audio), "-i", str(logo_esq)]
        else:
            fx = f"{base}{sub}[v]" if fmt == "9x16" else f"[0:v]{CROP_4X5},{sub}[v]"
            entradas = ["-i", str(con_audio)]
        dst = out / f"final_{fmt}.mp4"
        ffmpeg(*entradas, "-filter_complex", fx, "-map", "[v]", "-map", "0:a",
               "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
               "-movflags", "+faststart", str(dst))
        print(f"Listo: {dst.relative_to(out.parent.parent.parent)} ({duracion(dst):.1f}s)")

    if not logo.exists():
        print("(sin logo.png en la carpeta de marca: no hay logo ni placa final)")


if __name__ == "__main__":
    main()
