#!/usr/bin/env bash
# Prueba de humo: arma un video completo SIN servicios externos (sin ElevenLabs ni Whisper).
# Genera imágenes y audio de mentira con ffmpeg, subtítulos con tiempos inventados, borrador, final y hoja.
#   bash tests/prueba_humo.sh
set -euo pipefail
cd "$(dirname "$0")/.."
T=tests/_humo; rm -rf "$T"; mkdir -p "$T/img"
# La prueba usa una marca propia (no toca marca/marca.json del proyecto)
export MOTOR_MARCA="$PWD/$T/marca.json"

ffmpeg -loglevel error -y -f lavfi -i "testsrc2=s=1600x1200:d=1" -frames:v 1 "$T/img/a.jpg"
ffmpeg -loglevel error -y -f lavfi -i "mandelbrot=s=1200x1800" -frames:v 1 "$T/img/b.jpg"
ffmpeg -loglevel error -y -f lavfi -i "testsrc=s=1920x1080:r=30:d=4" -c:v libx264 -pix_fmt yuv420p "$T/img/clip.mp4"
ffmpeg -loglevel error -y -f lavfi -i "color=c=white:s=600x200,format=rgba" -frames:v 1 "$T/logo.png"
ffmpeg -loglevel error -y -f lavfi -i "sine=f=220:d=7" -ac 1 "$T/voz.mp3"
ffmpeg -loglevel error -y -f lavfi -i "sine=f=330:d=4" -ac 2 "$T/musica.mp3"
python3 motor/sonido.py local whoosh --segundos 0.6 --salida "$T/whoosh.mp3" >/dev/null
python3 motor/sonido.py local acento --segundos 1.2 --salida "$T/acento.mp3" >/dev/null

cat > "$T/marca.json" <<'EOF'
{"nombre": "Prueba", "colores": {"fondo": "#1A1A2E", "texto": "#FFFFFF", "acento": "#FFC400", "borde": "#000000"},
 "fuentes": {}, "logo": "logo.png", "cta": {"texto": "Pedí tu tasación", "color": "#FFC400", "estilo": "rellena"}}
EOF
cat > "$T/guion.txt" <<'EOF'
¿Publicaste tu depto? | y no te llaman
Puede ser el precio | no la propiedad
Pedí tu tasación
EOF
cat > "$T/palabras.json" <<'EOF'
[{"palabra":"¿Publicaste","inicio":0.2,"fin":0.7},{"palabra":"tu","inicio":0.7,"fin":0.8},{"palabra":"depto?","inicio":0.8,"fin":1.3},{"palabra":"y","inicio":1.4,"fin":1.5},{"palabra":"no","inicio":1.5,"fin":1.7},{"palabra":"te","inicio":1.7,"fin":1.8},{"palabra":"llaman","inicio":1.8,"fin":2.5},{"palabra":"Puede","inicio":3.0,"fin":3.3},{"palabra":"ser","inicio":3.3,"fin":3.5},{"palabra":"el","inicio":3.5,"fin":3.6},{"palabra":"precio","inicio":3.6,"fin":4.1},{"palabra":"no","inicio":4.2,"fin":4.4},{"palabra":"la","inicio":4.4,"fin":4.5},{"palabra":"propiedad","inicio":4.5,"fin":5.1},{"palabra":"Pedí","inicio":5.6,"fin":5.9},{"palabra":"tu","inicio":5.9,"fin":6.0},{"palabra":"tasación","inicio":6.0,"fin":6.8}]
EOF
cat > "$T/plan.json" <<'EOF'
{
  "salida": "salida/video.mp4",
  "voz": "voz.mp3",
  "musica": "musica.mp3", "musica_db": -24, "musica_ducking": true,
  "musica_cierre": {"db": -18, "fundido": 0.6},
  "efectos": [{"archivo": "whoosh.mp3", "t": 2.3, "db": -9}],
  "audio_cierre": {"efecto": "acento.mp3", "db": -9, "antes": 0.1, "fundido": 0.4},
  "subtitulos": "subs.ass",
  "transicion": "fundido",
  "escenas": [
    {"src": "img/a.jpg", "dur": 2.5, "mov": "acercar", "foco": [0.5, 0.3]},
    {"src": "img/clip.mp4", "dur": 2.5, "desde": 0.5, "transicion": "corte"},
    {"src": "img/b.jpg", "dur": 2.0, "mov": "izquierda"}
  ],
  "cierre": true
}
EOF

