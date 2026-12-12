# Motor — notas técnicas

El panorama general (qué hace cada script y el flujo completo) está en el `README.md` de la raíz. Acá van los
detalles que no entran ahí.

## Audio de `armar.py`

La mezcla se hace aparte (`mezclar_audio`) y después se le pega al video:

1. **Voz** (`"voz"`): loudnorm a −16 LUFS, pasada a estéreo 48 kHz.
2. **Música** (opcional, `"musica"`, `"musica_db"`, `"musica_ducking"`, `"musica_cierre"`). Para armar **sin
   música** (voz + efectos): `"sin_musica": true` en el plan, `"musica": null`, o `python3 motor/armar.py plan.json --sin-musica`.
3. **Efectos** (`"efectos": [{"archivo", "t", "db"}]`): cada uno en su segundo, con su ganancia. Los sintéticos de
   `motor/sonido.py` salen con pico −1 dBFS, así que `db` es directamente cuánto por debajo del fondo de escala
   quedan antes de la normalización final (niveles probados en `motor/sonidos.md`).
4. **Cierre** (`"audio_cierre"`, opcional): `{"efecto": "sonidos/acento.mp3", "db": -9, "antes": 0.1, "fundido": 0.5}`.
   El efecto entra `antes` segundos antes de la placa de cierre (su cola la cubre: no queda muda) y toda la mezcla
   hace un fundido de `fundido` segundos al final (no termina en un corte de audio). Funciona con o sin música.
5. **Normalización final** (`"loudness"`, default `{"lufs": -14, "tp": -1.5, "lra": 11}`; `false` = no): loudnorm en
   dos pasadas (mide y aplica lineal si puede), vuelta a 48 kHz con soxr y un limitador de seguridad 0,3 dB por debajo
   del pico real pedido. Resultado típico: −14 LUFS integrado, pico real ≈ −1,6 dBTP.
6. **Salida:** AAC 192 kb/s, **estéreo, 48 kHz** siempre (antes salía mono a 96 kHz).

Medir un video terminado:
```bash
ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels -of csv=p=0 video.mp4
ffmpeg -nostats -i video.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12     # I (LUFS) y True peak
```
La prueba de humo (`bash tests/prueba_humo.sh`) verifica 48 kHz, 2 canales y −15,5 a −12,5 LUFS con pico ≤ −1 dBTP.

## Efectos sintéticos (`motor/sonido.py local ...`)
Hechos en numpy (sin servicios ni licencias): `whoosh` (ruido con pasabanda que barre 260 Hz → 3,2 kHz, pasabajos a 9 kHz, envolvente
asimétrica: sube lento hasta el 72 % y cae rápido, paneo izq. → der.), `tick` y `clic` (transitorio de ruido + cuerpo con caída de tono),
`conteo` (ráfaga de ticks), `acento` (campanita grave de dos golpes, do5 y sol5, con parciales inarmónicos, pasabajos a 7 kHz y reverb corta: no suena a notificación).
```bash
python3 motor/sonido.py local whoosh --segundos 0.8 --salida trabajo/x/whoosh.mp3
```

## Pausas de la voz (`motor/pausas.py`)
ElevenLabs deja pausas de 0,4–0,6 s entre frases; en un reel suman 2–4 s. Para acortarlas sin regrabar:
```bash
python3 motor/voz.py --texto trabajo/locucion.txt --salida trabajo/voz.mp3 --acortar-pausas      # al generar
python3 motor/pausas.py acortar trabajo/voz_original.mp3 trabajo/voz.mp3 [--max 0.35] [--pausa 0.3]  # una toma ya hecha
```
Cada silencio interno de más de `--max` s queda en `--pausa` s (se conserva la mitad al principio y la mitad al
final, unidas con un fundido cruzado de 15 ms; el principio y el final del audio no se tocan). Silencio = 22 dB por
debajo del nivel de la voz (percentil 95 del RMS en ventanas de 10 ms; `--umbral` para cambiarlo). Deja
`<salida>.cortes.json` con cada corte.

**Va antes de Whisper:** después se corre `transcribir.py` sobre la voz corta y los subtítulos salen alineados solos.
Si el plan o las escenas ya estaban alineados a la voz vieja, `remapear` los corre con los mismos cortes (duración de
cada escena, `t` de los efectos y todos los `t`/`t_*` de las escenas; los `-1` no se tocan):
```bash
python3 motor/pausas.py remapear trabajo/voz.cortes.json --plan piezas/x/plan.json --escenas piezas/x/escenas.json
```
Revisá después los efectos que van pegados a un cambio de escena (si el cambio caía dentro de una pausa, se corre
con ella). Probado en `piezas/dos-deptos-mismo-edificio` (v4): 25 pausas, −3,4 s (55,5 → 52,1 s de voz); los tiempos
remapeados coinciden con un Whisper nuevo en 14 ms de promedio.

## Regrabar con otra voz (`motor/realinear.py`)
Si el plan y las escenas ya estaban alineados a una voz y se regraba el mismo texto con otra (otra voz, otra
velocidad, la voz propia), guardá antes el `palabras.json` viejo, pasá Whisper por la voz nueva y:
```bash
python3 motor/realinear.py --viejas trabajo/palabras_viejas.json --nuevas trabajo/palabras.json \
        --plan piezas/x/plan.json --escenas piezas/x/escenas.json
```
Empareja las dos transcripciones y mapea cada tiempo a la misma proporción de la palabra (o pausa) correspondiente;
los efectos a menos de 1 s de un cambio de escena conservan su distancia al cambio. Si Whisper metió basura en un
tramo (ej. «8 .000 .000» por «ocho»), corregí esos tiempos en una copia de las palabras antes de realinear.
Probado en `piezas/dos-deptos-mismo-edificio` (v6: voz de Mauricio 52,2 s → voz propia 45,9 s, 97 % emparejadas).
