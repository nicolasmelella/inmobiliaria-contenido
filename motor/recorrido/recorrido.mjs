// Ficha + recorrido interactivo de una propiedad (página web) + reel 9:16 grabado navegándola.
// Uso: node motor/recorrido/recorrido.mjs <pieza.json> [carpeta-salida] [--sin-reel]
//
// 1. Fotos: corre motor/fotos.py --original sobre la selección de la pieza ("seleccion"), así salen
//    con los mismos desenfoques de privacidad que el carrusel, enteras y sin logo.
// 2. Mapa: si la zona tiene "centro", corre motor/mapa.py (mapa base USIG en modo oscuro + posición de cada lugar).
// 3. Página: <salida>/index.html (+ fotos/, fuentes/, logo.png, estilos.css, app.js). Se abre con doble clic
//    o se publica tal cual (todas las rutas son relativas).
// 4. Reel: abre la página con ?reel, la recorre según "reel.guion" y la graba cuadro a cuadro en 1080x1920 a 60 fps
//    (reel_9x16.mp4, con efectos de sonido sutiles; la música se elige en Instagram).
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

// ---------- 2. Mapa de la zona ----------
// motor/mapa.py geocodifica (USIG) lo que falte, baja el mapa base oficial y deja mapa.jpg + mapa.json.
let mapa = null;
if (pieza.zona?.centro) {
  execFileSync('python3', [path.join(RAIZ, 'motor', 'mapa.py'), path.resolve(piezaPath), '--salida', salida], { stdio: 'inherit' });
  mapa = JSON.parse(fs.readFileSync(path.join(salida, 'mapa.json'), 'utf8'));
  Object.assign(pieza, JSON.parse(fs.readFileSync(piezaPath, 'utf8')));  // por si mapa.py guardó coordenadas nuevas
}

// ---------- 3. Página ----------
fs.mkdirSync(path.join(salida, 'fuentes'), { recursive: true });
for (const f of ['Poppins-Regular.ttf', 'Poppins-Medium.ttf', 'Poppins-SemiBold.ttf', 'Poppins-Bold.ttf', 'MrDafoe-Regular.woff2'])
  fs.copyFileSync(path.join(RAIZ, 'fuentes', f), path.join(salida, 'fuentes', f));
fs.copyFileSync(path.join(RAIZ, 'marca', 'logo-horizontal-blanco.png'), path.join(salida, 'logo.png'));
fs.copyFileSync(path.join(AQUI, 'estilos.css'), path.join(salida, 'estilos.css'));
fs.copyFileSync(path.join(AQUI, 'app.js'), path.join(salida, 'app.js'));

const c = { ...marca.contacto, ...(pieza.contacto || {}) };
const numero = c.whatsapp.replace(/\D/g, '');

// Íconos lineales (lucide-static), embebidos en la página. Nombre corto -> archivo.
const ICONOS = path.join(RAIZ, 'node_modules/lucide-static/icons');
const ALIAS = {
  m2: 'ruler', ambientes: 'layout-grid', dormitorio: 'bed-double', bano: 'bath', cochera: 'car', expensas: 'receipt',
  precio: 'circle-dollar-sign', operacion: 'key-round', amenities: 'sparkles', pileta: 'waves', balcon: 'fence',
  airbnb: 'luggage', ubicacion: 'map-pin', subte: 'train-front', colectivo: 'bus', compras: 'shopping-bag',
  salud: 'hospital', parque: 'trees', museo: 'landmark', gastronomia: 'utensils', estudio: 'graduation-cap',
  renta: 'trending-up', pareja: 'users', persona: 'user', profesional: 'briefcase', super: 'shopping-cart', casa: 'house', check: 'circle-check',
  avenida: 'route', antiguedad: 'calendar', orientacion: 'compass', luz: 'sun', piso: 'building-2', credito: 'landmark',
};
const nombresIcono = [...(pieza.ficha?.datos || []), ...(pieza.zona?.items || []), ...(pieza.perfiles?.items || [])]
  .map(d => d.icono || 'ubicacion').concat(['casa', 'check']);