# Pausas: voz de mentira con 2 silencios internos de 0,7 s -> quedan en 0,3 s (-0,8 s) y se reajustan palabras y plan
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc='0.3*sin(2*PI*220*t)*lt(mod(t\,1.5)\,0.8)':d=4.2" -ac 1 "$T/voz_pausas.mp3"
python3 motor/pausas.py acortar "$T/voz_pausas.mp3" "$T/voz_pausas_corta.mp3" | tail -1
printf '[{"palabra":"a","inicio":0.1,"fin":0.7},{"palabra":"b","inicio":1.6,"fin":2.2},{"palabra":"c","inicio":3.1,"fin":3.7}]' > "$T/pal_pausas.json"
printf '{"escenas":[{"src":"x","dur":1.5},{"src":"y","dur":2.7}],"efectos":[{"archivo":"w","t":3.0}]}' > "$T/plan_pausas.json"
python3 motor/pausas.py remapear "$T/voz_pausas_corta.cortes.json" --palabras "$T/pal_pausas.json" --plan "$T/plan_pausas.json" >/dev/null
python3 - "$T" <<'PY'
import json, subprocess, sys
t = sys.argv[1]
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{t}/voz_pausas_corta.mp3"], capture_output=True, text=True).stdout)
assert 3.3 < d < 3.5, d
p = json.load(open(f"{t}/pal_pausas.json")); assert abs(p[2]["inicio"] - 2.3) < 0.05, p
q = json.load(open(f"{t}/plan_pausas.json")); assert abs(q["escenas"][0]["dur"] - 1.1) < 0.05 and abs(q["efectos"][0]["t"] - 2.2) < 0.05, q
print(f"pausas OK ({d:.2f} s)")
PY
printf '[{"palabra":"a","inicio":0.0,"fin":1.0},{"palabra":"b","inicio":2.0,"fin":3.0}]' > "$T/pal_viejas.json"
printf '[{"palabra":"a","inicio":0.0,"fin":0.5},{"palabra":"b","inicio":1.0,"fin":1.5}]' > "$T/pal_nuevas.json"
printf '{"escenas":[{"src":"x","dur":1.5},{"src":"y","dur":2.0}],"efectos":[{"archivo":"w","t":1.1}]}' > "$T/plan_re.json"
printf '{"escenas":[{"id":"x","dur":1.5,"partes":[{"t":0.5},{"t":-1}]},{"id":"y","dur":2.0,"t_texto":1.0}]}' > "$T/esc_re.json"
python3 motor/realinear.py --viejas "$T/pal_viejas.json" --nuevas "$T/pal_nuevas.json" --plan "$T/plan_re.json" --escenas "$T/esc_re.json" >/dev/null
python3 - "$T" <<'PY'
import json, sys
t = sys.argv[1]
p = json.load(open(f"{t}/plan_re.json")); e = json.load(open(f"{t}/esc_re.json"))
assert [x["dur"] for x in p["escenas"]] == [0.75, 1.25], p
assert abs(p["efectos"][0]["t"] - 0.35) < 0.01, p  # pegado al corte: 0,4 s antes
assert e["escenas"][0]["partes"][0]["t"] == 0.25 and e["escenas"][0]["partes"][1]["t"] == -1, e
assert abs(e["escenas"][1]["t_texto"] - 0.5) < 0.01, e
print("realinear OK")
PY
python3 motor/subtitulos.py --guion "$T/guion.txt" --palabras "$T/palabras.json" --salida "$T/subs.ass" --hasta 7.0
python3 motor/armar.py "$T/plan.json" --borrador --sin-musica
python3 motor/armar.py "$T/plan.json"
python3 motor/hoja.py "$T/salida/video_9x16.mp4" "$T/salida/hoja_9x16.jpg" --ass "$T/subs.ass"
python3 motor/hoja.py "$T/salida/video_4x5.mp4" "$T/salida/hoja_4x5.jpg" --ass "$T/subs.ass"
dim() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$1"; }
[ "$(dim "$T/salida/video_9x16.mp4")" = "1080,1920" ] || { echo "FALLA 9:16"; exit 1; }
[ "$(dim "$T/salida/video_4x5.mp4")" = "1080,1350" ] || { echo "FALLA 4:5"; exit 1; }
# Audio: AAC estéreo a 48 kHz, normalizado (≈ −14 LUFS, pico real ≤ −1,5 dBTP)
for v in "$T/salida/video_9x16.mp4" "$T/salida/video_4x5_borrador.mp4"; do
  a=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels -of csv=p=0 "$v")
  [ "$a" = "48000,2" ] || { echo "FALLA audio $v: $a"; exit 1; }
