// Recorrido interactivo de una propiedad (página web) + reel 9:16 grabado navegándola.
// Uso: node motor/recorrido/recorrido.mjs <pieza.json> [carpeta-salida] [--sin-reel]
//
// 1. Fotos: corre motor/fotos.py --original sobre la selección de la pieza ("seleccion"), así salen
//    con los mismos desenfoques de privacidad que el carrusel, enteras y sin logo.
// 2. Página: <salida>/index.html (+ fotos/, fuentes/, logo.png, estilos.css, app.js). Se abre con doble clic
//    o se publica tal cual (todas las rutas son relativas).
// 3. Reel: abre la página con ?reel, la recorre con un cursor según "reel.guion" y la graba en 1080x1920
//    (reel_9x16.mp4, sin audio: la música se elige en Instagram).
// Ver motor/recorrido/LEEME.md.

import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const RAIZ = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..');
const AQUI = path.join(RAIZ, 'motor', 'recorrido');

const args = process.argv.slice(2);
const sinReel = args.includes('--sin-reel');
const [piezaPath, salidaArg] = args.filter(a => !a.startsWith('--'));
if (!piezaPath) { console.error('Uso: node motor/recorrido/recorrido.mjs <pieza.json> [salida] [--sin-reel]'); process.exit(1); }
const pieza = JSON.parse(fs.readFileSync(piezaPath, 'utf8'));
const baseDir = path.dirname(path.resolve(piezaPath));
const nombre = pieza.nombre || path.basename(piezaPath, '.json');
const salida = path.resolve(salidaArg || path.join(RAIZ, 'salida', 'recorrido', nombre));
fs.mkdirSync(salida, { recursive: true });
const marca = JSON.parse(fs.readFileSync(path.join(RAIZ, 'marca', 'marca.json'), 'utf8'));

// ---------- 1. Fotos ----------
const fotosDir = path.join(salida, 'fotos');
execFileSync('python3', [path.join(RAIZ, 'motor', 'fotos.py'), path.resolve(baseDir, pieza.seleccion), '--original', '--salida', fotosDir], { stdio: 'inherit' });
const usadas = [pieza.portada.foto, ...pieza.grupos.flatMap(g => g.paradas.flatMap(p => p.fotos))];
const faltan = usadas.filter(f => !fs.existsSync(path.join(fotosDir, f + '.jpg')));
if (faltan.length) { console.error(`✗ Estas fotos no están en la selección (${pieza.seleccion}): ${faltan.join(', ')}`); process.exit(1); }
// solo quedan las fotos que usa la página
for (const f of fs.readdirSync(fotosDir)) if (!usadas.includes(path.parse(f).name)) fs.rmSync(path.join(fotosDir, f));

// ---------- 2. Página ----------
fs.mkdirSync(path.join(salida, 'fuentes'), { recursive: true });
for (const f of ['Poppins-Regular.ttf', 'Poppins-Medium.ttf', 'Poppins-SemiBold.ttf', 'Poppins-Bold.ttf'])
  fs.copyFileSync(path.join(RAIZ, 'fuentes', f), path.join(salida, 'fuentes', f));
fs.copyFileSync(path.join(RAIZ, 'marca', 'logo-horizontal-blanco.png'), path.join(salida, 'logo.png'));
fs.copyFileSync(path.join(AQUI, 'estilos.css'), path.join(salida, 'estilos.css'));
fs.copyFileSync(path.join(AQUI, 'app.js'), path.join(salida, 'app.js'));

const c = { ...marca.contacto, ...(pieza.contacto || {}) };
const numero = c.whatsapp.replace(/\D/g, '');
const datos = {
  marca: marca.nombre,
  portada: pieza.portada,
  grupos: pieza.grupos,
  angulo_ms: pieza.angulo_ms,
  reel: pieza.reel || { titulo: '', bajada: '' },
  contacto: {
    ...c,
    titulo: c.titulo || '¿Querés conocerlo?',
    bajada: c.bajada || 'Coordinamos tu visita.',
    wa: `https://wa.me/${numero}?text=${encodeURIComponent(pieza.mensaje_whatsapp || 'Hola, quiero coordinar una visita.')}`,
  },
};
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const titulo = `${pieza.portada.titulo} · ${pieza.portada.direccion}, ${pieza.portada.barrio} · ${marca.nombre}`;
fs.writeFileSync(path.join(salida, 'index.html'), `<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(titulo)}</title>
<meta name="description" content="${esc(pieza.portada.bajada)}">
<meta name="claude:search" content="Recorrido interactivo de un departamento en venta: portada con precio y datos, grilla de ambientes numerados y una tarjeta con fotos por ambiente. Página oscura tipo tour virtual inmobiliario, con botón para coordinar visita.">
<link rel="stylesheet" href="estilos.css">
</head>
<body>
<main id="app"></main>
<script id="datos" type="application/json">${JSON.stringify(datos).replace(/</g, '\\u003c')}</script>
<script src="app.js"></script>
</body>
</html>
`);
console.log(`✓ página -> ${path.relative(RAIZ, path.join(salida, 'index.html'))}`);
if (sinReel || !pieza.reel) process.exit(0);

// ---------- 3. Reel ----------
const frames = path.join(salida, '.frames');
fs.rmSync(frames, { recursive: true, force: true }); fs.mkdirSync(frames);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 432, height: 768 }, deviceScaleFactor: 2.5 });
await page.goto(pathToFileURL(path.join(salida, 'index.html')).href + '?reel');
await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
await page.waitForTimeout(400);

const cdp = await page.context().newCDPSession(page);
const lista = [];
cdp.on('Page.screencastFrame', async f => {
  const archivo = path.join(frames, `${String(lista.length).padStart(5, '0')}.jpg`);
  fs.writeFileSync(archivo, Buffer.from(f.data, 'base64'));
  lista.push({ archivo, t: f.metadata.timestamp });
  await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
});
await page.evaluate(() => window.scrollTo(0, 0));
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1080, maxHeight: 1920, everyNthFrame: 1 });
await page.evaluate(() => document.querySelector('.hero-foto').getAnimations().forEach(a => { a.currentTime = 0; }));

// guion: ["esperar", ms] | ["mostrar"] | ["mover", selector, ms, fx?, fy?] (fx/fy: punto dentro del elemento, 0 a 1) | ["clic", selector] | ["desplazar", selector, ms]
// Selectores útiles: #empezar, .tile[data-i="N"] (N desde 0), .tab[data-g="1"], .nav-sig, .nav-ant, .cerrar, #contacto, #whatsapp
for (const [accion, ...a] of pieza.reel.guion) {
  if (accion === 'esperar') await page.waitForTimeout(a[0]);
  else await page.evaluate(([f, a]) => window.demo[f](...a), [accion, a]);
}
const fin = Date.now() / 1000;
await cdp.send('Page.stopScreencast');
await browser.close();

// frames con su duración real -> video 30 fps
const txt = lista.map((f, i) => `file '${f.archivo}'\nduration ${(((lista[i + 1]?.t ?? fin) - f.t)).toFixed(4)}`).join('\n')
  + `\nfile '${lista.at(-1).archivo}'\n`;
fs.writeFileSync(path.join(frames, 'lista.txt'), txt);
const reel = path.join(salida, 'reel_9x16.mp4');
execFileSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(frames, 'lista.txt'),
  '-vf', 'fps=30,scale=1080:1920:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19',
  '-movflags', '+faststart', reel], { stdio: 'inherit' });
fs.rmSync(frames, { recursive: true, force: true });
console.log(`✓ reel (${lista.length} cuadros) -> ${path.relative(RAIZ, reel)}`);
