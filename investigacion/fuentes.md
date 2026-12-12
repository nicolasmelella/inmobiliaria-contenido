# Fuentes

Estado de acceso desde la sesión en la nube (probado el 2026-11-16):
- ✅ **Búsqueda web**: anda. Sirve para notas de medios, informes y datos oficiales.
- ⛔ **Lectura directa de páginas** (portales, webs, Instagram): bloqueada por la red del entorno. Se habilita
  agregando esos dominios a los permitidos del entorno en la nube.
- ⚠️ **Instagram** pide login para casi todo: aunque se habilite el dominio, no se puede leer de forma confiable.
  Camino: el usuario manda capturas o links a `investigacion/entrada/`.
- ⚠️ **Portales** (Zonaprop, Argenprop, MercadoLibre) tienen protección anti-robots y sus términos limitan la
  extracción automática. Para avisos concretos: el usuario pasa links o capturas. Para tendencias: sus informes
  públicos de precios (salen en medios y en sus blogs).

**Actualización 2026-12-08:** desde esta sesión la **lectura directa sí anduvo** (curl a PDFs de Zonaprop, UCEMA,
UADE, Estadística Ciudad, páginas de Mudafy, iProfesional, Ámbito, GuestFavorites y buenosaires.gob.ar).
Fallaron: turismo.buenosaires.gob.ar (PDF de la Res. 8/ENTUR/2025), boletinoficial.buenosaires.gob.ar,
data.buenosaires.gob.ar (API CKAN) y overpass-api.de. Andan bien para ubicar direcciones y medir distancias:
- **USIG** (geocodificador oficial): `https://servicios.usig.buenosaires.gob.ar/normalizar/?direccion=...&geocodificar=true`
  y `https://ws.usig.buenosaires.gob.ar/datos_utiles?calle=...&altura=...` (barrio, comuna, CP, área hospitalaria).
- **Datos abiertos GCBA (CDN):** `https://cdn.buenosaires.gob.ar/datosabiertos/datasets/...` → estaciones de subte
  (`sbase/subte-estaciones/estaciones-de-subte.csv`), paradas de colectivo
  (`transporte-y-obras-publicas/colectivos-paradas/paradas-de-colectivo.geojson`), hospitales
  (`salud/hospitales/hospitales.csv`), universidades (`ministerio-de-educacion/universidades/universidades.csv`),
  espacios verdes (`secretaria-de-desarrollo-urbano/espacios-verdes/espacio-verde-publico.csv`). Los datasets no
  siempre tienen fecha: verificar lo que pueda haber cambiado (recorridos, sedes).
- **Estadística Ciudad, informe trimestral de venta de departamentos** (ej. ir_2026_2052.pdf, 2.º trim. 2026):
  trae m² publicado por **barrio y ambientes, usado y a estrenar**. Es la mejor fuente oficial por barrio.
- **Temporario:** GuestFavorites (por barrio, comercial), Zipcode (vía notas), AirDNA (gratis solo a nivel ciudad).

**Actualización 2026-12-08 (bis, «Recoleta plus»):** andan por curl las **fichas ATI del Observatorio de Turismo**
en `https://cdn2.buenosaires.gob.ar/turismo/ATI-<Provincia>-Feb2026.pdf` (BuenosAires, Cordoba, Neuquen, SantaFe,
Mendoza, Tucuman, RioNegro, Salta): traen los «barrios más visitados» por turistas de cada provincia (red Personal).
Siguen fallando por curl **turismo.buenosaires.gob.ar** (connection reset) y **data.buenosaires.gob.ar** (páginas
de datasets). WebFetch sí bajó un PDF de turismo.buenosaires.gob.ar (quedó guardado como binario y se leyó con
pdftotext). Los CSV del CDN (`cdn.buenosaires.gob.ar/datosabiertos/...`) traen la fecha en el encabezado
`Last-Modified` (`curl -I`). Ojo con iProfesional: muestra la fecha del día en notas viejas (por ejemplo, una de
2021 aparece con fecha 2026). Hay que confirmar la fecha real dentro de la nota.

