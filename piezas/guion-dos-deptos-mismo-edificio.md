# Reel: «Dos deptos iguales, en el mismo edificio» — guion v3 (recorte aprobado por el usuario, 2026-12-12)

- **Público:** vendedor. **Duración:** ~55 s de voz (velocidad 1.05) + ~2 s de cierre. **Voz:** Mauricio. **Tono:** informativo, sin culpa ni miedo
  (`marca/estilo.md` → «Tono»).
- **Molde:** B con contraste (dos casos → dato que lo explica → mecanismo → qué hacemos → cierre circular).
- **A y B son un EJEMPLO ILUSTRATIVO**, no clientes ni operaciones reales (CLAUDE.md): en pantalla «Ejemplo
  ilustrativo». Los valores del ejemplo se apoyan en el cierre de un 2 amb usado en Belgrano (Índice M² Real, 2026:
  2.676 USD/m² → 50 m² ≈ USD 134.000).

| Tiempo | Voz en off | Pantalla |
|---|---|---|
| 0–7 s | Dos departamentos iguales, en el mismo edificio. Uno se vendió. El otro sigue publicado. ¿Qué los diferencia? | Edificio ilustrado, dos ventanas iguales: A ✓ «Reservado» · B «En venta» · «Ejemplo ilustrativo» desde el cuadro 0 |
| 7–19 s | El dueño de A lo publicó a ciento treinta y ocho mil dólares, cerca de lo que se paga hoy en la zona. El de B, a ciento sesenta y cinco mil: el valor que imaginaba. | A **USD 138.000** · B **USD 165.000** |
| 19–33 s | En la Ciudad, lo que se vende cierra en promedio menos de un cinco por ciento debajo del precio publicado, y se reserva en unos tres meses. El aviso promedio, en cambio, queda publicado unos ocho. | **−4,75 %** · **~3 meses** vs **~8 meses** |
| 33–38 s | Hay más oferta que nunca desde 2015, y el que compra compara. | «Oferta: récord desde 2015» · columna de stock que sube · celular con comparador |
| 38–43 s | Por eso el valor lo definen las ventas reales de la zona, no lo que uno espera. | (corte seco a TASACIÓN) «Valor = ventas reales de la zona» |
| 43–50 s | En Proyecto Dos tasamos con datos de cierre y armamos la estrategia de venta desde el primer día. | «Tasación con datos de cierre · Estrategia de venta» |
| 50–55 s | La diferencia fue el precio de salida. ¿Querés saber cuánto vale el tuyo hoy? | Vuelve el edificio A/B, los precios laten → CTA **PEDÍ TU TASACIÓN** (~2 s, con campanita) |

**Placa de fuentes (v4):** «Ejemplo ilustrativo. Cierre y brecha: Índice M² Real (RE/MAX, UCEMA, Reporte
Inmobiliario), sept. 2026 · Días hasta la reserva: estimación de operadores del mercado inmobiliario, CABA, nov. 2026 ·
Días publicado: Zipcode, oct. 2026 · Oferta: Estadística Ciudad, 2.º trim. 2026» (~~«relevamiento de operaciones en
CABA, 2026»~~: es una estimación dicha al pasar, sin metodología, y el operador no se nombra en los reels).

## Cambios v2 (2026-12-12, aprobados por el usuario)
Sale «No es un caso aislado», «y cerró apenas un poco debajo de lo que pedía», la frase de precios estables (y su
tarjeta y fuente) y «tiene toda la información a mano»; se acortan la oferta («que nunca desde 2015») y la de
Proyecto Dos. Objetivo: ~150–165 palabras, ~48–52 s de voz.

## Cambios v3 (2026-12-12, aprobados por el usuario)
- Texto: sale «Un ejemplo.»; sale «A se reservó a los tres meses. B sigue esperando una oferta.» (la escena de la
  línea de tiempo se integra al edificio: las tarjetas ya muestran A ✓ «Reservado» y B «En venta»);
  «Hoy hay más departamentos en venta que nunca desde 2015, y el que compra compara.» → «Hay más oferta que nunca
  desde 2015, y el que compra compara.»; «Por eso el valor de una propiedad no lo define lo que uno espera: lo
  definen las ventas reales de su zona.» → «Por eso el valor lo definen las ventas reales de la zona, no lo que uno
  espera.»; el final pierde «Dos departamentos iguales.». La placa de fuentes no cambia.
- Voz: Mauricio, misma configuración, velocidad 1.05 (antes 1.1). Dura ~55,6 s: a 1.05 no baja de ahí (tres tomas
  dieron 55,2–55,6 s), así que el total queda en ~57 s, arriba del objetivo de 48–52 s.
- Sonido: **sin música**; whoosh en cada cambio de bloque y campanita en el cierre (sintéticos del motor, la API
  de efectos de ElevenLabs da 401). Audio estéreo 48 kHz, −14 LUFS, pico real ≤ −1,5 dBTP.
- Pantalla (auditor): sello visible desde el cuadro 0 sin animación; barra «~8 meses» completa ~1 s más; columna de
  stock que sube en «récord desde 2015»; «Valor =» en t=0,3; sin título «Precio de salida» en la vuelta;
  MERCADO EN CABA → TASACIÓN en corte seco; en 9:16, edificio + tarjetas ~12 % más grandes y más abajo
  (subtítulos al 65 % del alto).

## Cambios v4 (2026-12-12, correcciones del auditor; el texto hablado NO cambia)
- Voz: la misma toma v3 con las pausas de más de 0,35 s acortadas a 0,3 s (`motor/pausas.py`): 25 pausas,
  −3,4 s (55,5 → 52,1 s). Whisper de nuevo sobre la voz corta; escenas, plan y efectos remapeados con los cortes.
  Total: **54,0 s** (52 s de voz + 2 s de cierre).
- Sonido: campanita una octava más grave (do5/sol5), golpe más suave, pasabajos 7 kHz y reverb corta, a −13 dB
  (antes −9); whoosh con pasabajos 9 kHz y envolvente asimétrica; sale el whoosh que quedaba pegado a la campanita.
- Pantalla: «Reservado» → «Vendido», «En venta» → «Publicado»; los dos precios ya se ven en el cuadro 0 y laten
  cuando la voz los dice; sin «En la Ciudad» en cifras (el texto del −4,75 % entra con la frase); «*Proyecto Dos*»
  sin «En»; «Valor =» en t = 0,1; corte seco de «Valor = …» a «Proyecto Dos» (no se enciman); la columna de stock
  se corre antes de que entre el celular; en 9:16 el edificio y las tarjetas suben (~94 px hasta los subtítulos).
- Fuente de los ~3 meses: «estimación de operadores del mercado inmobiliario, CABA, nov. 2026» (sin nombre).

## Cuidados
- B «sigue esperando una oferta»: no decir «especula», «se equivocó» ni «perdió plata» (tono).
- Los ~8 meses son el promedio de **todos** los avisos (incluye los que no se venden), según Zipcode; los ~3 meses
  son de **los que se venden** (relevamiento privado, dicho sin metodología): decir «en promedio» y «unos».
- ~~«Casi no se movieron en los últimos dos años»: Índice M² Real −0,4 % i.a. y precio escriturado lateral desde
  principios de 2025.~~ (frase sacada en la v2). No afirmar que los precios vayan a subir ni bajar.
- No prometer plazos: «A se reservó a los tres meses» es parte del ejemplo, no una garantía.
- Si Proyecto Dos tiene un caso real parecido (con permiso y sin datos personales), reemplaza al ejemplo y suma mucho.
