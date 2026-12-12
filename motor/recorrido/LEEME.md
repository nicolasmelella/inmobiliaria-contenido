# Ficha + recorrido interactivo de una propiedad (página + reel)

Página web oscura con la marca. Tiene estas secciones:
1. **Portada:** foto, datos y precio.
2. **Ficha técnica.**
3. **Recorrido:** grilla de ambientes numerados en dos pestañas, Departamento y Edificio. Cada ambiente abre una tarjeta con sus fotos enteras, que van pasando solas.
4. **Destacados** (por qué esta propiedad).
5. **Pensado para:** perfiles de comprador según el tipo de propiedad (p. ej. en un 2 ambientes: inversor que busca renta, pareja joven, joven profesional), cada uno con sus razones. Los perfiles hablan de la unidad; los lugares de la zona son los mismos para todos.
6. **La zona:** mapa (base oficial USIG en la paleta de la marca) con un pin por lugar con el ícono de su categoría y el pin de la propiedad marcando la cuadra. Arriba, filtros por categoría (Transporte, Supermercados, Compras, Plazas y parques, Salud, Universidades, Cultura y turismo). Tocar un pin muestra nombre, dirección y distancia. Debajo, opcional, un bloque de datos del barrio (p. ej. «Por qué Recoleta») en tarjetas con cifra y fuente corta; en el reel no aparece.
7. **Contacto:** botón de WhatsApp con un mensaje ya escrito.

Con `?reel` la página arma una «puesta en escena»:
- fondo con brillo;
- cabecera;
- la página dentro de un marco;
- cursor;
- cámara;
- placa final.

`recorrido.mjs` la graba **cuadro a cuadro**: el reloj de la página y las animaciones CSS avanzan exactamente 1/60 s por cuadro. Así el video sale fluido, a 60 fps, aunque la máquina sea lenta. Además le suma efectos de sonido sutiles generados con ffmpeg (clic, apertura, barrido), sin licencias de por medio. La música se elige en Instagram.

```bash
node motor/recorrido/recorrido.mjs piezas/recorrido-aguero-1600.json             # página + reel (~2-4 min)
node motor/recorrido/recorrido.mjs piezas/recorrido-aguero-1600.json --sin-reel  # solo la página
```
Salida en `salida/recorrido/<nombre>/`:
- `index.html`, con `fotos/`, `fuentes/`, `logo.png`, `estilos.css` y `app.js`. Las rutas son relativas.
- `reel_9x16.mp4`: 1080x1920 a 60 fps.

## Pieza (JSON)
- **`seleccion`:** la selección de fotos de `motor/fotos.py`. Las fotos salen con `--original`: enteras, sin logo y con los **mismos desenfoques de privacidad** que el carrusel.
- **`portada`:** foto, operacion, barrio, direccion, titulo, bajada, datos[], precio, expensas.
- **`ficha`** (opcional): `{titulo, intro?, datos: [{icono, etiqueta, valor}], fuente}`.
- **`grupos[]`:** `{nombre, paradas: [{titulo, texto, fotos[]}]}`. Los nombres de foto van sin extensión. Con más de una foto, pasan cada `angulo_ms`.
- **`oportunidad`** (opcional): `{titulo, intro?, items: [{cifra?, titulo, texto}], fuente}`.
- **`perfiles`** (opcional): `{menu?, etiqueta?, titulo, intro?, items: [{id, icono, titulo, corto?, razones: [..]}], fuente, fuente_corta?}`. Íconos: `renta`, `pareja`, `persona`, `profesional`. Cada razón tiene que salir del aviso o de `investigacion/`.
- **`zona`** (opcional): `{titulo, intro?, centro: {nombre, direccion | lat+lon}, items: [{icono, nombre, detalle?, distancia?, direccion? | lat+lon, categoria?}], datos?: {titulo, items: [{cifra, titulo, texto?, fuente}]}, fuente}`. Cada dato de `datos` tiene que estar en `investigacion/datos/` y ser del barrio, no de la unidad; nada de promesas de renta ni de valorización.
  - Con `centro`, `recorrido.mjs` corre `motor/mapa.py`: geocodifica con USIG las `direccion` sin coordenadas (y las guarda en la pieza), baja el mapa base (caché en `trabajo/cache-mapas/`) y deja `mapa.jpg` + `mapa.json`. El centro es la **cuadra**, no la dirección exacta del edificio.
  - Un lugar sin ubicación va en la lista pero no en el mapa; uno pegado a la propiedad (subte de la esquina) no lleva pin propio.
  - `distancia`: en línea recta desde la cuadra, 1 cuadra ≈ 100 m. La categoría sale del ícono (`subte`, `colectivo`, `super`, `compras`, `gastronomia`, `salud`, `parque`, `estudio`, `museo`) o de `categoria`. Comercios y plazas sin dirección oficial: coordenadas de OpenStreetMap (Nominatim), anotadas en `investigacion/datos/lugares-<propiedad>.csv`.