**Actualización 2026-12-11 («rotación por barrio»):** no hay **ventas, reservas ni escrituras por barrio** en fuentes
públicas (Colegio de Escribanos y Estadística Ciudad: solo total CABA). Para **oferta por barrio**: Mudafy, informe
mensual en PDF (`mudafy.com.ar/prensa/precio-m2-caba-<mes>-<año>.pdf`, cantidad de deptos publicados por barrio, CC BY
4.0, se baja por curl) y Estadística Ciudad (mapa por rangos). **Demanda por aviso:** Roomix (solo vía notas; sus
informes mensuales en roomix.ai/roomix-index/informes traen precios, no búsquedas). Falló: blog de Mercado Libre
(403 con WebFetch). El texto del Informe M² Real de UCEMA (PDF de Illustrator) no trae datos por barrio.

## ⭐ Precio de CIERRE (lo que de verdad se paga) — la mejor fuente es gratis
- **Índice M² Real** (RE/MAX Argentina + UCEMA + Reporte Inmobiliario): mensual y público. Precio efectivo de cierre de
  deptos de 1 a 3 ambientes en CABA y brecha con el precio publicado. Clave para vendedores («cuánto se negocia»)
  y compradores. Buscar «Índice M2 Real» + mes.
- **Colegio de Escribanos CABA**: escrituras realmente firmadas (cantidad, monto, hipotecas).
- Blog de deinmobiliarios.com: resúmenes de precios de cierre por semestre (ej. 1.er semestre 2026).
- Ojo: muchas notas de «precios de cierre» son de inmobiliarias o tasadoras con interés comercial; usar el índice
  original cuando se pueda.

## Datos de mercado (precios, m², tendencia)
| Fuente | Qué trae | Frecuencia | Acceso |
|---|---|---|---|
| Zonaprop – Index / informes de precios | m² publicado por barrio, usado vs. a estrenar, rentabilidad | mensual | vía notas de medios (búsqueda) |
| Instituto de Estadística de la Ciudad (estadisticaciudad.gob.ar) | precios de oferta por barrio/comuna, informes trimestrales | trimestral | búsqueda (PDF) |
| Colegio de Escribanos CABA | cantidad de escrituras, hipotecas, monto promedio | mensual | búsqueda |
| Reporte Inmobiliario | precios, costos de construcción, lotes | mensual | búsqueda |
| UCEMA / Relevamientos de cierre | precio de cierre vs. publicación, margen de negociación | variable | búsqueda |
| Cámara Argentina de la Construcción / Índice CAC | costo de construir (clave para lotes) | mensual | búsqueda |
| Código Urbanístico CABA / Ciudad 3D | qué se puede construir en un lote (para inversores) | — | búsqueda / ciudad3d.buenosaires.gob.ar |

### Links directos (verificados por búsqueda el 2026-11-16)
- **Zonaprop Index CABA (PDF mensual, la fuente principal de m² y rentabilidad):**
  `https://www.zonaprop.com.ar/blog/wp-content/uploads/AAAA/MM/INDEX_CABA_REPORTE_AAAA-MM.pdf`
  (el PDF del mes M se sube en la carpeta del mes M+1). Último encontrado: octubre 2026
  (`.../2026/11/INDEX_CABA_REPORTE_2026-10.pdf`). Rentabilidad por barrio: https://www.zonaprop.com.ar/blog/zpindex/caba-rentabilidad/ Buscar el más nuevo antes de usar uno viejo.
- Estadística Ciudad, informes de resultados: `https://www.estadisticaciudad.gob.ar/eyc/wp-content/uploads/...`
  (ej. ir_2026_2052.pdf, ago. 2026).
- La Nación Propiedades: notas por barrio (ej. «Saavedra, Parque Avellaneda y Agronomía: los barrios donde las
  propiedades más aumentaron», jun. 2026).
