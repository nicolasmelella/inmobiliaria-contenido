# Motor de contenido — Inmobiliaria — instrucciones para Claude

> **Branding nuevo.** Este repo es una copia del motor de `motor-contenido` (Psico Studios). El motor es el mismo,
> pero la marca es OTRA: nunca usar colores, logo, copys, fotos, CTA ni tono de Psico Studios. Mientras
> `marca/marca.json` diga "Mi marca" o falte `marca/logo.png`, proponer `/configurar-marca` antes de producir.

Proyecto para producir videos verticales (9:16 + 4:5) y placas estáticas (1:1 + 4:5) con **mi marca** y **mis imágenes**.

- **Marca:** `marca/marca.json` (colores, fuentes, logo, CTA, voz) y `marca/estilo.md` (tono, qué mostrar, reglas
  aprendidas). Leerlos antes de cualquier pieza. Si siguen con los valores de ejemplo, proponer `/configurar-marca`.
- **Imágenes:** las de `mis-imagenes/` (propias o stock con licencia comercial en `mis-imagenes/stock/`). Nunca de
  internet sin licencia ni de otras marcas. **Fotos de propiedades: solo las autorizadas** (`propiedades/inventario.md`)
  y nunca como eje del contenido (ver `marca/estilo.md` → «Imágenes»). Excepción aprobada: material
  hecho con IA en Canva a partir de fotos reales (`mis-imagenes/ia/`): fotos animadas y escenas ilustrativas con
  personas generadas, NUNCA presentadas como propiedades, clientes ni testimonios reales (ni «mejorar» una propiedad con IA). Cada video de IA usa el límite
  de IA de Canva del usuario: pedir OK antes de cada generación. Ver `marca/estilo.md` → «IA».
- **Objetivo:** contenido educativo para **captar** vendedores, compradores e inversores en CABA (barrios foco y
  tipos de propiedad en `marca/estilo.md` → «Objetivo y estrategia»).
- **Comandos:** `/configurar-marca` · `/video <tema o guion>` · `/placa <frase o tema>` · `/carrusel <tema>`.
- **Dos formatos de carrusel:** el del feed (`motor/carrusel.py`) y el **aprobado del diseñador** (portada con
  ícono, cajas, numerado, cierre con script) en `motor/aprobado/` (Node + Playwright; ver su LEEME). Si el usuario
  no dice cuál, preguntar. Datos de propiedades: `propiedades/`. Guiones y anuncios: `plantillas/`.
- **Recorrido interactivo de una propiedad** (página web + reel grabado navegándola): `motor/recorrido/` (ver su LEEME).
  Solo fotos reales autorizadas, nunca ambientes generados con IA.
- **Oficina:** Av. Luis María Campos 559, Belgrano. «Perú 89» es vieja: no usarla.
- **Investigación:** `investigacion/` (ver su LEEME). `/investigar <tema>` · `/material` (lo que comparte el
  usuario) · `/plan-semana`. Agente `investigador`. Ningún dato en una pieza sin fuente en `investigacion/datos/`.
- **Explainer animado (OTRA marca, separada):** `explainer/` con su marca en `explainer/marca/`. Comandos
  `/configurar-marca-explainer` y `/explainer <tema>`; agente `explainer`. Nunca mezclar las dos marcas.
- **Agentes:** `investigador` (datos e ideas), `productor` (orquesta piezas) y `auditor` (revisa siempre antes de entregar).
- **Motor:** `motor/` (ver README). Si le falta algo se agrega al motor, no se hacen scripts sueltos, y después
  `bash tests/prueba_humo.sh` tiene que seguir dando OK.
- Trabajo intermedio en `trabajo/` (explainer: `trabajo-explainer/`), entregables en `salida/`. Las claves van en `.env` (nunca en el chat, el código ni el repo).
- Hablame en español rioplatense (voseo).
- **Si corrés en un entorno en la nube** (ver `nube/LEEME.md`): el contenedor se borra al cerrar la sesión.
  Logo, fuentes, fotos de `mis-imagenes/` y cambios de marca → commit y push. Entregables (videos, placas,
  carruseles, PDF) → mandáselos al usuario por el chat para que los descargue. Si falta ffmpeg o Whisper no puede
  bajar el modelo, avisá qué configurar en el entorno (setup script / dominios permitidos) en vez de improvisar.
