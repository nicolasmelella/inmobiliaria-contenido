# Motor de contenido · Proyecto Dos Realty

Este repo genera contenido (publicaciones y anuncios, sobre todo **estáticas y videos**) para **Proyecto Dos Realty**:
- Inmobiliaria de CABA.
- Oficina: Av. Luis María Campos 559, Belgrano.
- Zona fuerte: corredor norte.

## Antes de crear cualquier pieza, leer
1. `marca/marca.md`: logo, paleta, tipografía y sistema visual aprobado.
2. `marca/tono.md`: voseo, reglas de copy, fórmulas y CTAs.
3. `estrategia/pilares.md`: pilares y banco de temas.
4. Según la pieza:
   - Video: `plantillas/video/guiones.md`.
   - Anuncio: `plantillas/anuncios/meta-ads.md`.
   - Propiedad: `propiedades/<propiedad>.md`.
5. Las referencias visuales aprobadas están en `marca/referencias/`. Mirarlas.

## Reglas duras
- Solo colores de la paleta (`plantillas/estilos.css` → `:root`). No usar otros.
- Tipografía Poppins (Montserrat de respaldo). La script solo en frases de cierre.
- **Nunca inventar** datos de una propiedad: precio, m², ambientes, expensas. Si faltan, poner `[corchetes]` y avisar.
- Voseo. Sin emojis en las placas. Sin "imperdible" ni "oportunidad única".

## Estáticas: cómo generarlas
1. Bajar las fotos de Drive a `material/<propiedad>/` (carpeta ignorada por git). Los links están en `propiedades/inventario.md`.
2. Crear `piezas/<fecha>-<tema>.json`, copiando `piezas/_ejemplo-*.json`.
3. Renderizar: `node motor/render.mjs piezas/<archivo>.json` → PNG en `salidas/<archivo>/`.
4. Mirar los PNG antes de entregar: que el texto no tape caras, que se lea sobre la foto y que no haya cortes.

Requisitos: `npm install` y playwright (`npm i -D playwright && npx playwright install chromium` en una máquina local).

### Layouts
| layout | Para qué | Campos |
|---|---|---|
| `portada` | Primera slide de un carrusel | foto, icono, titulo, bajada, flecha |
| `cajas` | Interior con listas ✓ | foto (se desenfoca), encabezado{icono,texto}, cajas[{tag, items[]}] |
| `numerado` | Interior "01 \| 02 \| 03" | foto, items[{titulo, texto}] |
| `cierre` | Última slide, frase y CTA | foto, firma (script), bajada, pregunta, cta |
| `propiedad` | Portada de propiedad | foto, operacion, barrio, titulo, datos[{icono,texto}], precio, expensas |
| `ficha` | Ficha técnica | foto, encabezado, datos[{icono,texto}], cajas |
| `foto` | Galería | foto, pie |

- **Opciones comunes:** `"formato": "story"` (1080×1920) en la pieza, `encuadre` (CSS background-position), `marco:false`, `logo:false` y `flecha:false`.
- **Texto:** `**negrita**` y `\n` para salto de línea.
- **Íconos:** casa, llave, documento, reloj, tasacion, ubicacion, dormitorio, bano, cochera, m2, jardin, luz, seguridad, legal, banco, calculadora, edificio, ambientes, antiguedad, expensas, pileta, terraza, amenities, estrella. También sirve cualquier nombre de lucide-static.

## Videos
Los videos se editan fuera de este repo. Acá se genera:
- El **guion** completo con la ficha de `plantillas/video/guiones.md`.
- La **portada** del reel (`formato: story`, `layout: portada`).
- El **copy** del posteo.

## Entregables por pieza
Para cada pieza entregar: PNGs + copy del posteo (o texto principal, título y CTA del ad) + pilar + sugerencia de día y horario.