done
ffmpeg -hide_banner -nostats -i "$T/salida/video_9x16.mp4" -af ebur128=peak=true -f null - 2>&1 | python3 -c '
import re, sys
t = sys.stdin.read().split("Summary:")[-1]
i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", t).group(1)); p = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", t).group(1))
assert -15.5 <= i <= -12.5 and p <= -1.0, (i, p)
print(f"audio OK ({i} LUFS, pico {p} dBTP)")'

# Placas: sobre foto, sobre un cuadro del video y sobre color
# p1: logo, CTA y acento salen solos de la marca
python3 motor/placa.py --texto "¿Cuánto vale *tu propiedad*? | Tasamos con datos" --imagen "$T/img/b.jpg" --salida "$T/salida/placas/p1"
python3 motor/placa.py --texto "*Belgrano* para invertir | lo que tenés que saber" --video "$T/img/clip.mp4" --t 2.0 \
  --logo "$T/logo.png" --cta "Hablemos de tu inversión" --estilo-cta rellena --color-cta "#FFC400" --formatos 1x1,4x5,9x16 \
  --salida "$T/salida/placas/p2"
python3 motor/placa.py --texto "Lotes *para construir*" --fondo "#F2EFE6" --color-acento "#C2410C" \
  --sin-logo --cta "Quiero vender" --estilo-cta contorno --salida "$T/salida/placas/p3"
# p4: etiqueta con degradado arriba del título
python3 motor/placa.py --texto "Descubrí el estilo de vida | que buscás" --etiqueta "Propiedades seleccionadas" \
  --imagen "$T/img/a.jpg" --salida "$T/salida/placas/p4"
python3 - "$T/salida/placas" <<'PY'
import sys
from pathlib import Path
from PIL import Image
esperado = {"1x1": (1080, 1080), "4x5": (1080, 1350), "9x16": (1080, 1920)}
n = 0
for f in Path(sys.argv[1]).glob("*.png"):
    fmt = f.stem.split("_")[-1]
    assert Image.open(f).size == esperado[fmt], f
    n += 1
assert n == 9, n
print(f"placas OK ({n})")
PY
# Explainer (marca separada, sin voz: ritmo estimado) en 9:16 y 4:5
E="$T/explainer"; mkdir -p "$E"
cp explainer/ejemplo/plan.json "$E/plan.json"
python3 - "$E/plan.json" <<'PY'
import json, sys
p = sys.argv[1]; d = json.load(open(p)); d.pop("voz"); d.pop("palabras"); json.dump(d, open(p, "w"), ensure_ascii=False)
PY
cp "$T/img/a.jpg" "$E/foto.jpg"
printf '{"colores": {"acento": "#22C55E"}, "fuentes": {}, "logo": "%s", "cta": {"texto": "Seguinos"}}' "$PWD/$T/logo.png" > "$E/marca.json"
python3 explainer/explainer.py "$E/plan.json" --marca "$E/marca.json" --borrador | tail -1
python3 explainer/explainer.py "$E/plan.json" --marca "$E/marca.json" --formato 4x5 | tail -1
[ "$(dim "$E/salida/explainer_9x16_borrador.mp4")" = "540,960" ] || { echo "FALLA explainer 9:16"; exit 1; }
[ "$(dim "$E/salida/explainer_4x5.mp4")" = "1080,1350" ] || { echo "FALLA explainer 4:5"; exit 1; }
python3 motor/hoja.py "$E/salida/explainer_4x5.mp4" "$E/hoja.jpg" --cada 4 | tail -1
# Carrusel (con la marca de prueba) en 4:5 y 1:1
K="$T/carrusel"; mkdir -p "$K/mis-imagenes"
cp ejemplo/carrusel.json "$K/" && sed -i.bak 's#\.\./mis-imagenes/#mis-imagenes/#g' "$K/carrusel.json"
cp "$T/img/b.jpg" "$K/mis-imagenes/fachada-belgrano.jpg"; cp "$T/img/a.jpg" "$K/mis-imagenes/living-luminoso.jpg"
python3 motor/carrusel.py "$K/carrusel.json" --salida "$K/out45" | tail -1
python3 motor/carrusel.py "$K/carrusel.json" --formato 1x1 --salida "$K/out11" | tail -1
python3 - "$K" <<'PY'
import sys
from pathlib import Path
from PIL import Image
k = Path(sys.argv[1])
for carpeta, tam in (("out45", (1080, 1350)), ("out11", (1080, 1080))):
    pngs = sorted((k / carpeta).glob("[0-9][0-9].png"))
    assert len(pngs) == 8, (carpeta, len(pngs))
    assert all(Image.open(p).size == tam for p in pngs), carpeta
    assert (k / carpeta / "carrusel.pdf").stat().st_size > 10000
