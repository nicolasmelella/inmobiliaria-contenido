# Estilo de la marca — Proyecto Dos Realty

> Lo que el productor y el auditor tienen que saber y no entra en `marca.json`.
> **Marca nueva.** Este repo salió del motor de contenido de Psico Studios: el motor es el mismo, pero el
> branding es OTRO. No usar nada de Psico Studios (colores, logo, fuentes, copys, fotos, CTA, tono).
> Fuente: manual de marca «PROYECTO DOS Guidelines» (MediaHaus), en `marca/manual/`. Cargado el 2026-11-16.
> Todo lo marcado «(a completar)» falta definir con el usuario.

## Qué hacemos y para quién
- **Proyecto Dos Realty** («Proyecto Dos»), inmobiliaria. Oficina: **Av. Luis María Campos 559, Belgrano, CABA** (confirmada por el usuario el 2026-12-07; «Perú 89, 7.º piso» del manual y la tarjeta es vieja: no usar). Web: www.proyectodos.com.ar.
- Cómo se presentan: «Somos un equipo de jóvenes profesionales con amplia trayectoria en el mercado inmobiliario».
- Ejemplos del manual: emprendimientos (Edificio Co-living 9 de Julio, para estudiantes y jóvenes graduados),
  inversión («Seguridad y confianza en tu inversión»), proyectos en Tulum, México (Aldea Zama). Confirmar cuáles son reales.
- Años de trayectoria y diferencial: (a completar).

## Objetivo y estrategia (definido por el usuario, 2026-11-16)
- **Objetivo:** CAPTAR. Cada pieza tiene que acercar a un **propietario que quiere vender** o a un **comprador /
  inversor con capital**. El contenido es **educativo**: enseña algo útil y cierra con un CTA de captación.
- **Públicos (solo estos tres):**
  1. **Vendedores:** tienen una propiedad y quieren venderla. Dolores: no saber cuánto vale, publicar caro y que
     no se venda, ofertas bajas, papeles (sucesión, planos, escritura), impuestos y gastos de la venta, con qué
     comprar después.
  2. **Compradores:** tienen el capital y buscan dónde vivir. Dolores: precio justo vs. inflado, cuánto negociar,
     gastos de escritura, crédito hipotecario, qué revisar antes de reservar, usado vs. a estrenar.
  3. **Inversores:** buscan renta o valorización. Dolores: qué barrio rinde más, renta en USD, pozo vs. usado,
     comprar lote para construir, riesgos, temporario vs. tradicional.
- **Zona:** Capital Federal. Foco: **Belgrano, Palermo, Recoleta, Colegiales, Núñez, Saavedra, Chacarita y
  Coghlan**. Otros barrios de CABA se aceptan.
- **Qué buscamos siempre:** **casas, departamentos y lotes para construir.**
- **CTA según público:**
  - Vendedor → «PEDÍ TU TASACIÓN» / «QUIERO VENDER» / «Escribinos: tasamos sin cargo».
  - Comprador → «QUIERO RECIBIR PROPIEDADES» / «VER PROPIEDADES».
  - Inversor → «QUIERO OPORTUNIDADES» / «HABLEMOS DE TU INVERSIÓN».
- **Pilares de contenido:**
  1. **Datos del mercado por barrio** (m², tendencia, tiempo de venta, margen de negociación) → los tres públicos.
  2. **Guías paso a paso** (cómo vender, cómo comprar, gastos, papeles) → vendedor / comprador.
  3. **Números de inversión** (renta, lote: qué se puede construir, pozo vs. usado) → inversor.
  4. **Errores comunes** (publicar caro, no tasar, reservar sin revisar) → vendedor / comprador.
  5. **Barrio por barrio** (qué buscar, perfiles, precios) → los tres; refuerza que somos de la zona.
- **Datos:** todo número que salga en una pieza tiene que tener fuente y fecha en `investigacion/` (nunca
  inventar ni redondear a ojo). Si las fuentes no coinciden, decirlo en el chat y usar rangos o la más confiable.
  En la pieza va la fuente chica si el dato es fuerte («Fuente: Zonaprop, oct. 2026»).

## Datos del negocio (completar; nunca inventar)
- Zona: CABA (ver barrios foco en «Objetivo y estrategia»).
- Contacto: teléfono/WhatsApp (+54 11) 4041 5356 (de la tarjeta comercial; confirmar si es el WhatsApp para piezas).
- CTA por defecto: «VER PROPIEDADES». Otros: «QUIERO RECIBIR PROPIEDADES», «CONTACTANOS», «PEDÍ TU TASACIÓN».
- Instagram: (a completar)
- Matrícula / corredor responsable: (a completar si va en las piezas).
- Precios, m², expensas y datos de cada propiedad: SOLO los que pase el usuario. Si falta un dato, preguntar.

