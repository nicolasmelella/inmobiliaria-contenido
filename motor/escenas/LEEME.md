# Escenas animadas de datos (motion gráfico con la marca)

Para reels **sin fotos**: números grandes, barras, mapas de la Ciudad con barrios pintados, comparaciones y una
pregunta con ilustración. Cada escena es una página HTML (Poppins, fondo azul muy oscuro con brillo, píldora con
degradado, logo horizontal blanco; la misma estética que `motor/recorrido/`) que se **graba cuadro a cuadro** con
Playwright y sale como un clip por formato. Después esos clips entran como escenas normales a `motor/armar.py`
(que suma voz, subtítulos, fundidos y el cierre de marca).

```bash
node motor/escenas/escenas.mjs piezas/<pieza>/escenas.json                 # 9:16 y 4:5 -> trabajo/<nombre>/escenas/
node motor/escenas/escenas.mjs piezas/<pieza>/escenas.json --borrador      # mitad de resolución
node motor/escenas/escenas.mjs piezas/<pieza>/escenas.json --cuadros 0,2,6 # PNG de esos segundos (revisar rápido)
node motor/escenas/escenas.mjs piezas/<pieza>/escenas.json --solo mapa     # una sola escena
```
Salida: `<salida>/<formato>/<id>.mp4` (1080x1920 / 1080x1350, sin audio) y `<salida>/pagina/` (lo que se grabó).

En el plan de `armar.py`, `{formato}` en `src` se reemplaza por `9x16` / `4x5`, así cada formato usa su clip
compuesto (no se recorta el 9:16):
```json
{"src": "../../trabajo/<nombre>/escenas/{formato}/hook.mp4", "dur": 5.45}
```
Ejemplo completo: `piezas/obra-nueva-norte-sur/` (`escenas.json`, `plan.json`, `guion.txt`, `locucion.txt`).

## Cómo es determinista
`escenas.js` no usa animaciones CSS ni timers: arma la escena y expone `window.pintar(t)`, que deja cada elemento
exactamente como se ve en el segundo `t` (interpolaciones con easing). `escenas.mjs` llama `pintar(k / fps)` y saca
una captura por cuadro, que va directo a ffmpeg. El video sale fluido aunque la máquina sea lenta.

## Pieza (JSON)
- `nombre`, `fps` (30, igual que el plan), `formatos` (`["9x16", "4x5"]`), `cola` (0.4 s extra al final de cada
  clip para el fundido de armar.py), `etiqueta` (píldora por defecto), `logo` (opcional; default el horizontal blanco).
- `escenas[]`: `{id, tipo, dur, etiqueta?, nota?, ...}`. **`dur` = lo mismo que en el plan** (sale de los tiempos de
  Whisper). Todos los `t` son segundos desde el inicio de ESA escena: alinealos con `palabras.json`.
- `nota`: texto chico abajo (fuente del dato, aclaraciones), por arriba del 75 % del alto. `\n` = otro renglón.
- En los textos, `*así*` va en celeste. Colores por nombre: `celeste`, `azul`, `naranja`, `violeta`, `arena` o `#hex`.

### Tipos
| tipo | campos |
|---|---|
| `numero` | `numero`, `de` («de cada 10»), `texto`, `iconos?` (ver abajo), `t_texto`, `t_de`, `t_etiqueta` (-1 = visible desde el cuadro 0) |
| `mapa` | mapa de TODA la Ciudad con los 48 barrios. `grupos[]`: `{nombre?, color, barrios[], t \| tiempos[], opacidad?, detalle?, barras?[{etiqueta, valor, unidad?, t, paso?, tenue?, dur?}]}`; `encuadre?`: `{desde: "ciudad" \| [barrios], hasta: [barrios], t, dur, margen, cubrir_desde}` (cámara); `rotulos?`: `[{barrio, t, texto?}]`; `dato?`: `{texto, t, iconos?}` (debajo del mapa en 9:16, al costado en 4:5); `titulo?`; `escala_barras?` |
| `comparar` | `titulo`, `tarjeta?` `{icono, texto, t}`, `columnas[]`: `{nombre, sub?, valor, prefijo?, unidad?, color, t, t_nombre?, paso?, dur?}` (columnas proporcionales al valor; el lugar aparece punteado en `t_nombre` y crece en `t`) |
| `pregunta` | `titulo`, `ilustracion` `{t_casa, t_lote, t_envolvente, t_texto, lote, texto ("renglón 1\|renglón 2"), pisos}` (casa en su lote → lo que permite el Código, punteado), `pildora?` `{texto, t}` |

`iconos`: `{total, destacados, de: "casa", a: "edificio", t, t_cambio, paso, paso_cambio, columnas (número o {"9x16": 10, "4x5": 5})}`:
una grilla de íconos donde los `destacados` pasan de `de` a `a` (p. ej. casas que pasan a ser edificios).
Íconos: `casa`, `edificio`, `obra`, `lote`, `ubicacion`, `precio`, `subir` o cualquier nombre de lucide-static.

Los contadores (`valor`) muestran pasos redondos con `paso` (100 → 3.700, 3.800, 3.900) y terminan en el valor
exacto. Hacé que terminen **antes** de que la voz diga el número.

## Mapa de la Ciudad
Lo arma `motor/mapa_ciudad.py` la primera vez (queda en `<salida>/mapa/`): mapa base oficial USIG en modo oscuro
con la paleta (`oscuro()` de `motor/mapa.py`) + límites oficiales de barrios del GCBA
(`cdn.buenosaires.gob.ar/.../barrios.geojson`, en caché en `trabajo/cache-mapas/`). Fuera de la Ciudad va velado.
Los nombres de barrio se escriben como siempre («Núñez», «Villa Urquiza»): se comparan sin tildes.
La atribución («Mapa base: USIG · Límites de barrios: datos abiertos GCBA») va siempre visible en la caja del mapa.

## Zonas (para que los subtítulos no se tapen)
- Cabecera (logo + píldora) arriba; contenido entre el 13 % y el 55 % del alto; subtítulos de
  `motor/subtitulos.py` centrados al 62 %; `nota` al ~71 %. Nada legible por debajo del 75 % (interfaz de Instagram).
- En 4:5 cada tipo tiene su propia composición (mapa y barras lado a lado, columnas más bajas): no se recorta.

## Reglas
- Todo número sale de `investigacion/datos/` o `investigacion/hallazgos/`, con fuente en la `nota` y en el cierre.
- Si un grupo de barrios no está definido con exactitud en la fuente, se pintan solo los nombrados y se aclara en la nota.
- Se revisa con `--cuadros` y después con `motor/hoja.py` sobre el video armado; siempre pasa por el auditor.
