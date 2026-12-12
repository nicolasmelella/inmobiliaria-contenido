# Música y efectos de sonido

Se generan con `motor/sonido.py` y se mezclan en `motor/armar.py` (`musica`, `musica_db`, `musica_ducking`,
`efectos`). Los audios van a `trabajo/<pieza>/sonidos/` (no se suben al repo); lo que queda en el repo es el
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
Hecho con ffmpeg, sin servicios ni licencias: `whoosh` (ruido rosa filtrado con envolvente), `conteo` (tics
apagados), `clic`, `acento` (campanita en la mayor con eco corto) y `musica` (cama ambiental Cmaj9–Am9–Fmaj9–G6,
8 s por acorde, filtrada). Es discreto y sirve de cama; cuando haya permisos, regenerar con `--rehacer`.

## Prompts usados (reel «Dos deptos iguales», tono informativo)
| id | segundos | prompt |
|---|---|---|
| musica | 64 | Warm, modern corporate background music for a real estate explainer video. Calm and confident, soft felt piano, light plucked guitar, warm pads, subtle brushed percussion, gentle steady pulse around 95 BPM. Instrumental only, no vocals, no lead melody competing with a voice-over, no big drops, consistent low dynamics, clean ending. |
| whoosh | 1.0 | Very soft, short airy whoosh transition, subtle and clean, for a professional motion graphics video, no impact |
| conteo | 0.8 | Soft quick digital ticking of a number counter rolling up, gentle muted clicks, clean UI sound, subtle |
| clic | 0.5 | Single soft muted UI click, gentle confirmation tap, clean and minimal |
| acento | 2.0 | Gentle warm positive chime accent for a call to action, soft bell and light shimmer, elegant, not loud, short tail |

## Niveles que funcionaron (voz normalizada a −16 LUFS)
- Música sintética `musica_db` −14 con `musica_ducking: true` (≈ −34 dB de media bajo la voz). Con música de
  ElevenLabs, arrancar en −22 y escuchar.
- `whoosh` −3 dB (ya es muy suave), `conteo` −12, `clic` −14, `acento` −5.
- Dónde: whoosh 0,3 s antes de cada escena nueva; conteo cuando arranca un contador (`t_precio`, `t` de cifras);
  clic con estados («Reservado») e ítems; acento cuando entra el cierre con el CTA. El cierre nunca queda en
  silencio: la música lo cubre hasta el fundido final.
