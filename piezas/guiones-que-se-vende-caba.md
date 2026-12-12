# Guiones: «Qué se vende de verdad en CABA» (2026-12-11, borrador para elegir)

Base: tamaños vendidos (mediana 58 m², promedio 87, moda 33, rango 40–60, 69 % entre 20–80 m², 78,9 % < 100 m²) —
dato privado de un relevamiento de operaciones (deinmobiliarios, video ~nov. 2026; NO se nombra en la pieza: placa
«relevamiento de operaciones en CABA, 2026»). Precio de cierre por ambientes: **Índice M² Real** (RE/MAX, UCEMA,
Reporte Inmobiliario), sept. 2026: 1 amb 2.211 · 2 amb 2.118 · 3 amb 2.038 USD/m² (público, sí se nombra).
Todo en `investigacion/datos/mercado.csv`.

## Revisión del guion que trajo el usuario (60 s, «33 m²»)
Lo bueno: gancho con contradicción, define «mediana» con un ejemplo, imágenes claras (balanza, barras).
A corregir:
1. **«Cuanto más chico, más caro el metro» no cierra con esos números**: 1 amb 2.304 · 2 amb 2.130 · 3 amb 2.153
   (el 3 amb es más caro que el 2). Con el Índice M² Real (público) sí baja parejo: 2.211 · 2.118 · 2.038.
2. **«El depto que más se vende tiene 33 m²»**: 33 es la moda (el tamaño que más se repite), un dato frágil. Más
   sólido: «la mitad de lo que se vende tiene menos de 58 m²».
3. **Nombra a deinmobiliarios en el caption**: se acordó no hacerlo.
4. **Le habla a vendedor y comprador a la vez**: queda tibio (mismo problema que la opción 2).
5. **«Si vendés chico, estás en el segmento con más demanda»**: que se vendan más no prueba más demanda (también hay
   más oferta de ese tamaño). Es lectura: con matiz.
6. **CTA «Escribime VALOR por DM»** en primera persona: no es un CTA de marca (`marca/estilo.md`). Vendedor → PEDÍ TU TASACIÓN.
7. **60 s y sin cierre circular**: comprimir a ~40 s y volver al número del gancho.

---

## Guion A: «Si tu depto tiene menos de 80 m²…» (vendedor de depto chico/mediano · ~40 s)
| Tiempo | Voz en off | Pantalla |
|---|---|---|
| 0–3 s | Si tenés un depto de menos de ochenta metros, estás justo donde se mueve el mercado. | «< 80 m²» |
| 3–10 s | Siete de cada diez ventas en la Ciudad son de entre veinte y ochenta metros. Y el rango que más se vende va de cuarenta a sesenta. | 10 casitas, se encienden 7 · barra 40–60 resaltada |
| 10–17 s | Ojo con el promedio: dice ochenta y siete metros, pero lo inflan unas pocas propiedades grandes. La mitad de lo que se vende tiene menos de cincuenta y ocho. | balanza: promedio 87 ↔ mediana **58** |
| 17–25 s | Y el metro chico se paga más: un monoambiente cierra a 2.211 dólares el metro; un tres ambientes, a 2.038. | 3 tarjetas 1/2/3 amb · Índice M² Real |
| 25–33 s | Pero que sea lo que más se vende también quiere decir que hay muchos iguales al tuyo: el comprador tiene con qué comparar. | grilla de deptos iguales, uno se destaca |
| 33–40 s | Menos de ochenta metros: el segmento que más se vende. Que se venda el tuyo. | CTA **PEDÍ TU TASACIÓN** |

## Guion B: «Solo 2 de cada 10» (vendedor de depto grande, > 100 m² · ~40 s) ← recomendado
| Tiempo | Voz en off | Pantalla |
|---|---|---|
| 0–3 s | Solo dos de cada diez deptos que se venden en la Ciudad tienen más de cien metros. | **2 de 10** |
| 3–10 s | Casi ocho de cada diez ventas son de menos de cien. La mitad, de menos de cincuenta y ocho. | barras: 78,9 % < 100 m² · mediana 58 |
| 10–18 s | Si tu depto es grande, hay menos compradores para tu tamaño. Cada uno que entra pesa más. | embudo angosto |
| 18–26 s | Y a medida que suman ambientes, el metro baja: un monoambiente cierra a 2.211 dólares; un tres ambientes, a 2.038. | escalera descendente · Índice M² Real |
| 26–34 s | Por eso un depto grande no se tasa multiplicando el metro promedio del barrio: se tasa contra los pocos que se venden como el tuyo. | «m² del barrio × metros = ✗» |
| 34–40 s | Dos de cada diez. Para que el tuyo sea uno de esos, pedí tu tasación. | CTA **PEDÍ TU TASACIÓN** |

Por qué B: le habla a un dolor real y poco tratado (el dueño de un depto grande que no entiende por qué no se vende
al «m² del barrio»), y deja el valor en lo que hacemos nosotros: tasar con comparables de cierre.

## Cuidados comunes
- 10–18 s (A: 25–33 s) y 26–34 s (B) son **lectura nuestra**: van como explicación, no como dato.
- El precio por ambientes del Índice M² Real es de **1 a 3 ambientes usados**: no afirmar nada del metro de un 4 amb
  o de un depto de 150 m².
- Placa de fuente: «Tamaños: relevamiento de operaciones en CABA, 2026 · Precio de cierre: Índice M² Real (RE/MAX,
  UCEMA, Reporte Inmobiliario), sept. 2026».
