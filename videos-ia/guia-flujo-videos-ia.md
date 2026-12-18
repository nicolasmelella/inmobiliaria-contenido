# Guía: flujo de videos con IA (imágenes OpenAI → video Grok → voz → edición)

Objetivo: pasar de un brief a un video publicitario listo para pautar (9x16 y 4x5), con un flujo repetible y orquestado por Claude Code.

```
Brief → Guion + escenas (Claude) → Imágenes (OpenAI) → Clips animados (Grok)
      → Locución (ElevenLabs) → Edición: clips + voz + música + subtítulos + logo (ffmpeg)
      → Exportación 9x16 / 4x5 → Control de calidad
```

> **Antes de arrancar:** los nombres de modelos y parámetros de las APIs cambian seguido. Los marcados con ⚠️ salen de búsquedas de diciembre 2026 y no se pudieron leer en la documentación oficial. Verificalos en la doc antes de escribir código. El paso 10 incluye un prompt que le pide a Claude Code que lo haga solo.

---

## Paso 0: Cuentas, claves y herramientas

| Qué | Para qué | Dónde |
|---|---|---|
| API key de OpenAI | Generar imágenes | platform.openai.com → API keys |
| API key de xAI | Generar video (Grok Imagine) | console.x.ai |
| API key de ElevenLabs | Locución | elevenlabs.io → Profile → API keys |
| Claude Code | Escribir y correr el flujo | Ya lo tenés |
| Python 3.11+ | Scripts | `python3 --version` |
| ffmpeg (con libass) | Edición y subtítulos | Mac: `brew install ffmpeg` · Linux: `apt install ffmpeg` |

- Cargá un saldo chico en cada API (por ejemplo USD 10-20) y poné un límite de gasto mensual. Así una prueba que entra en loop no te vacía la cuenta.
- **¿Por qué ElevenLabs y no OpenAI para la voz?** La doc de OpenAI indica que `tts-1`, `tts-1-hd` y `gpt-4o-mini-tts` se dan de baja el **6/1/2027**. No conviene construir sobre algo que muere en semanas. ElevenLabs además es más fuerte en español rioplatense y deja forzar la pronunciación de marcas.

---

## Paso 1: Estructura del proyecto

```
videos-ia/
├── .env                  # API keys (NUNCA se sube a git ni se comparte)
├── .gitignore            # incluir .env y output/
├── CLAUDE.md             # reglas del proyecto para Claude Code (ver paso 10)
├── marcas/
│   └── cool/
│       ├── brand.yaml    # paleta, tipografía, tono, palabras prohibidas, pronunciación
│       ├── logo.png      # PNG con fondo transparente
│       ├── musica.mp3    # música con licencia comercial
│       └── refs/         # 2-5 imágenes de referencia del estilo buscado
├── briefs/
│   └── cool-bodegas.yaml
├── src/
│   ├── 01_guion.py
│   ├── 02_imagenes.py
│   ├── 03_videos.py
│   ├── 04_voz.py
│   ├── 05_edicion.py
│   └── run.py            # corre todo en orden
└── output/
    └── cool-bodegas/2026-12-18_v1/
        ├── shots.json
        ├── img/  clips/  audio/
        └── final_9x16.mp4, final_4x5.mp4
```

`.env`:
```
OPENAI_API_KEY=...
XAI_API_KEY=...
ELEVENLABS_API_KEY=...
```

---

## Paso 2: El brief (la entrada de todo)

`briefs/cool-bodegas.yaml`:
```yaml
marca: cool
objetivo: captar bodegas como socios fundadores (completar formulario)
publico: dueños/gerentes de bodegas de Mendoza que reciben visitas
oferta: "10 socios fundadores por zona, lugar destacado 6 meses, sin pagar el plan nunca"
cta: "Completá el formulario y sumá tu bodega al lanzamiento de Cool"
tono: cercano, rioplatense, entusiasta pero creíble
duracion_seg: 25
escenas: 5
formatos: [9x16, 4x5]
estilo_visual: >
  fotografía cinematográfica realista, luz dorada de atardecer, viñedos de Mendoza
  con la cordillera de fondo, paleta cálida, sin texto en la imagen
```