## Paleta (del manual)
- Neutra: negro `#080808`, blanco `#FFFFFF`, gris `#606060`, arena `#DDC5A2`.
- Complementaria: azul `#27529E` (color principal, fondo por defecto y texto del botón), celeste `#3DAAD2`,
  naranja `#E89064`, violeta `#7664CA`.
- Gradientes del manual: azul→violeta, violeta→celeste, celeste→azul (ver `marca/logos/cuadrados/7-9.png`).
- Piezas de redes del manual: fondos azul o negro/gris oscuro, texto blanco, fotos de edificios e interiores,
  dato destacado en arena (ej. «*9 de julio.*»). Usar `--fondo "#080808"` para la variante oscura.

## Formato de carrusel APROBADO del diseñador (oct. 2025)
Segundo formato de la marca, además de la placa del feed. Referencias en `marca/referencias/` (1A–1D aprobadas; 2B
con observaciones de Mele, a confirmar cuáles). Se produce con `node motor/aprobado/render.mjs` (ver `motor/aprobado/LEEME.md`).
- 4:5, foto con degradé azul→celeste desde abajo (o gradiente de marca sin foto) y marco blanco fino redondeado.
- **Portada:** ícono lineal gris en círculo blanco → título Poppins Bold centrado → bajada Regular → botón «→» en
  píldora con borde → logo horizontal blanco abajo al centro.
- **Interiores:** foto desenfocada con tinte; cajas con borde blanco redondeado y *tag* en píldora blanca (texto
  gris); listas con ✓ o numeración «01 | 02 | 03» en extra-bold; «→» abajo a la derecha.
- **Cierre:** frase en **script de pincel** («Tasamos con datos, no con suposiciones.»; fuente libre Mr Dafoe
  como reemplazo hasta tener la original) → bajada con **negrita** en la idea clave → CTA en píldora celeste.
- Copys aprobados de ese formato: «Protegé tu casa de embargos / Descubrí el Bien de Familia» · «¿Cómo se calcula
  el valor de una propiedad?» · «¿Querés saber cómo hacerlo? → Contactanos».

## Tipografía
- **En redes (lo que usa hoy el feed, manda sobre el manual): Poppins.** Título Poppins Bold, bajada Poppins
  Regular, etiqueta Poppins Medium. El manual dice Montserrat (queda en `fuentes/` para papelería/otros usos).
- Texto en minúsculas normales; la etiqueta y el botón en MAYÚSCULAS.

## Formato de placa (de los posteos reales del usuario, 2026-11-16)
- Foto de edificios/propiedades de Buenos Aires a pantalla completa, con tinte azul arriba y velo oscuro abajo.
- Logo **horizontal blanco** arriba a la izquierda (`marca/logo-horizontal-blanco.png`).
- Abajo a la izquierda, en este orden: **etiqueta** (píldora con degradado celeste→azul, MAYÚSCULAS) →
  **título** en Poppins Bold blanco (1–3 renglones) → **bajada** en Poppins Regular → **botón blanco** con texto azul
  en MAYÚSCULAS, alineado a la izquierda.
- Comando: `python3 motor/placa.py --texto "Título | bajada" --etiqueta "PROPIEDADES SELECCIONADAS"
  --cta "Ver propiedades" --imagen mis-imagenes/x.jpg --salida salida/placas/x` (la marca ya trae todo lo demás).

## Copys aprobados (posteos del usuario; usar como base)
- Etiqueta «PROPIEDADES SELECCIONADAS» · «Descubrí el estilo de vida que buscás» | «Conocé nuestras propiedades en
  Buenos Aires y encontrá la tuya» · botón «VER PROPIEDADES».
- Etiqueta «SUMATE A LA COMUNIDAD» · «Tu próximo hogar está más cerca de lo que pensás» | «Seguinos y recibí antes
  que nadie las mejores oportunidades en Buenos Aires» · botón «QUIERO RECIBIR PROPIEDADES».
- Tono que se ve: aspiracional y cercano (hogar, estilo de vida, oportunidades), foco en **Buenos Aires**.

