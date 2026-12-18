"""Utilidades compartidas del pipeline: rutas, configuración, claves, log de costos y ffmpeg."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:  # python-dotenv es opcional si las claves vienen del entorno
    pass


# ---------- configuración ----------

def load_yaml(path: Path | str) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def config() -> dict:
    return load_yaml(ROOT / "config.yaml")


def brief(out: Path) -> dict:
    return load_yaml(out / "brief.yaml")


def brand(out: Path) -> dict:
    return load_yaml(out / "brand.yaml")


def brand_dir(out: Path) -> Path:
    return ROOT / "marcas" / brief(out)["marca"]


def shots(out: Path) -> dict:
    return json.loads((out / "shots.json").read_text(encoding="utf-8"))


def api_key(name: str, required: bool = True) -> str | None:
    """Lee una clave del entorno/.env. Nunca la imprime.

    En Claude Code en la nube la clave la inyecta un proxy: ahí se exporta
    CLAVES_POR_PROXY=1 y se manda un valor de relleno que el proxy reemplaza.
    """
    value = os.getenv(name)
    if not value and os.getenv("CLAVES_POR_PROXY"):
        return "proxy-injected"
    if not value and required:
        sys.exit(f"Falta {name}. Cargala en videos-ia/.env (ver .env.example).")
    return value


# ---------- carpetas de salida ----------

def new_out_dir(proyecto: str) -> Path:
    base = ROOT / "output" / proyecto
    base.mkdir(parents=True, exist_ok=True)
    hoy = dt.date.today().isoformat()
    n = 1
    while (base / f"{hoy}_v{n}").exists():
        n += 1
    out = base / f"{hoy}_v{n}"
    out.mkdir()
    return out


def out_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--out", required=True, type=Path,
                        help="carpeta de la corrida, ej. output/cool-bodegas/2026-12-18_v1")
    parser.add_argument("--solo-escena", type=int, help="procesar solo esta escena")


def escenas(out: Path, solo: int | None) -> list[dict]:
    todas = shots(out)["escenas"]
    if solo is None:
        return todas
    sel = [e for e in todas if e["id"] == solo]
    if not sel:
        sys.exit(f"No existe la escena {solo}")
    return sel


# ---------- costos ----------

def log_costo(out: Path, api: str, detalle: str, usd: float) -> None:
    linea = {"fecha": dt.datetime.now().isoformat(timespec="seconds"),
             "api": api, "detalle": detalle, "usd_estimado": round(usd, 4)}
    with open(out / "costos.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(linea, ensure_ascii=False) + "\n")


def resumen_costos(out: Path) -> str:
    p = out / "costos.jsonl"
    if not p.exists():
        return "Sin llamadas pagas registradas."
    total: dict[str, float] = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        total[d["api"]] = total.get(d["api"], 0) + d["usd_estimado"]
    partes = [f"{k}: USD {v:.2f}" for k, v in total.items()]
    return " | ".join(partes) + f" | TOTAL estimado: USD {sum(total.values()):.2f}"


# ---------- ffmpeg ----------

def ffmpeg(*args: str) -> None:
    if not shutil.which("ffmpeg"):
        sys.exit("No encuentro ffmpeg. Instalalo (Mac: brew install ffmpeg).")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args]
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit("ffmpeg falló con: " + " ".join(cmd))


def duracion(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def recortar_vertical(src: Path, dst: Path, w: int = 1080, h: int = 1920) -> None:
    ffmpeg("-i", str(src), "-vf",
           f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
           "-frames:v", "1", str(dst))


def palabras(texto: str) -> list[str]:
    return re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ']+", texto)


def aplicar_pronunciacion(texto: str, pron: dict[str, str]) -> str:
    for original, fonetica in (pron or {}).items():
        texto = re.sub(rf"(?<!\w){re.escape(original)}(?!\w)", fonetica, texto)
    return texto