`marcas/cool/brand.yaml`:
```yaml
nombre: Cool
pronunciacion_tts: "Cul"      # cómo se lo escribimos a la voz para que lo diga bien
colores: ["#FF5A1F", "#1A1A1A", "#FFFFFF"]
tipografia_subs: "Montserrat ExtraBold"
prohibido: ["barato", "gratis"]  # ejemplo
```

---

## Paso 3: Guion y escenas (Claude)

Claude Code (o la API de Claude) toma el brief y devuelve un `shots.json` con esta forma exacta:

```json
{
  "locucion": "Se viene Cool, la nueva plataforma de experiencias de Mendoza...",
  "escenas": [
    {
      "id": 1,
      "duracion_seg": 5,
      "texto_locucion": "Se viene Cool, la nueva plataforma de experiencias de Mendoza.",
      "prompt_imagen": "Vertical 9:16. Viñedo de Mendoza al atardecer, cordillera nevada de fondo... sin texto, sin logos.",
      "prompt_video": "Lento travelling de cámara hacia adelante entre las hileras de vides, la luz dorada se intensifica.",
      "texto_pantalla": "Se viene Cool"
    }
  ]
}
```

Reglas para el guion (ponelas en el prompt):
- El hook va en los primeros 2 segundos. La oferta concreta va antes de la mitad. El CTA va al final.
- La locución completa tiene que entrar en `duracion_seg` (≈ 2,5 palabras por segundo en español).
- `prompt_imagen` **nunca** pide texto ni logos: los modelos los escriben mal. El texto se pone en la edición.
- Cada `prompt_imagen` repite el mismo bloque de estilo (`estilo_visual`) para que las escenas se vean coherentes.
- `prompt_video` describe **movimiento** (cámara y acción), no vuelve a describir la escena.

---

## Paso 4: Imágenes (OpenAI)

- **Modelo** ⚠️: la búsqueda indica que el modelo vigente es **GPT-Image-2.6**, con dos variantes, *Flare* (rápida, para iterar) y *Sunburst* (más detalle, para la final). `gpt-image-1` ya fue dado de baja. Confirmá el ID exacto en la lista de modelos de OpenAI.
- **Formato:** generá en **vertical**. Grok respeta la relación de aspecto de la imagen que le pasás (ignora `aspect_ratio`). Si el modelo no ofrece 9:16 exacto, generá lo más vertical posible y recortá a 1080x1920 antes de animar:
  ```bash
  ffmpeg -i in.png -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" out.png
  ```
- **Consistencia:** si aparece un mismo personaje o lugar en varias escenas, usá el endpoint de edición de imágenes con las fotos de `refs/` como referencia en lugar de generar desde cero.
- **Iteración:** generá 2-3 opciones por escena con la variante rápida, elegí y recién ahí generá la final con calidad alta. Es lo que se está probando en la carpeta "auto vs high".

Esqueleto (ajustar el modelo y los parámetros a la doc vigente):
```python
from openai import OpenAI
import base64, json, pathlib
client = OpenAI()
shots = json.load(open("shots.json"))
for s in shots["escenas"]:
    r = client.images.generate(
        model="MODELO_VERIFICADO",          # ⚠️ ej. gpt-image-2.6-...
        prompt=s["prompt_imagen"],
        size="TAMAÑO_VERTICAL_VERIFICADO",   # ⚠️
        quality="high",                      # ⚠️ confirmar valores válidos
    )
    pathlib.Path(f"img/{s['id']}.png").write_bytes(base64.b64decode(r.data[0].b64_json))
```

---

## Paso 5: Animación (Grok Imagine, imagen → video)

Lo que surge de la búsqueda (⚠️ confirmar en docs.x.ai → *Image-to-Video*):
- **Es asincrónico:** hacés un POST a `https://api.x.ai/v1/videos/generations`, recibís un `request_id` y consultás `GET https://api.x.ai/v1/videos/{request_id}` hasta que esté listo. Ahí te devuelve la URL del video.
- **La imagen** se pasa como URL pública, como data URI en base64 o como `file_id` de la Files API. Se convierte en el **primer frame**, y el prompt describe qué pasa después.
- **Modelos:**
  - `grok-imagine-video-1.5`: 1080p nativo, clips de hasta 15 s
  - `grok-imagine-video-1.5-lite`: 720p reescalado a 1080p, más barato
  - `grok-imagine-video`: hasta 720p
