# Carruseles con el estilo APROBADO del diseñador

Reproduce los carruseles aprobados de oct. 2025 (`marca/referencias/`): portada con ícono, interiores con cajas o numeración y cierre con frase en script. Es el segundo formato de la marca. El del feed lo hacen `motor/placa.py` y `motor/carrusel.py`.

```bash
npm install                                   # una vez (íconos lucide-static); requiere playwright
node motor/aprobado/render.mjs ejemplo/aprobado-educativo.json   # → salida/aprobado/aprobado-educativo/*.png
```

## Pieza (JSON)
`{"formato": "feed" | "story", "slides": [ {layout, ...}, ... ]}`. Las rutas de fotos son relativas al JSON.

| layout | Para qué | Campos |
|---|---|---|
| `portada` | Primera slide | foto o fondo, icono, titulo, bajada, flecha |
| `cajas` | Interior con listas ✓ | foto (se desenfoca) o fondo, encabezado{icono,texto}, cajas[{tag, items[]}] |
| `numerado` | Interior «01 \| 02 \| 03» | foto o fondo, items[{titulo, texto}] |
| `cierre` | Última slide | foto o fondo, firma (script), bajada, pregunta, cta |
| `propiedad` | Portada de propiedad | foto, operacion, barrio, titulo, datos[{icono,texto}], precio, expensas |
| `ficha` | Ficha técnica | foto, encabezado, datos[{icono,texto}], cajas |
| `foto` | Galería | foto, pie |

- **Fondo sin foto:** `"fondo"` puede ser `azul`, `celeste-azul`, `azul-violeta`, `violeta-celeste` o `negro` (gradientes del manual).
- **Piezas de datos:**
  - `numerado` acepta `"titulo"` (qué se mide, arriba) e ítems con `"valor"`: el valor va grande en arena y la numeración se achica.
  - En `cajas`, `"vineta": "check" | "numero" | "ninguna"` por caja; un ítem `"Palermo | USD 152.000"` se arma como fila de tabla con el valor a la derecha.
  - `"grande": true` en cualquier slide agranda la tipografía (piezas con poco texto).
  - Ejemplo completo: `piezas/m2-corredor-norte.json`.
- **Fuente del dato:** `"fuente": "Fuente: Zonaprop, sept. 2026. Precio publicado."` en cada slide con números (va chica, abajo).
- **Otras opciones:** `encuadre` (CSS background-position), `marco:false`, `logo:false`, `flecha:false`.
- **Texto:** `**negrita**` y `\n` para cortar renglón.
- **Íconos:** casa, llave, documento, reloj, tasacion, ubicacion, dormitorio, bano, cochera, m2, jardin, luz, seguridad, legal, banco, calculadora, edificio, ambientes, antiguedad, expensas, pileta, terraza, amenities, estrella, o cualquier nombre de lucide-static.
- **Reglas:** nunca inventar datos de propiedades (poner `[corchetes]`). Solo fotos autorizadas o stock con licencia.
- **Colores y fuentes:** solo los de `estilos.css` (`:root`), sacados del manual. Fuentes en `fuentes/`.
