# videos-ia

Pipeline para pasar de un brief a un video publicitario 9x16 y 4x5:
guion (Claude) → imágenes → clips animados → voz (ElevenLabs) → edición (ffmpeg).
La especificación completa está en `guia-flujo-videos-ia.md`.

## Estado

| Paso | Motor | Pendiente |
|---|---|---|
| 1. Guion | Claude Code escribe `briefs/<x>.shots.json`; `01_guion.py` lo valida | — |
| 2. Imágenes | **OpenAI** ✅ (o `motor: manual` con tus imágenes en `img/raw/N.png`) | — |
| 3. Animación | **Grok** ✅ (o `--motor-video kenburns`, gratis) | — |
| 4. Voz | ElevenLabs ✅ | — |
| 5. Edición | ffmpeg ✅ (subtítulos, logo, música, placa, 9x16 y 4x5) | — |

## Configuración (una sola vez)

### 1. Cuentas que faltan
- **OpenAI** (imágenes): crear cuenta en platform.openai.com → Billing: cargar USD 10-20 y poner
  *usage limit* mensual → API keys → *Create new secret key*. Puede pedir verificar la organización
  para usar los modelos de imagen.
- **xAI** (video): crear cuenta en console.x.ai → cargar créditos (USD 10-20) → API Keys → crear.

### 2. Claves
- **En Claude Code en la nube (ya configurado el 18/12/2026):** las claves de OpenAI, xAI y ElevenLabs
  están guardadas en el entorno y las inyecta el proxy. Corré los scripts con `export CLAVES_POR_PROXY=1`.
  Para cambiarlas, pedile a Claude que abra el formulario seguro; nunca las pegues en el chat.
- **En tu compu:** `cp .env.example .env` y completá las claves. `.env` está en `.gitignore`.

Modelos verificados con la cuenta (18/12/2026): `gpt-image-2.6-flare` / `gpt-image-2.6-sunburst`,
`grok-imagine-video-1.5` / `-1.5-lite`. Para listarlos: `python src/02_imagenes.py --out <corrida> --listar-modelos`.

### 3. Assets de la marca (`marcas/cool/`)
- `logo.png`: PNG con fondo transparente (sin logo no hay logo ni placa final).
- `musica.mp3`: con licencia comercial (no se sube a git).
- `fonts/`: el `.ttf` de Montserrat ExtraBold (Google Fonts, licencia OFL). Sin fuente usa Inter.
- `refs/`: 2-5 imágenes de referencia de estilo (solo si `usar_refs: true`).
- `brand.yaml`: voz elegida (`voz.voice_id`), pronunciación de la marca y palabras prohibidas.

### 4. Tu compu (opcional, para correrlo local)
```bash
brew install ffmpeg
pip install -r requirements.txt
```

## Uso

```bash
cd src
# corrida nueva (crea output/cool-bodegas/AAAA-MM-DD_vN/)
python run.py --brief ../briefs/cool-bodegas.yaml --shots ../briefs/cool-bodegas.shots.json
# si frena por falta de imágenes: ponelas en img/raw/ y seguí desde el paso 2
python run.py --brief ../briefs/cool-bodegas.yaml --out ../output/cool-bodegas/<corrida> --desde 2
# rehacer solo la escena 3 (imagen + clip + edición; la voz se reusa)
python run.py --brief ../briefs/cool-bodegas.yaml --out ../output/cool-bodegas/<corrida> --desde 2 --solo-escena 3
# con Grok: frena a pedir OK de las imágenes antes de gastar; --final usa el modelo 1.5 (no lite)
python run.py ... --motor-video grok --final
```

Cada corrida guarda `costos.jsonl` con el costo **estimado** por llamada (precios en `config.yaml`).

## Apertura con mapa (sin IA ni costo)

`src/apertura_datos.py` extrae el mapa de OpenStreetMap y `src/apertura_mapa.py` dibuja la apertura
(Buenos Aires → Las Cañitas → pin → foto propia). El uso de cada uno está en su encabezado.
Los datos son © colaboradores de OpenStreetMap (ODbL): el crédito en pantalla no se saca.
