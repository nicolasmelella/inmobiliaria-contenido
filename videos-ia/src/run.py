"""Corre el pipeline completo, en orden.

Ejemplos:
  python run.py --brief ../briefs/cool-bodegas.yaml --shots ../briefs/cool-bodegas.shots.json
  python run.py --brief ../briefs/cool-bodegas.yaml --out ../output/cool-bodegas/2026-12-18_v1 --desde 3 --solo-escena 3
  python run.py ... --motor-video grok --final --imagenes-aprobadas
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from common import ROOT, config, load_yaml, new_out_dir, resumen_costos

SRC = Path(__file__).resolve().parent


def paso(script: str, *args: str) -> int:
    print(f"\n=== {script} ===")
    return subprocess.run([sys.executable, str(SRC / script), *args]).returncode


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", required=True, type=Path)
    ap.add_argument("--shots", type=Path, help="shots.json escrito por Claude (para corridas nuevas)")
    ap.add_argument("--out", type=Path, help="re-usar una corrida existente")
    ap.add_argument("--desde", type=int, default=1, choices=range(1, 6), help="paso desde el que arrancar")
    ap.add_argument("--hasta", type=int, default=5, choices=range(1, 6))
    ap.add_argument("--solo-escena", type=int)
    ap.add_argument("--motor-video", choices=["kenburns", "grok"])
    ap.add_argument("--final", action="store_true", help="grok: modelo final en vez de lite")
    ap.add_argument("--imagenes-aprobadas", action="store_true",
                    help="no frenar a revisar imágenes antes de generar videos pagos")
    a = ap.parse_args()

    b = load_yaml(a.brief)
    out = a.out or new_out_dir(b.get("proyecto", a.brief.stem))
    out = out.resolve()
    print(f"Corrida: {out.relative_to(ROOT)}")
    solo = ["--solo-escena", str(a.solo_escena)] if a.solo_escena else []
    motor = a.motor_video or config()["videos"]["motor"]

    def ok(code: int) -> None:
        if code != 0:
            print(f"\nSe frenó el pipeline. Corrida: {out.relative_to(ROOT)}")
            sys.exit(code)

    if a.desde <= 1 <= a.hasta:
        shots = a.shots or (out / "shots.json")
        ok(paso("01_guion.py", "--brief", str(a.brief), "--shots", str(shots), "--out", str(out)))
    if a.desde <= 2 <= a.hasta:
        ok(paso("02_imagenes.py", "--out", str(out), *solo))
    if a.desde <= 3 <= a.hasta:
        if motor == "grok" and not a.imagenes_aprobadas:
            print(f"\nRevisá las imágenes en {out / 'img'} antes de gastar en videos.")
            if not sys.stdin.isatty() or input("¿Generar los videos con Grok? [s/N] ").strip().lower() != "s":
                print("Frenado. Cuando estén OK: --desde 3 --imagenes-aprobadas --out " + str(out))
                sys.exit(0)
        extra = ["--motor", motor] + (["--final"] if a.final else [])
        ok(paso("03_videos.py", "--out", str(out), *solo, *extra))
    if a.desde <= 4 <= a.hasta and not a.solo_escena:
        ok(paso("04_voz.py", "--out", str(out)))
    elif a.solo_escena and a.desde <= 4:
        print("\n(--solo-escena: no se regenera la voz; se reusa audio/voz.mp3)")
    if a.desde <= 5 <= a.hasta:
        ok(paso("05_edicion.py", "--out", str(out)))

    print("\nCostos: " + resumen_costos(out))
    print("Antes de pautar, pasá el checklist de QA (guía, paso 9).")


if __name__ == "__main__":
    main()