- **Recomendación:** usá *lite* para probar y 1.5 para la final.
- **Audio:** si el clip trae audio generado, **descartalo** en la edición (`-an`). La voz y la música van aparte, así controlás pronunciación y volumen.

Lógica del script:
```python
# para cada escena:
# 1. POST /v1/videos/generations  {model, prompt: prompt_video, image: <data URI de img/N.png>, duration}
# 2. polling cada 5-10 s a GET /v1/videos/{request_id} (con timeout de ~10 min)
# 3. descargar la URL final a clips/N.mp4
# 4. si falla o el resultado es malo → reintentar máx. 2 veces, después avisar
```
Pedí cada clip **1 s más largo** que la escena, para tener margen de corte.

---

## Paso 6: Locución (ElevenLabs)

- Elegí una voz en la biblioteca de ElevenLabs que suene rioplatense y guardá su `voice_id` en `brand.yaml`.
- Usá un modelo **multilingüe** ⚠️ (confirmá en la doc de modelos cuál es el vigente para español).
- **Pronunciación de la marca:** reemplazá el nombre por cómo debe sonar (`Cool` → `Cul`) **solo en el texto que va a la voz**, no en los subtítulos. ElevenLabs también tiene diccionarios de pronunciación, que convienen si la marca se repite en muchos videos.
- Generá la locución **en una sola toma** (no escena por escena), para que la entonación sea continua. Después cortás los clips al ritmo de la voz.
- **Escuchala completa antes de editar.** Este es el error que tuvo el video de Cool ("lanzamiento de K").

---

## Paso 7: Subtítulos

Opción simple y robusta:
1. Transcribí la locución generada con una API de transcripción con marcas de tiempo por palabra (Whisper/OpenAI o el endpoint *with timestamps* de ElevenLabs ⚠️).
2. Armá el `.srt` en bloques de **2-4 palabras**, que es el estilo de Reels.
3. En el `.srt` reemplazá la versión fonética por la marca bien escrita (`Cul` → `Cool`).

Si preferís hacerlo a mano, importá el video a CapCut y usá los subtítulos automáticos. Para pocas piezas es más rápido.

---

## Paso 8: Edición con ffmpeg

**8.1 Normalizar cada clip** (mismo tamaño y fps, sin audio, recortado a la duración de la escena):
```bash
ffmpeg -i clips/1.mp4 -t 5 -an \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p norm/1.mp4
```

**8.2 Unir los clips:**
```bash
printf "file 'norm/%s.mp4'\n" 1 2 3 4 5 > lista.txt
ffmpeg -f concat -safe 0 -i lista.txt -c copy video_mudo.mp4
```

**8.3 Voz + música** (la música bajita debajo de la voz, con fade out al final):
```bash
ffmpeg -i video_mudo.mp4 -i audio/voz.mp3 -i marcas/cool/musica.mp3 \
  -filter_complex "[2:a]volume=0.12,afade=t=out:st=23:d=2[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest con_audio.mp4
```

**8.4 Logo + subtítulos quemados → master 9x16:**
```bash
ffmpeg -i con_audio.mp4 -i marcas/cool/logo.png \
  -filter_complex "[1:v]scale=220:-1[logo];[0:v][logo]overlay=W-w-50:80,subtitles=subs.srt:force_style='FontName=Montserrat ExtraBold,Fontsize=14,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=380'" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy final_9x16.mp4
```
- `MarginV` alto deja los subtítulos fuera de la zona que tapan los botones de Reels/TikTok.
- Dejá libre ~250 px arriba y ~400 px abajo (zona segura).

**8.5 Versión 4x5** (recortar del master **sin** subtítulos y volver a quemarlos, para que no queden cortados):
```bash
ffmpeg -i con_audio.mp4 -i marcas/cool/logo.png \
  -filter_complex "[0:v]crop=1080:1350:0:285[v];[1:v]scale=200:-1[logo];[v][logo]overlay=W-w-40:40,subtitles=subs.srt:force_style='FontName=Montserrat ExtraBold,Fontsize=12,Alignment=2,MarginV=60'" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy final_4x5.mp4
```

**8.6 Placa final** (opcional): un PNG 1080x1920 con logo y CTA, de 2-3 s, agregado al final de `lista.txt` como clip:
```bash
ffmpeg -loop 1 -i placa.png -t 2.5 -vf "fps=30,format=yuv420p" -c:v libx264 norm/6.mp4
```

