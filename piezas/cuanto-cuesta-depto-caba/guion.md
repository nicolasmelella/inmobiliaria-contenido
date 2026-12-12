# Reel: ¿Cuánto necesitás para comprar un depto en CABA? — guion v2 (borrador)

- **Público:** comprador (secundario: vendedor e inversor). **Duración:** ~40 s. **Voz:** Mauricio.
- **Molde:** B (paradoja + 2 razones + giro), según `plantillas/estructura-analisis.md`.
- **Fuente única:** Zonaprop Index CABA, nov. 2026 (precios **publicados**), vía Informe Construcción 09/12/2026.
  Datos en `investigacion/datos/mercado.csv`; hallazgo en `investigacion/hallazgos/2026-12-11-cuanto-cuesta-un-depto-caba.md`.
- **Imágenes:** escenas animadas (`motor/escenas/`) y fotos propias de `mis-imagenes/`. **Ninguna propiedad real** como
  ejemplo de precio.

| Tiempo | Bloque | Voz en off | Pantalla | Escena |
|---|---|---|---|---|
| 0–3 s | **Gancho con contradicción** | En Buenos Aires, el departamento más chico es el que más caro paga cada metro. | «El depto **más chico** paga **más caro** cada m²» | `pregunta` |
| 3–10 s | **Lo que está en juego** | Un monoambiente promedio se publica a ciento once mil dólares: dos mil seiscientos cincuenta y cinco el metro. Un tres ambientes, a ciento ochenta y un mil: dos mil cuatrocientos setenta y tres. | Mono 40 m² · USD 111.000 · **2.655/m²** ↔ 3 amb 70 m² · USD 181.000 · **2.473/m²** | `comparar` |
| 10–13 s | **Pregunta central + cantidad** | Entonces, ¿cuánto necesitás para comprar en la Ciudad? Depende de dos cosas. | «¿Cuánto necesitás?» · «2 cosas» | `pregunta` |
| 13–19 s | **Razón 1/2: ambientes** | Una: los ambientes. Un dos ambientes promedio ronda los ciento treinta y dos mil. | 1/2 · Mono 111 mil · **2 amb 132 mil** · 3 amb 181 mil (USD) | `numero` |
| 19–27 s | **Razón 2/2: barrio** (número fabricado) | Dos: el barrio. El promedio de la Ciudad es dos mil quinientos dólares el metro. En Palermo y Núñez, unos tres mil quinientos: casi un cuarenta por ciento más. | 2/2 · Mapa con el corredor norte resaltado: CABA **2.501** · Corredor Norte 3.232 · Palermo **3.495** · Núñez **3.447** USD/m² · «+40 %» | `mapa` |
| 27–34 s | **Giro** | Pero ojo: todo esto es precio publicado. Uno de cada cuatro deptos ya bajó su precio en los últimos seis meses. | «**1 de cada 4** bajó su precio» · «−5,8 % promedio» | `numero` |
| 34–40 s | **Cierre circular + CTA** | Más chico no siempre es más barato, y publicado no es pagado. Antes de ofertar, preguntanos cuánto vale de verdad. | «Más chico ≠ más barato · Publicado ≠ pagado» → CTA **Ver propiedades** | cierre de marca |

**Nota en pantalla (cierre):** «Fuente: Zonaprop Index CABA, nov. 2026. Precios publicados de departamentos.»

## Decisiones y cuidados
- **No dividir** los totales por los m² cubiertos en pantalla: la unidad media de Zonaprop incluye balcón y la cuenta
  no da exacta (ver el hallazgo). Se muestran el total y el m² tal como los publica Zonaprop.
- «Casi un 40 % más» = Palermo 3.495 / 2.501 = +39,7 %; Núñez 3.447 / 2.501 = +37,8 %. Se usan barrios foco
  (`marca/estilo.md`); v1 comparaba Puerto Madero con Lugano y se cambió porque ninguno es barrio foco.
- Belgrano, Recoleta, Colegiales, etc. no tienen valor propio legible en el Index de noviembre (solo aparecen en el
  ranking sin cifra): no inventarlos. Para el resto del norte se usa el Corredor Norte (3.232).
- Los promedios por barrio son de **todos** los deptos del barrio, no de un 2 ambientes: no combinarlos con la unidad
  media («un 2 ambientes en Palermo cuesta…» sería una cuenta nuestra sin fuente).
- **No explicamos por qué** el mono es más caro por m²: no hay fuente. Si se quiere sumar, es razonamiento nuestro y
  va con matiz («en parte porque cocina y baño se pagan igual»): pedir OK antes.
- Nada de promesas: no decir «es buen momento para comprar» ni hablar de renta en este reel.

## Alternativas de gancho (para elegir)
1. **(elegido)** «En Buenos Aires, el departamento más chico es el que más caro paga cada metro.»
2. «En Palermo, el metro cuesta casi un 40 % más que el promedio de la Ciudad.»
3. «Uno de cada cuatro deptos en venta ya bajó su precio. ¿Cuánto cuesta de verdad comprar en la Ciudad?»