print("carrusel OK (8 placas en 4:5 y 1:1 + PDF)")
PY
# Fotos de propiedad con logo (recorte 4:5 + desenfoque)
F="$T/fotos"; mkdir -p "$F"; cp "$T/img/a.jpg" "$F/a.jpg"; cp "$T/img/b.jpg" "$F/b.jpg"
printf '{"nombre":"f","carpeta":".","fotos":[{"src":"a.jpg","foco":[0.3,0.5],"desenfocar":[[0.1,0.1,0.3,0.3]]},{"src":"b.jpg"}]}' > "$F/sel.json"
python3 motor/fotos.py "$F/sel.json" --salida "$F/out" | tail -1
[ "$(dim "$F/out/f-01.png")" = "1080,1350" ] || { echo "FALLA fotos"; exit 1; }
# Carrusel con el estilo aprobado (Node + Playwright). Se salta si no hay Node.
if command -v node >/dev/null && [ -d node_modules/lucide-static ]; then
  node motor/aprobado/render.mjs ejemplo/aprobado-educativo.json "$T/aprobado" >/dev/null
  [ "$(ls "$T/aprobado"/*.png | wc -l)" -eq 4 ] || { echo "FALLA aprobado"; exit 1; }
  echo "aprobado OK (4 placas)"
  # Recorrido interactivo (solo la página; el reel tarda ~1 min)
  printf '{"nombre":"r","seleccion":"sel.json","portada":{"foto":"a","operacion":"Venta","barrio":"B","direccion":"D","titulo":"T","bajada":"b","datos":["1"],"precio":"USD 1"},"grupos":[{"nombre":"G","paradas":[{"titulo":"A","texto":"","fotos":["a","b"]}]}]}' > "$F/rec.json"
  node motor/recorrido/recorrido.mjs "$F/rec.json" "$T/recorrido" --sin-reel >/dev/null
  [ -f "$T/recorrido/index.html" ] && [ "$(ls "$T/recorrido/fotos" | wc -l)" -eq 2 ] || { echo "FALLA recorrido"; exit 1; }
  echo "recorrido OK (página)"
  # Escenas animadas de datos (motor/escenas) -> clips por formato -> armar.py con {formato} y cierre con nota
  X="$T/escenas"; mkdir -p "$X"
  cat > "$X/escenas.json" <<'EOF'
{"nombre": "humo", "fps": 15, "cola": 0.3, "etiqueta": "PRUEBA",
 "escenas": [
  {"id": "n", "tipo": "numero", "dur": 1.0, "numero": "9", "de": "de cada 10", "texto": "dato de *prueba*",
   "iconos": {"total": 10, "destacados": 9, "t": 0.1, "t_cambio": 0.4, "paso_cambio": 0.02}, "nota": "Fuente: prueba"},
  {"id": "c", "tipo": "comparar", "dur": 1.0, "titulo": "¿Por qué?", "tarjeta": {"texto": "costo *parecido*", "t": 0.1},
   "columnas": [{"nombre": "A", "valor": 3900, "prefijo": "USD ", "unidad": "/m²", "t": 0.2, "paso": 100},
                {"nombre": "B", "valor": 2000, "prefijo": "USD ", "unidad": "/m²", "t": 0.4, "paso": 100}]},
  {"id": "p", "tipo": "pregunta", "dur": 1.0, "titulo": "¿Vale más *como terreno*?",
   "ilustracion": {"t_casa": 0, "t_envolvente": 0.3}, "pildora": {"texto": "Tasala", "t": 0.3}},
  {"id": "e", "tipo": "edificio", "dur": 0.5, "sello": {"texto": "Ejemplo ilustrativo", "t": -1},
   "unidades": [{"letra": "A", "estado": "Reservado", "check": true, "precio": 138000, "t_precio": 0.1},
                {"letra": "B", "color": "naranja", "estado": "En venta", "precio": 165000, "t_precio": 0.2}]},
  {"id": "l", "tipo": "linea", "dur": 0.5, "filas": [{"letra": "A", "hasta": 3, "dur": 0.2, "estado": {"texto": "mes 3", "check": true}},
   {"letra": "B", "color": "naranja", "dur": 0.4, "estado": {"texto": "sigue"}}]},
  {"id": "k", "tipo": "cifras", "dur": 0.5, "principal": {"valor": 4.75, "dec": 2, "prefijo": "−", "unidad": " %", "texto": "dato"},
   "barras": [{"nombre": "a", "valor": 3, "unidad": " meses"}, {"nombre": "b", "valor": 8, "unidad": " meses"}]},
  {"id": "t", "tipo": "tarjetas", "dur": 0.5, "tarjetas": [{"icono": "edificio", "texto": "Oferta: *récord*"}], "celular": {"t": 0.1, "texto": "compara"}},
  {"id": "f", "tipo": "frase", "dur": 0.5, "sin_logo": true, "logo": {"t": 0}, "partes": [{"texto": "Valor ="}],
   "items": [{"icono": "chart-column", "texto": "Tasación"}]}
 ]}
