# Motor de contenido · Proyecto Dos Realty

Sistema para producir publicaciones y anuncios de la inmobiliaria con la marca siempre respetada.

```
marca/        identidad: logos, fuentes, paleta, tono y piezas de referencia aprobadas
estrategia/   pilares de contenido y banco de temas
plantillas/   estilos de las estáticas, guiones de video y fórmulas de anuncios
motor/        render.mjs: pasa una pieza JSON a PNG con la marca aplicada
piezas/       piezas a producir (JSON). _ejemplo-*.json sirven de base
propiedades/  ficha de cada propiedad + inventario de material en Drive
brief/        información pendiente del cliente
```

Generar una pieza:
```bash
npm install
node motor/render.mjs piezas/_ejemplo-educativo.json
```
Las instrucciones completas para trabajar con Claude están en `CLAUDE.md`.
