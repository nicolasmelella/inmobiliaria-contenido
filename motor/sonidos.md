# Música y efectos de sonido

Se generan con `motor/sonido.py` y se mezclan en `motor/armar.py` (`musica`, `musica_db`, `musica_ducking`,
`sin_musica`, `efectos`, `audio_cierre`, `loudness`; detalle de la mezcla en `motor/README.md`). Los audios van a `trabajo/<pieza>/sonidos/` (no se suben al repo); lo que queda en el repo es el
**catálogo** de cada pieza (`piezas/<pieza>/sonidos.json`) con los prompts, para regenerarlos igual.

```bash
python3 motor/sonido.py catalogo piezas/<pieza>/sonidos.json --carpeta trabajo/<pieza>/sonidos   # lo que falte
python3 motor/sonido.py catalogo ... --rehacer     # todo de nuevo
python3 motor/sonido.py catalogo ... --local       # sin API: respaldo sintético
python3 motor/sonido.py musica --prompt "..." --segundos 64 --salida x.mp3
python3 motor/sonido.py efecto --prompt "..." --segundos 1 --salida x.mp3
```
`<carpeta>/origen.json` anota con qué se hizo cada archivo (`music`, `sound-generation`, `sintético (ffmpeg)`).

## Endpoints de ElevenLabs
- Música: `POST /v1/music` (`prompt`, `music_length_ms`, `force_instrumental`). Necesita el permiso
  **music_generation** en la clave. Si falla, prueba un loop con sound-generation.
- Efectos: `POST /v1/sound-generation` (`text`, `duration_seconds` 0,5–30, `prompt_influence`). Necesita el permiso
  **sound_generation**.
- **Estado al 2026-12-12:** la clave del proxy NO tiene ninguno de los dos permisos (401 `missing_permissions`).
  Para habilitarlos: en ElevenLabs → API keys → editar la clave → activar «Music» y «Sound effects». Mientras
  tanto se usa el respaldo sintético (campo `local` del catálogo).

## Respaldo sintético (`"local"`)
Hecho en el motor (numpy + ffmpeg), sin servicios ni licencias. Desde la v3 (2026-12-12) ya no son senoidales puras:
- `whoosh`: ruido blanco por dos pasabandas en cascada (filtro de estado variable) cuya frecuencia barre de
  260 Hz a 3,2 kHz; envolvente asimétrica que sube despacio hasta el 72 % y cae rápido (v4; antes 58 %); capa
  grave de aire; pasabajos a 9 kHz (v4: sin siseo); paneo izquierda → derecha y ruido distinto por canal (ancho
  estéreo); reflexiones cortas.
- `tick` / `clic`: transitorio de ruido pasaaltos de 1–2 ms + cuerpo senoidal con caída de tono (~10 ms) + sub.
- `conteo`: ráfaga de ticks cada 55 ms que se van apagando, con variación de tono.
- `acento`: campanita de dos golpes con parciales inarmónicos de campana (1, 2, 2,76, 4,07, 5,4, 8,93), cada uno
  con su propio decaimiento, golpe de badajo, octava grave de calidez y reflexiones de sala chica. v4: una octava
  más grave (do5 523,25 Hz y sol5 784 Hz; antes do6/sol6, sonaba a notificación), golpe 0,08 (antes 0,25),
  pasabajos a 7 kHz y reverb corta (0,5 s, 22 % de mezcla).
- `musica`: cama ambiental Cmaj9–Am9–Fmaj9–G6 (ffmpeg). No se usa: suena a relleno.
Todos salen a 48 kHz estéreo con pico −1 dBFS. Uno suelto: `python3 motor/sonido.py local whoosh --segundos 0.8 --salida x.mp3`.

## Prompts usados (reel «Dos deptos iguales», tono informativo)
| id | segundos | prompt |
|---|---|---|
| musica | 64 | Warm, modern corporate background music for a real estate explainer video. Calm and confident, soft felt piano, light plucked guitar, warm pads, subtle brushed percussion, gentle steady pulse around 95 BPM. Instrumental only, no vocals, no lead melody competing with a voice-over, no big drops, consistent low dynamics, clean ending. |
| whoosh | 1.0 | Very soft, short airy whoosh transition, subtle and clean, for a professional motion graphics video, no impact |
| conteo | 0.8 | Soft quick digital ticking of a number counter rolling up, gentle muted clicks, clean UI sound, subtle |
| clic | 0.5 | Single soft muted UI click, gentle confirmation tap, clean and minimal |
| acento | 2.0 | Gentle warm positive chime accent for a call to action, soft bell and light shimmer, elegant, not loud, short tail |

## Niveles que funcionaron
### v4 (2026-12-12, sin música; efectos sintéticos v4; voz con pausas acortadas)
- `whoosh` 0,8 s a **−9 dB**: su máximo cae a los 0,58 s, así que arranca 0,41 s antes de un fundido (el máximo
  queda en el medio del fundido de 0,3 s) o 0,55 s antes de un corte seco. **Ningún whoosh antes del cierre**:
  quedaba pegado a la campanita.
- `acento` con `"audio_cierre": {"db": -13, "antes": 0.1, "fundido": 0.5}` (antes −9: tapaba). Medido en el
  reel: momentáneo máx. −19,5 LUFS contra −13,9 LUFS integrados de la voz (≈ 5,6 LU por debajo).

### v3 (2026-12-12, sin música; efectos sintéticos v3; mezcla normalizada a −14 LUFS)
- **Sin música** (decisión del usuario): `"sin_musica": true`. Solo whoosh en los cambios de bloque y campanita al cierre.
- `whoosh` 0,8 s a **−9 dB**, arrancando ~0,31 s antes del cambio de escena (el pico cae en el fundido, en la
  pausa de la voz).
- `acento` 2,3 s con `"audio_cierre": {"db": -9, "antes": 0.1, "fundido": 0.5}`: cubre la placa final (~2 s).
- Mediciones y lo que dijo el auditor: ver «Cambios v3» en `piezas/guion-dos-deptos-mismo-edificio.md`.

### v2 (con música sintética; el auditor la rechazó: efectos inaudibles, −24/−31 dB RMS)
- ~~Música sintética `musica_db` −14 con `musica_ducking: true`; `whoosh` −3 dB, `conteo` −12, `clic` −14,
  `acento` −5~~ (con los efectos viejos, de nivel bajo de fábrica).
- Dónde: whoosh 0,3 s antes de cada escena nueva; acento cuando entra el cierre con el CTA. El cierre nunca queda en
  silencio: el acento lo cubre y la mezcla hace un fundido final.