- **Íconos:** m2, ambientes, dormitorio, bano, cochera, expensas, precio, operacion, amenities, pileta, airbnb, ubicacion, subte, colectivo, compras, salud, parque, museo, gastronomia, estudio, avenida, antiguedad, orientacion, luz, piso, credito. También sirve cualquier nombre de lucide-static.
- **`mensaje_whatsapp`:** el contacto sale de `marca/marca.json` → `contacto`.
- **`reel`:** titulo (las líneas entre `*` van en arena), bajada, `final {titulo, cta, precio?}`, `fps` (60), `sonido` (true) y `guion`.

### Guion del reel
Es una lista de pasos que se ejecutan en orden:

| Paso | Qué hace |
|---|---|
| `["intro", ms]` | Entra la cabecera y sube el marco. |
| `["mostrar"]` / `["ocultar"]` | Muestra u oculta el cursor. |
| `["mover", sel, ms, fx?, fy?]` | Mueve el cursor en curva hasta el elemento. `fx` y `fy` indican el punto dentro del elemento, de 0 a 1. |
| `["clic", sel]` | Hace clic, con onda y sonido. |
| `["desplazar", sel, ms]` | Desplaza la página dentro del marco hasta esa sección. |
| `["revelar", sel]` | Hace aparecer los bloques de esa sección. |
| `["camara", sel, escala, ms, fy?]` | Acerca la cámara hacia el elemento. `["camara", "inicio", 1, ms]` la vuelve a la posición inicial. |
| `["esperar", ms]` | Pausa. |
| `["compactar"]` | Achica la cabecera del reel (logo y título) para ganar alto en las secciones de lectura. Ponerlo antes de un `desplazar`, no justo antes. |
| `["final", ms]` | Muestra la placa final con logo, dirección, precio y contacto. |

Selectores disponibles:
- botones y controles: `#empezar`, `.tile[data-i="N"]` (N cuenta desde 0), `.tab[data-g="1"]`, `.nav-sig`, `.nav-ant`, `.cerrar`, `.tarjeta`, `#whatsapp`, `#zona .chip[data-cat="Supermercados"]` (filtro, solo página), `.pin[data-k="N"]` (pin del lugar N de `zona.items`);
- secciones: `#ficha`, `#recorrido`, `#oportunidad`, `#perfiles`, `#zona`, `#contacto`.

## Reglas
- Solo se usan fotos autorizadas (`propiedades/inventario.md`).
- **Datos con fuente:** los de la propiedad, de `propiedades/<propiedad>.md`; los de mercado y zona, de `investigacion/datos/` o `investigacion/hallazgos/`. Lo que no esté confirmado no se pone: un ambiente sin dato va con `"texto": ""`.
- **Mapa:** atribución visible a USIG (Gobierno de la Ciudad); no se sacan los rótulos del mapa base.
- Nada de renders ni ambientes generados con IA: la página muestra la propiedad real.
- Sin plano, la grilla de ambientes reemplaza al plano 3D.
- En el reel, todo lo que hay que leer termina antes del 75 % del alto, porque abajo lo tapa la interfaz de Instagram.