EOF
  node motor/escenas/escenas.mjs "$X/escenas.json" --salida "$X/clips" --borrador >/dev/null
  [ "$(dim "$X/clips/9x16/n.mp4")" = "540,960" ] && [ "$(dim "$X/clips/4x5/p.mp4")" = "540,676" ] || { echo "FALLA escenas"; exit 1; }
  for c in e l k t f; do [ "$(dim "$X/clips/4x5/$c.mp4")" = "540,676" ] || { echo "FALLA escena $c"; exit 1; }; done
  printf '{"salida": "out/v.mp4", "fps": 15, "transicion": "fundido", "transicion_dur": 0.2, "escenas": [{"src": "clips/{formato}/n.mp4", "dur": 1.0}, {"src": "clips/{formato}/c.mp4", "dur": 1.0}, {"src": "clips/{formato}/p.mp4", "dur": 1.0}], "cierre": {"dur": 1.0, "cta": "Pedí tu tasación", "nota": "Fuente: prueba de humo"}}' > "$X/plan.json"
  # música y efectos: respaldo sintético (sin API) + mezcla con ducking y efectos por tiempo
  printf '{"musica": {"prompt": "calm", "segundos": 8, "local": "musica"}, "efectos": {"w": {"prompt": "whoosh", "segundos": 1, "local": "whoosh"}, "c": {"prompt": "tic", "segundos": 0.8, "local": "conteo"}, "k": {"prompt": "clic", "segundos": 0.5, "local": "clic"}, "a": {"prompt": "chime", "segundos": 1.5, "local": "acento"}}}' > "$X/sonidos.json"
  python3 motor/sonido.py catalogo "$X/sonidos.json" --carpeta "$X/sonidos" --local >/dev/null
  [ -f "$X/sonidos/musica.mp3" ] && [ -f "$X/sonidos/a.mp3" ] || { echo "FALLA sonido.py"; exit 1; }
  python3 - "$X/plan.json" <<'PY'