## Logo
- `marca/logo-horizontal-blanco.png`: horizontal blanco; es el que va en las placas (arriba a la izquierda).
- `marca/logo-simbolo-blanco.png`: la «P» blanca sola (avatares, marcas de agua, explainer).
- `marca/logo.png`: símbolo + «PROYECTO DOS REALTY» apilado, blanco (cierres de video, portadas).
- `marca/logos/`: versiones negras/grises para fondos claros (`--logo marca/logos/...`).
- `marca/logos/cuadrados/`: los 15 avatares cuadrados del manual (perfil de redes).
- Respetar el área de protección del manual (1X alrededor). No deformar ni recolorear fuera de la paleta.
  Usos incorrectos del manual: logo sobre rojo, sobre fondos que no son de la paleta o sobre fotos sin contraste.

## Tono
- Registro: voseo rioplatense («Contactanos», «Encontranos en»). Profesional, joven, de confianza.
- Frases cortas, una idea por renglón. **Negrita** solo en la idea que importa.
- Sin emojis en las placas (en el copy del posteo, 1–2 funcionales como máximo: 📍 🔑 📩).
- Números concretos en vez de adjetivos («a 2 cuadras del subte D», no «excelente ubicación»).
- Términos técnicos (escritura, bien de familia, tasación) siempre explicados.
- Palabras que usamos: tasación con datos, acompañamiento, tu propiedad, tu próximo hogar, barrio (por su nombre).
- Palabras que NO usamos: «imperdible», «oportunidad única», «no te lo pierdas», «espectacular», «divino».
  Nada de urgencia falsa («últimas unidades» si no es cierto).
- **Enfoque siempre informativo, nunca agresivo ni negativo** (pedido del usuario, 2026-12-11). Explicamos cómo
  funciona el mercado y qué puede hacer cada uno; no asustamos, no retamos ni señalamos al que lo hizo «mal».
  - Ganchos con **curiosidad o dato**, no con miedo ni culpa. Sí: «¿Cuánto tarda en reservarse un depto que se
    vende?». No: «Si el tuyo lleva ocho meses publicado, ya sabés por qué».
  - Hablar de **lo que funciona**, no de lo que falla. Sí: «Los que se venden suelen salir con un precio cerca del
    de cierre». No: «Publicar caro te deja afuera», «te cuesta meses», «96 de cada 100 siguen esperando».
  - Los números se presentan como contexto, no como amenaza; sin dramatizar («una locura», «demencial»).
  - El CTA es una ayuda, no un rescate: «Si querés saber cuánto vale tu propiedad hoy, te ayudamos con la tasación».

## Imágenes (actualizado 2026-12-07)
- **Propias** (`mis-imagenes/`) **o stock con licencia comercial** (`mis-imagenes/stock/`, anotando banco y
  licencia en `mis-imagenes/stock/LICENCIAS.md`). El stock nunca se presenta como propiedad, cliente o testimonio real.
  Nunca imágenes sacadas de internet sin licencia ni de otras marcas.
- **Fotos de propiedades: solo las autorizadas** (columna «Autorizada» de `propiedades/inventario.md`; hoy
  Caseros 499, Roosevelt 2229 y Luis María Campos 1244). Las demás carpetas de Drive son solo referencia interna.
- **Las fotos de propiedades no son el eje:** por defecto fondos de marca o stock con personas; de una propiedad,
  como mucho una escena puntual, salvo que el usuario pida usar más material.
- Revisar cada foto: sin carteles de otras inmobiliarias, patentes, datos personales ni caras sin permiso.
- Nombrarlas por propiedad y ambiente: `depto-palermo-3amb/living-balcon.jpg`.
- Qué no mostrar: datos personales de propietarios/inquilinos, patentes, caras sin permiso, direcciones exactas
  si el usuario no lo autoriza.

## IA
- Igual que en el motor original: escenas generadas con IA solo como ilustración, nunca presentadas como
  propiedades, clientes o testimonios reales. Nunca «mejorar» una propiedad con IA de forma que engañe
  (agregar ambientes, vistas o terminaciones que no tiene). Pedir OK antes de cada generación.

## Pronunciación (para la voz)
- «PH» → «pe hache» (en `locucion.txt`; el subtítulo dice «PH»). Agregada 2026-12-10.
- Montos y unidades se escriben como se dicen: «USD 3.900/m²» → «tres mil novecientos dólares el metro». Los
  números chicos en letras («nueve de cada diez»). El subtítulo usa la grafía normal.