- Mercado (mercado.com.ar, sección Ladrillos y proyectos): resúmenes mensuales del Zonaprop Index.

## Medios (notas de real estate)
iProfesional (Real Estate), El Cronista, La Nación (Propiedades), Clarín (Arq / Propiedades), Infobae
(Economía), El Economista, Ámbito.

## Portales (avisos)
Zonaprop, Argenprop, MercadoLibre Inmuebles, Properati.

## Fuentes elegidas por el usuario (2026-11-16) — PRIORIDAD
Instagram (se leen con capturas o links que pasa el usuario → `/material`; la lectura directa pide login):
| Cuenta | Link | Tema |
|---|---|---|
| @informe_construccion | https://www.instagram.com/informe_construccion/ | construcción, costos, obras |
| @ladrillo.info | https://www.instagram.com/ladrillo.info/ | datos de mercado en carruseles (Zonaprop). **Ficha: `cuentas/ladrillo-info.md`** |
| @minutoconstructivo | https://www.instagram.com/minutoconstructivo/ | construcción en formato corto |
| @lnpropiedades | https://www.instagram.com/lnpropiedades/ | La Nación Propiedades: mercado, barrios, precios |
| @deinmobiliarios | https://www.instagram.com/deinmobiliarios/ | contenido para el rubro inmobiliario |

Web:
| Sitio | Link | Uso |
|---|---|---|
| Reporte Inmobiliario | https://www.reporteinmobiliario.com/ | precios, costos de construcción, lotes, rentabilidad |
| Reporte Inmobiliario – nota compartida | https://www.reporteinmobiliario.com/article2512 | procesar con `/material` |
| Blog de Zonaprop | https://www.zonaprop.com.ar/blog/ | Zonaprop Index mensual y notas de mercado |
| Ámbito – Mercado inmobiliario | https://www.ambito.com/mercado-inmobiliario-a5130115 | noticias del sector |
| Informe Construcción (web de @informe_construccion) | https://www.informeconstruccion.com/ | noticias de construcción, mercado inmobiliario y arquitectura. Medio secundario: rastrear el dato hasta la fuente original (CAC, INDEC, Estadística Ciudad, Zonaprop) antes de usarlo. Agregado 2026-12-10, accesible desde la nube |
| Ladrillo.info (web de @ladrillo.info) | https://ladrillo.info/ | real estate, alquileres y proptech: datos de mercado y análisis. Medio secundario (suele citar el Zonaprop Index): rastrear la fuente original. Ficha: `cuentas/ladrillo-info.md`. Agregado 2026-12-10, accesible desde la nube |

## Instagram (otras cuentas de referencia)
| Cuenta | Por qué | Notas |
|---|---|---|
| Marcela Genta (agente en Buenos Aires) | análisis de mercado y tips para compradores y vendedores en IG y TikTok; mucha audiencia | usuario exacto a verificar |
| Sol Pardo | contenido educativo de real estate | usuario exacto a verificar |
| Santiago Magnin (YouTube / podcast) | formación para inmobiliarios: captación, ventas | referente del rubro, no del público final |
| @ataraxia.digital.ar (https://www.instagram.com/ataraxia.digital.ar/) | agencia de marketing digital (no inmobiliaria): **referente de formato, no de datos** | Hace bien: carrusel de ideas en tarjetas tipo carpeta (grilla, dos colores), propuesta de reels con miniatura vertical + una frase de qué se explicaría, y gancho del copy que contrapone lo técnico con lo emocional («no se vende el m², se vende el "quiero vivir ahí"»). Sus imágenes parecen IA/stock: no copiar. Procesado: carrusel del 26/11/2026 → `hallazgos/2026-12-10-ideas-ataraxia-digital.md` |
| (más, a completar por el usuario) | | |

## Competencia en los barrios foco — completar
| Inmobiliaria | Barrio | Web / IG | Qué hacen bien |
|---|---|---|---|
| (a completar) | | | |
