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

## Imágenes: qué se puede usar
- **Fotos de propiedades: solo las autorizadas** (columna "Autorizada" en `propiedades/inventario.md`). Hoy son **Caseros 499, Roosevelt 2229 y Luis María Campos 1244**. Si una no figura como autorizada, NO se usa, ni siquiera de fondo o desenfocada.
- **Las fotos de propiedades no son el eje del contenido.** Por defecto:
  - Educativo, captación y marca usan **fondos de marca** (`"fondo"`) o **fotos de stock con personas** (estilo de las aprobadas). El stock tiene que tener **licencia comercial** y nunca se presenta como propiedad, cliente o testimonio real.
  - De una propiedad se toma, como mucho, **una escena o foto puntual**.
  - Se usa mucho material de propiedad **solo si el pedido lo dice** explícitamente.
- Revisar cada foto antes de usarla: que no tenga carteles de otras inmobiliarias, patentes legibles ni personas identificables sin permiso.

## Separación de marcas
Nada de **Psico Studios** (otra marca del mismo dueño): ni colores, ni logo, ni copys, ni fotos, ni CTA, ni ejemplos. La dirección vigente es **Luis María Campos 559**; "Perú 89" es vieja.

## Reglas duras
- Solo colores de la paleta (`plantillas/estilos.css` → `:root`). No usar otros.
- Tipografía Poppins (Montserrat de respaldo). La script solo en frases de cierre.
- **Nunca inventar** datos de una propiedad: precio, m², ambientes, expensas. Si faltan, poner `[corchetes]` y avisar.
- Voseo. Sin emojis en las placas. Sin "imperdible" ni "oportunidad única".

## Estáticas: cómo generarlas
1. Si la pieza lleva foto: bajarla de Drive (**solo autorizadas**) a `material/<propiedad>/` (carpeta ignorada por git). Los links están en `propiedades/inventario.md`.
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

Fondo sin foto: `"fondo": "azul" | "celeste-azul" | "azul-violeta" | "violeta-celeste" | "negro"` (gradientes del manual). Si hay `foto`, manda la foto.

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