## Reglas aprendidas
<!-- El productor anota acá cada corrección tuya, con fecha. Las viejas se tachan, no se borran. -->
- 2026-11-16: repo creado a partir de motor-contenido. Mismo motor, branding nuevo (no reutilizar Psico Studios).
- 2026-12-07: dirección vigente Luis María Campos 559. Stock con licencia permitido. Solo fotos de propiedades
  autorizadas y nunca como eje. Se suma el formato de carrusel aprobado del diseñador (`motor/aprobado/`).
- 2026-12-10 (auditor): subtítulos todo en Poppins (renglón 2 en Poppins Medium Italic, `fuentes/Poppins-MediumItalic.ttf`,
  OFL, de google/fonts): `marca.json` → `fuentes.acento` pasa de ~~Montserrat-MediumItalic~~ a Poppins-MediumItalic.
  Notas de fuente legibles (≈25 px a 1080, color #A9B3C2) y siempre por arriba del 75 % del alto. En 4:5 los
  subtítulos van más abajo (`subtitulos_pos` 0,745) para no dejar vacío el tercio inferior. El texto en pantalla
  repite la redacción del guion (nada de sinónimos: «se levantaron», «terreno»).
- 2026-12-10: voz de los videos: Mauricio (ElevenLabs, `voz.voice_id` en `marca.json`, eleven_multilingual_v2).
  En el reel de obra nueva se usó velocidad 1.15 (a 1.0 duraba 48 s; a 1.15, 40 s, y se entiende bien).
  Regla de pronunciación «PH → pe hache». Reels de datos sin fotos: motion gráfico sobre el mapa real de la Ciudad
  (`motor/escenas/`), con la fuente chica en cada escena con datos y en el cierre; decir «puede valer más», nunca
  prometer un valor.
- 2026-12-12 (productor, reel «Dos deptos iguales»): el guion estimado en ~55 s dio 73 s de voz a velocidad 1.1 y
  63 s a 1.2 (el máximo de ElevenLabs); se usó 1.2 sin tocar el texto aprobado. Para reels de ~55 s, el guion tiene
  que rondar las 150 palabras (≈2,7 palabras/s a 1.2), no 200. A y B como ejemplo ilustrativo: sello «Ejemplo
  ilustrativo» en pantalla mientras se los muestra y en la nota del cierre.
- 2026-12-12 (auditor + usuario, v2 del reel «Dos deptos iguales»): recorte de texto aprobado por el usuario; voz a
  velocidad 1.1 (más natural que 1.2). Sello «Ejemplo ilustrativo» desde que aparecen A y B; el cuadro 0 ya muestra
  la escena; cierre de marca ~2,5 s y nunca en silencio (música debajo). Música y efectos discretos (whoosh,
  conteo, clic, acento en el CTA) sincronizados con lo que pasa en pantalla: `motor/sonido.py`, `motor/sonidos.md`.
  El título en pantalla no repite textual el subtítulo al mismo tiempo: se resalta solo la palabra clave.
- 2026-12-12 (usuario + auditor, v3 del reel «Dos deptos iguales»): ~~música debajo~~ → **reels sin música**,
  con efectos que se oigan (whoosh en los cambios de bloque, campanita al cierre), siempre debajo de la voz y sin
  saturar. Voz a 1.0–1.05 (152 palabras = ~55 s a 1.05). Audio entregado en estéreo 48 kHz, −14 LUFS, pico real
  ≤ −1,5 dBTP (`motor/README.md`). Placa final ~2 s después de la voz, con el acento para que no quede muda.
  Cambio de etiqueta de bloque (p. ej. MERCADO EN CABA → TASACIÓN) en corte seco; nada de centro vacío en pantalla.
- 2026-12-12 (usuario + auditor, v4 del reel «Dos deptos iguales»): un dato que un operador del mercado dijo al
  pasar, sin metodología, va en pantalla como «estimación de operadores del mercado inmobiliario, CABA, <mes año>»
  y **nunca con el nombre del operador** (~~«relevamiento de operaciones en CABA, 2026»~~). Rótulos en pantalla con
  las palabras del guion («Vendido» / «Publicado», no «Reservado» / «En venta»). Sin whoosh pegado a la campanita
  del cierre; campanita a −13 dB. Pausas de la voz de más de 0,35 s → 0,3 s (`motor/pausas.py`). En 9:16, ≥ 60 px
  entre el contenido y los subtítulos.
- 2026-11-16: marca Proyecto Dos cargada desde el manual. Formato de placa ajustado a 2 posteos reales del usuario
  (Poppins, etiqueta con degradado, logo horizontal arriba a la izquierda, botón blanco). Falta que apruebe las pruebas.
