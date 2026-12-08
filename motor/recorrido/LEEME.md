# Recorrido interactivo de una propiedad (página + reel)

Página web oscura con la marca: portada con datos y precio, grilla de ambientes numerados (pestañas
Departamento / Edificio) y una tarjeta por ambiente con sus fotos, que van pasando solas, y el botón
«Coordinar visita» (abre WhatsApp con un mensaje). Con `?reel` se le suma una cabecera y un cursor, y
`recorrido.mjs` la graba navegándola. Así sale un reel 9:16 del estilo «mirá cómo se recorre».

```bash
node motor/recorrido/recorrido.mjs piezas/recorrido-aguero-1600.json             # página + reel
node motor/recorrido/recorrido.mjs piezas/recorrido-aguero-1600.json --sin-reel  # solo la página
```
Salida: `salida/recorrido/<nombre>/`:
- `index.html`, con `fotos/`, `fuentes/`, `logo.png`, `estilos.css` y `app.js`. Las rutas son relativas, así que se abre con doble clic o se sube tal cual a un hosting.
- `reel_9x16.mp4`: 1080x1920 a 30 fps, sin audio. La música se elige en Instagram.

## Pieza (JSON)
- `seleccion`: la selección de fotos de `motor/fotos.py` (por ejemplo `depto-1637-fotos.json`). Las fotos se toman de ahí con `--original`: enteras, sin logo y con **los mismos desenfoques de privacidad**. Una foto que no esté en la selección da error.
- `portada`: foto, operacion, barrio, direccion, titulo, bajada, datos[], precio, expensas.
- `grupos[]`: nombre y paradas[]. Cada parada lleva titulo, texto y fotos[], que son los nombres de archivo sin extensión. Con más de una foto, van pasando cada `angulo_ms`.
- `mensaje_whatsapp`: el contacto sale de `marca/marca.json` → `contacto`.
- `reel`: titulo (las líneas entre `*` van en arena), bajada y `guion`. El guion admite estas acciones:
  - `["mostrar"]`
  - `["mover", sel, ms, fx?, fy?]`
  - `["clic", sel]`
  - `["desplazar", sel, ms]`
  - `["esperar", ms]`

  Selectores: `#empezar`, `.tile[data-i="N"]` (N cuenta desde 0), `.tab[data-g="1"]`, `.nav-sig`, `.nav-ant`, `.cerrar`, `#recorrido`, `#contacto` y `#whatsapp`.

## Reglas
- Solo fotos autorizadas (`propiedades/inventario.md`) y datos con fuente (`propiedades/<propiedad>.md`). Si un ambiente no tiene un dato confirmado, se deja con `"texto": ""`.
- Nada de renders ni de ambientes generados con IA: la página muestra la propiedad real.
- Sin plano, la grilla de ambientes reemplaza al plano 3D. Si hay un plano real, puede agregarse como esquema ilustrativo.
- En el reel, todo lo que hay que leer termina antes del 75 % del alto, porque abajo lo tapa la interfaz de Instagram.
