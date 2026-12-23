# Apertura 3D realista (satélite → Las Cañitas → pin → foto propia)

Todo se corre desde una misma carpeta de trabajo, donde quedan los datos bajados. Sin IA ni APIs pagas.

1. Bajar los datos (todos permiten uso comercial con crédito):
   - Satélite: escena `S2C_21HUB_20251118_0_L2A` de Sentinel-2, buscada en earth-search (`s2.json`). Crédito: «Contiene datos Copernicus Sentinel 2025 modificados».
   - Edificios con altura: `tejido.zip` de Buenos Aires Data (CC BY 2.5 AR), descomprimido en `tej/`.
   - Árboles: `arbolado-publico-lineal-2017-2018.csv` de Buenos Aires Data (CC BY 2.5 AR), como `arb.csv`.
   - Calles y parques: OpenStreetMap (ODbL), con `../apertura_datos.py`.
2. `1_satelite.py <escena>`, `2_edificios.py`, `3_escena.py`, `4_edificio559.py` (agrega el edificio de la oficina, que falta en los datos de la Ciudad; medidas estimadas de una foto).
3. Compilar: `g++ -O3 -march=native -ffast-math -o render render.cpp -lembree4 -lpthread` (requiere `libembree-dev`).
4. `cam.py "range(0,194)" c.txt`, `./render c.txt 1080 1920 28 f`, `post.py 1080 1920 "range(0,194)" f f`, `comp.py 1080 1920 f final.mp4`.
   Cada cuadro en bruto pesa 75 MB: conviene pasar `post.py` mientras se renderiza e ir borrándolos.

Antes de `comp.py`, correr `ventanal.py <foto 164728.jpg>`: separa el exterior y el interior para dar profundidad.

Qué es real y qué no: calles, volúmenes y árboles censados salen de los datos. El 559 y sus dos vecinos se modelaron a partir
de una foto, con medidas estimadas. Las ventanas del resto de los edificios, los colores de fachada, las nubes y los árboles de
parques y patios son genéricos. Las fotos aéreas de mapa.buenosaires.gob.ar no se usan: no se confirmó que admitan uso comercial.

`FACHADA=imagen.png python3 comp.py ...` cierra con la fachada en lugar de la foto de la ventana. Hoy usa una captura de
Street View: la versión resultante es solo de uso interno y no se publica. Para publicar hace falta una foto propia.

Dos escenas: `4_edificio559.py` (publicable) y `5_cuadra.py` (interna: la cuadra completa, modelada mirando capturas de Street
View; los autos son decorativos). `render` usa la interna salvo que se le pase `ESCENA=scene559.bin`.

El título del barrio (`titulo` en `comp.py`) usa Barlow Condensed Bold (licencia OFL, en `fuentes/`) y queda detrás del 559.
