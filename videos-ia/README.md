# videos-ia

Pipeline para pasar de un brief a un video publicitario 9x16 y 4x5:
guion (Claude) → imágenes → clips animados → voz (ElevenLabs) → edición (ffmpeg).
La especificación completa está en `guia-flujo-videos-ia.md`.

## Qué funciona hoy y qué falta

| Paso | Hoy (sin cuentas nuevas) | Con la cuenta |
|---|---|---|
| 1. Guion | Claude Code escribe `briefs/<x>.shots.json`; `01_guion.py` lo valida | — |
| 2. Imágenes | **manual**: ponés tus imágenes en `output/.../img/raw/N.png` | **OpenAI** (`imagenes.motor: openai`) |
| 3. Animación | **kenburns**: zoom/paneo con ffmpeg | **Grok** (`--motor-video grok`) |
| 4. Voz | ElevenLabs ✅ | — |
| 5. Edición | ffmpeg ✅ (subtítulos, logo, música, placa, 9x16 y 4x5) | — |

## Configuración (una sola vez)

### 1. Cuentas que faltan
- **OpenAI** (imágenes): crear cuenta en platform.openai.com → Billing: cargar USD 10-20 y poner
  *usage limit* mensual → API keys → *Create new secret key*. Puede pedir verificar la organización
  para usar los modelos de imagen.
- **xAI** (video): crear cuenta en console.x.ai → cargar créditos (USD 10-20) → API Keys → crear.

### 2. Claves
- **En Claude Code en la nube:** no pegues las claves en el chat. Pedile a Claude que las cargue y te
  va a abrir un formulario seguro (una para `api.openai.com`, otra para `api.x.ai`).
- **En tu compu:** `cp .env.example .env` y completá las claves. `.env` está en `.gitignore`.

Después: en `config.yaml` poné `imagenes.motor: openai` y confirmá el modelo con
`python src/02_imagenes.py --out <corrida> --listar-modelos`.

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