const iconos = {};
for (const n of new Set(nombresIcono)) {
  const f = path.join(ICONOS, (ALIAS[n] || n) + '.svg');
  if (!fs.existsSync(f)) { console.warn(`  ⚠ ícono "${n}" no existe`); continue; }
  iconos[n] = fs.readFileSync(f, 'utf8').replace(/<!--.*?-->/gs, '').replace(/<svg[^>]*>/, t => t.replace(/\s(width|height|stroke|stroke-width|stroke-linecap|stroke-linejoin|fill)="[^"]*"/g, '')).trim();
}

const datos = {
  marca: marca.nombre,
  portada: pieza.portada,
  ficha: pieza.ficha,
  grupos: pieza.grupos,
  oportunidad: pieza.oportunidad,
  perfiles: pieza.perfiles,
  zona: pieza.zona,
  mapa,
  iconos,
  angulo_ms: pieza.angulo_ms,
  reel: pieza.reel || { titulo: '', bajada: '' },
  contacto: {
    ...c,
    titulo: c.titulo || '¿Querés conocerlo?',
    frase: c.frase ?? 'Tu próximo hogar está más cerca de lo que pensás.',
    bajada: c.bajada || 'Coordinamos tu visita.',
    wa: `https://wa.me/${numero}?text=${encodeURIComponent(pieza.mensaje_whatsapp || 'Hola, quiero coordinar una visita.')}`,
  },
};
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const titulo = `${pieza.portada.titulo} · ${pieza.portada.direccion}, ${pieza.portada.barrio} · ${marca.nombre}`;
fs.writeFileSync(path.join(salida, 'index.html'), `<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(titulo)}</title>
<meta name="claude:search" content="Ficha web de un departamento en venta, oscura y elegante: portada con precio, ficha técnica, recorrido por ambientes con fotos, destacados de la propiedad, para qué tipo de comprador es y mapa de la zona con lo que hay cerca. Tipo tour virtual inmobiliario con botón para coordinar visita.">
<meta name="description" content="${esc(pieza.portada.bajada)}">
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

// ---------- 4. Reel ----------
// Grabación determinística cuadro a cuadro: el reloj de la página (timers, requestAnimationFrame) y las
// animaciones CSS avanzan exactamente 1/FPS por cuadro, así el video sale fluido aunque la máquina sea lenta.
const FPS = pieza.reel.fps || 60, DT = 1000 / FPS;
const frames = path.join(salida, '.frames');
fs.rmSync(frames, { recursive: true, force: true }); fs.mkdirSync(frames);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 432, height: 768 }, deviceScaleFactor: 2.5 });
await page.clock.install({ time: 0 });
await page.clock.pauseAt(1000); // el reloj solo avanza cuando lo mueve la grabación
await page.goto(pathToFileURL(path.join(salida, 'index.html')).href + '?reel');
await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
const cdp = await page.context().newCDPSession(page);
// guion: ver motor/recorrido/LEEME.md
await page.evaluate(g => { window.__fin = false; window.demo.correr(g).then(() => { window.__fin = true; }, e => { window.__fin = 'ERROR ' + e; }); }, pieza.reel.guion);
let n = 0;
for (;;) {
  await page.clock.runFor(DT);
  const fin = await page.evaluate(dt => { window.__tick(dt); return window.__fin; }, DT);
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92 });
  fs.writeFileSync(path.join(frames, `${String(n++).padStart(5, '0')}.jpg`), Buffer.from(data, 'base64'));
  if (typeof fin === 'string') throw new Error(fin);
  if (fin) break;
  if (n > FPS * 120) throw new Error('el guion no terminó en 2 minutos');
  if (n % (FPS * 5) === 0) process.stdout.write(`  ${n / FPS} s\r`);
}
const eventos = await page.evaluate(() => window.__ev);
console.log(`  eventos de sonido: ${eventos.map(e => `${e.tipo}@${(e.t / 1000).toFixed(1)}`).join(' ')}`);
await browser.close();
const dur = n / FPS;

// Efectos de sonido sutiles (generados, sin licencia de por medio): clic, apertura y barrido.
const reel = path.join(salida, 'reel_9x16.mp4');
const args2 = ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(frames, '%05d.jpg')];
const SFX = {
  clic: 'aevalsrc=0.28*exp(-t*55)*sin(2*PI*1650*t)+0.2*exp(-t*35)*sin(2*PI*420*t):d=0.12:s=48000',
  abrir: 'aevalsrc=0.22*exp(-t*9)*sin(2*PI*(520+380*t)*t):d=0.45:s=48000',
  golpe: 'aevalsrc=0.5*exp(-t*7)*sin(2*PI*110*t)+0.25*exp(-t*5)*sin(2*PI*220*t):d=0.9:s=48000',
  whoosh: 'anoisesrc=d=0.7:c=pink:a=0.6:r=48000,highpass=f=250,lowpass=f=2600,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.4,volume=0.75',
};
const usar = pieza.reel.sonido !== false ? eventos.filter(e => SFX[e.tipo] && e.t / 1000 < dur) : [];
usar.forEach(e => args2.push('-f', 'lavfi', '-i', SFX[e.tipo]));
const filtros = usar.map((e, k) => `[${k + 1}:a]adelay=${Math.round(e.t)}:all=1[s${k}]`);
if (usar.length) {
  filtros.push(`${usar.map((_, k) => `[s${k}]`).join('')}amix=inputs=${usar.length}:normalize=0:duration=longest,apad,atrim=0:${dur.toFixed(3)},volume=0.8[a]`);
  args2.push('-filter_complex', filtros.join(';'), '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '160k');
}
args2.push('-vf', 'scale=1080:1920:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
  '-r', String(FPS), '-movflags', '+faststart', reel);
execFileSync('ffmpeg', args2, { stdio: 'inherit' });
fs.rmSync(frames, { recursive: true, force: true });
console.log(`✓ reel (${n} cuadros, ${dur.toFixed(1)} s, ${FPS} fps, ${usar.length} efectos) -> ${path.relative(RAIZ, reel)}`);