import json, sys
p = sys.argv[1]; d = json.load(open(p))
d.update({"voz": "../voz.mp3", "musica": "sonidos/musica.mp3", "musica_db": -14, "musica_ducking": True,
          "efectos": [{"archivo": "sonidos/w.mp3", "t": 0.0, "db": -3}, {"archivo": "sonidos/c.mp3", "t": 1.2, "db": -12},
                      {"archivo": "sonidos/k.mp3", "t": 2.1}, {"archivo": "sonidos/a.mp3", "t": 3.0, "db": -5}]})
json.dump(d, open(p, "w"))
PY
  python3 motor/armar.py "$X/plan.json" --borrador >/dev/null
  [ "$(dim "$X/out/v_9x16_borrador.mp4")" = "540,960" ] && [ "$(dim "$X/out/v_4x5_borrador.mp4")" = "540,676" ] || { echo "FALLA escenas+armar"; exit 1; }
  ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$X/out/v_4x5_borrador.mp4" | grep -q aac || { echo "FALLA música+efectos"; exit 1; }
  echo "escenas OK (numero, comparar, pregunta, edificio, linea, cifras, tarjetas, frase -> armar 9:16 y 4:5, con música, ducking y efectos)"
  # Mapa de la zona (necesita la red de USIG, salvo que las teselas ya estén en trabajo/cache-mapas)
  printf '{"zona":{"centro":{"lat":-34.591197,"lon":-58.406625},"items":[{"nombre":"x","lat":-34.588556,"lon":-58.410667},{"nombre":"sin ubicar"}]}}' > "$F/mapa.json"
  if python3 motor/mapa.py "$F/mapa.json" --salida "$T/mapa" >/dev/null 2>&1; then
    python3 -c "import json,sys; m=json.load(open(sys.argv[1])); assert m['items'][1] is None and 0<m['items'][0][0]<100, m" "$T/mapa/mapa.json" || { echo "FALLA mapa"; exit 1; }
    echo "mapa OK"
    # Mapa de la Ciudad con barrios (mismo servicio + datos abiertos GCBA, con caché) y escena de tipo "mapa"
    python3 motor/mapa_ciudad.py --salida "$T/mapa-ciudad" --zoom 11 >/dev/null
    python3 -c "import json,sys; m=json.load(open(sys.argv[1])); assert len(m['barrios'])==48 and m['barrios']['nunez']['d'].startswith('M'), len(m['barrios'])" "$T/mapa-ciudad/mapa-ciudad.json" || { echo "FALLA mapa_ciudad"; exit 1; }
    mkdir -p "$T/escenas/mapa-esc" && cp -r "$T/mapa-ciudad" "$T/escenas/mapa-esc/mapa"
    printf '{"nombre":"m","fps":10,"escenas":[{"id":"m","tipo":"mapa","dur":0.5,"grupos":[{"nombre":"Norte","barrios":["Núñez","Belgrano"],"barras":[{"etiqueta":"m²","valor":48.5}]}]},{"id":"f","tipo":"mapa","dur":0.5,"encuadre":{"desde":"ciudad","hasta":["Coghlan"],"dur":0.3,"cubrir_desde":true},"grupos":[{"color":"celeste","barrios":["Coghlan"]}],"rotulos":["Coghlan"],"dato":{"texto":"1 de cada 20","iconos":{"total":20,"destacados":1}}}]}' > "$T/escenas/mapa.json"
    node motor/escenas/escenas.mjs "$T/escenas/mapa.json" --salida "$T/escenas/mapa-esc" --borrador --formatos 9x16 >/dev/null
    [ "$(dim "$T/escenas/mapa-esc/9x16/f.mp4")" = "540,960" ] || { echo "FALLA escena mapa"; exit 1; }
    echo "mapa de la Ciudad + escena de mapa OK"
  elif curl -s -m 10 -o /dev/null https://servicios.usig.buenosaires.gob.ar/; then echo "FALLA mapa"; exit 1
  else echo "mapa SALTEADO (sin acceso a USIG)"; fi
else
  echo "aprobado SALTEADO (falta Node o npm install)"
fi
echo "PRUEBA DE HUMO OK -> $T/salida/"
