# Reglas del proyecto videos-ia

- La especificación es `guia-flujo-videos-ia.md`; el uso está en `README.md`.
- Para un brief nuevo: escribí `briefs/<proyecto>.shots.json` con las reglas de
  `python src/01_guion.py --brief <brief> --prompt` y validalo con `--shots`.
- Nunca imprimas, loguees ni escribas claves de API. Se leen de `.env`; en la nube las inyecta el proxy: correr con `CLAVES_POR_PROXY=1`.
- Antes de generar videos pagos (Grok), mostrá las imágenes y esperá el OK del usuario.
- Probá con 1 escena (`--solo-escena`) antes de correr todas con un motor pago.
- `prompt_imagen` nunca pide texto ni logos; el texto va en la edición.
- La pronunciación de la marca va en `brand.yaml → pronunciacion` (solo afecta a la voz, no a los subtítulos).
- Lo marcado con ⚠️ en `config.yaml` y en los scripts no está verificado contra la doc oficial.
- Después de generar la voz, recordale al usuario que la escuche completa.