---

## Paso 9: Control de calidad (antes de mandar a pauta)

- [ ] La voz pronuncia bien la marca y no hay palabras cortadas.
- [ ] No hay manos, caras ni objetos deformes en ningún frame (revisar cuadro a cuadro las transiciones).
- [ ] No aparece texto basura generado por la IA dentro de la imagen.
- [ ] Los subtítulos coinciden con la voz y la marca está bien escrita.
- [ ] El hook aparece en los primeros 2 s y el CTA es claro al final.
- [ ] Logo, colores y tono respetan el `brand.yaml`.
- [ ] El 4x5 no corta subtítulos ni elementos clave.
- [ ] La música tiene licencia comercial.
- [ ] Revisar la política vigente de Meta sobre etiquetar contenido hecho con IA.
- [ ] Anotar el costo real del video (imágenes + clips + voz) en una planilla.

---

## Paso 10: Que Claude Code arme todo

1. Creá la carpeta `videos-ia/` con el `.env`, el brief y la carpeta de marca (pasos 1 y 2).
2. Abrí Claude Code en esa carpeta y pegale este prompt:

```
Quiero que construyas un pipeline en Python para generar videos publicitarios con IA.
Leé guia-flujo-videos-ia.md: es la especificación completa.

Antes de escribir código:
1. Leé la documentación oficial vigente y confirmame los model IDs y parámetros exactos de:
   - OpenAI Images API (modelo vigente, tamaños verticales válidos, calidad, imágenes de referencia)
   - xAI Grok Imagine image-to-video (endpoint, campos del body, polling, campo con la URL final)
   - ElevenLabs text-to-speech (modelo multilingüe para español, voice_settings, pronunciación)
   Todo lo marcado con ⚠️ en la guía es lo que hay que verificar.
2. Mostrame un plan corto y esperá mi OK.

Después:
- Implementá src/01_guion.py a src/05_edicion.py y run.py, según la estructura del paso 1.
- Leé las keys desde .env (python-dotenv). Nunca las imprimas ni las escribas en archivos.
- Cada paso guarda su salida en output/<proyecto>/<fecha>_vN/ y se puede re-correr solo
  (ej: regenerar solo la escena 3 con `python run.py --brief briefs/x.yaml --solo-escena 3`).
- Guardá un log de costo estimado por llamada a cada API.
- Antes de generar videos (lo más caro), mostrame las imágenes y pedime confirmación.
- Probá todo con 1 escena antes de correr las 5.
```

3. Primera corrida: **una sola escena** de punta a punta. Revisá calidad y costo. Recién después corré el video completo.

---

## Paso 11: Plan de implementación sugerido

| Día | Qué | Resultado |
|---|---|---|
| 1 | Cuentas, keys, ffmpeg, estructura, brief de Cool | Proyecto listo |
| 2 | Claude Code verifica APIs y arma el pipeline; prueba con 1 escena | Primer clip |
| 3 | Video completo de Cool bodegas; QA; medir costo | Primera pieza real |
| 4 | Comparar contra la versión del Hangar (calidad, costo, tiempo) | Decisión: seguir o usar el Hangar |
| 5 | Ajustar estilo/plantilla; generar variantes A/B | Flujo estable |

**Punto de decisión (día 4):** si tu flujo no supera al Hangar en calidad o costo, conviene usar el Hangar y no mantener dos sistemas.

---

## Errores típicos y cómo evitarlos

| Problema | Causa | Solución |
|---|---|---|
| La voz dice mal la marca | El TTS lee la palabra en otro idioma | Escritura fonética en el texto de la voz + escuchar siempre |
| Las escenas no parecen del mismo video | Cada imagen se generó suelta | Bloque de estilo fijo + imágenes de referencia |
| Texto ilegible dentro de la imagen | El modelo intenta escribir | Prohibir texto en el prompt; texto solo en la edición |
| Clips con movimientos raros | Prompt de video demasiado ambicioso | Un solo movimiento simple por clip (travelling, zoom lento) |
| Subtítulos tapados por la interfaz de Reels | Ubicados muy abajo | `MarginV` alto, zona segura |
| Gasto descontrolado | Reintentos automáticos o loops | Límite de gasto en cada API + confirmación antes de generar videos |
