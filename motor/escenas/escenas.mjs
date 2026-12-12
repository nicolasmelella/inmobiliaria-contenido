// Escenas animadas de datos (motion gráfico con la marca) grabadas cuadro a cuadro, una por clip, para usarlas
// como escenas de motor/armar.py.
//
// Uso:
//   node motor/escenas/escenas.mjs <escenas.json> [--salida <carpeta>] [--formatos 9x16,4x5] [--borrador]
//                                  [--solo <id>] [--cuadros 0.5,3,6]
//
//   --borrador  mitad de resolución (540 de ancho), para revisar rápido.
//   --solo      graba solo esa escena.
//   --cuadros   en vez de grabar, saca PNG de esos segundos de cada escena (<salida>/<formato>/<id>_<t>.png).
//
// Salida: <salida>/<formato>/<id>.mp4 (1080x1920 o 1080x1350, sin audio) + <salida>/pagina/ (la página que se grabó).
// En el plan de armar.py: {"src": "escenas/{formato}/hook.mp4", "dur": 5.4} -> {formato} se reemplaza por 9x16 / 4x5.
// Cada clip dura dur + "cola" (default 0.4 s) para que el fundido de armar.py no lo congele.
// Si alguna escena es de tipo "mapa", corre motor/mapa_ciudad.py (mapa base USIG + límites de barrios del GCBA).
// Ver motor/escenas/LEEME.md.

import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const RAIZ = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..');
const AQUI = path.join(RAIZ, 'motor', 'escenas');
const par = x => Math.round(x / 2) * 2;  // h264 pide lados pares (borrador 4:5: 675 -> 676, como armar.py)
const FORMATOS = { '9x16': [1080, 1920], '4x5': [1080, 1350], '1x1': [1080, 1080] };

const args = process.argv.slice(2);
const opcion = n => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : undefined; };
const valores = new Set(['--salida', '--formatos', '--solo', '--cuadros'].map(n => opcion(n)).filter(Boolean));
const [piezaPath] = args.filter(a => !a.startsWith('--') && !valores.has(a));
if (!piezaPath) { console.error('Uso: node motor/escenas/escenas.mjs <escenas.json> [--salida dir] [--formatos 9x16,4x5] [--borrador] [--solo id] [--cuadros t1,t2]'); process.exit(1); }
const pieza = JSON.parse(fs.readFileSync(piezaPath, 'utf8'));
const nombre = pieza.nombre || path.basename(piezaPath, '.json');
const salida = path.resolve(opcion('--salida') || path.join(RAIZ, 'trabajo', nombre, 'escenas'));
const formatos = (opcion('--formatos') || (pieza.formatos || ['9x16', '4x5']).join(',')).split(',');
const borrador = args.includes('--borrador');
const cuadros = opcion('--cuadros')?.split(',').map(Number);
const FPS = pieza.fps || 30;
const marca = JSON.parse(fs.readFileSync(process.env.MOTOR_MARCA || path.join(RAIZ, 'marca', 'marca.json'), 'utf8'));

// ---------- página ----------
const pag = path.join(salida, 'pagina');
fs.mkdirSync(path.join(pag, 'fuentes'), { recursive: true });
for (const f of ['Poppins-Regular.ttf', 'Poppins-Medium.ttf', 'Poppins-SemiBold.ttf', 'Poppins-Bold.ttf']) {
  const src = path.join(RAIZ, 'fuentes', f);
  if (fs.existsSync(src)) fs.copyFileSync(src, path.join(pag, 'fuentes', f));
}
const logo = pieza.logo ? path.resolve(path.dirname(piezaPath), pieza.logo) : path.join(RAIZ, 'marca', 'logo-horizontal-blanco.png');
fs.copyFileSync(logo, path.join(pag, 'logo.png'));
// logo apilado (símbolo + nombre) para escenas de tipo "frase" con "logo": pieza.logo_grande o marca/logo.png
const logoGrande = pieza.logo_grande ? path.resolve(path.dirname(piezaPath), pieza.logo_grande) : path.join(RAIZ, 'marca', 'logo.png');
if (fs.existsSync(logoGrande)) fs.copyFileSync(logoGrande, path.join(pag, 'logo-grande.png'));
fs.copyFileSync(path.join(AQUI, 'escenas.css'), path.join(pag, 'escenas.css'));
fs.copyFileSync(path.join(AQUI, 'escenas.js'), path.join(pag, 'escenas.js'));

let mapa = null;
if (pieza.escenas.some(e => e.tipo === 'mapa')) {
  const dirMapa = path.join(salida, 'mapa');
  if (!fs.existsSync(path.join(dirMapa, 'mapa-ciudad.json')))
    execFileSync('python3', [path.join(RAIZ, 'motor', 'mapa_ciudad.py'), '--salida', dirMapa, '--zoom', String(pieza.mapa?.zoom || 14),
      ...(pieza.mapa?.barrios ? ['--barrios', pieza.mapa.barrios] : [])], { stdio: 'inherit' });
  mapa = JSON.parse(fs.readFileSync(path.join(dirMapa, 'mapa-ciudad.json'), 'utf8'));
  fs.copyFileSync(path.join(dirMapa, mapa.archivo), path.join(pag, mapa.archivo));
}

// Íconos lineales (lucide-static). Nombre corto -> archivo.
const ICONOS = path.join(RAIZ, 'node_modules/lucide-static/icons');
const ALIAS = { casa: 'house', edificio: 'building-2', obra: 'hard-hat', lote: 'land-plot', ubicacion: 'map-pin', precio: 'circle-dollar-sign', subir: 'trending-up' };
const usados = new Set(['casa', 'edificio', 'obra', 'check', 'search', 'move-right']);
for (const e of pieza.escenas) {
  for (const c of [e.iconos, e.dato?.iconos]) if (c) { usados.add(c.de || 'casa'); usados.add(c.a || 'edificio'); }
  if (e.tarjeta?.icono) usados.add(e.tarjeta.icono);
  if (e.stock) usados.add(e.stock.icono || 'arrow-up');
  for (const x of [...(e.tarjetas || []), ...(e.items || [])]) if (x.icono) usados.add(x.icono);
}
const iconos = {};
for (const n of usados) {
  const f = path.join(ICONOS, (ALIAS[n] || n) + '.svg');
  if (!fs.existsSync(f)) { console.warn(`  ⚠ ícono "${n}" no existe`); continue; }
  iconos[n] = fs.readFileSync(f, 'utf8').replace(/<!--.*?-->/gs, '').replace(/<svg[^>]*>/, t => t.replace(/\s(width|height|stroke|stroke-width|stroke-linecap|stroke-linejoin|fill)="[^"]*"/g, '')).trim();
}

// inicio de cada escena en el video (para que el brillo del fondo sea continuo entre escenas)
let acum = 0;
const escenas = pieza.escenas.map(e => { const x = { ...e, inicio: acum }; acum += e.dur; return x; });
const datos = { marca: marca.nombre, etiqueta: pieza.etiqueta, escenas, mapa, iconos };
fs.writeFileSync(path.join(pag, 'index.html'), `<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>${nombre} · escenas</title>
<link rel="stylesheet" href="escenas.css"></head>
<body><div id="escenario"></div>
<script id="datos" type="application/json">${JSON.stringify(datos).replace(/</g, '\\u003c')}</script>
<script src="escenas.js"></script></body></html>
`);

// ---------- grabación ----------
const browser = await chromium.launch();
const cola = pieza.cola ?? 0.4;
for (const f of formatos) {
  if (!FORMATOS[f]) { console.error(`Formato desconocido: ${f}`); process.exit(1); }
  const [W, H] = FORMATOS[f];
  const dsf = borrador ? 1 : 2;
  const page = await browser.newPage({ viewport: { width: W / 2, height: H / 2 }, deviceScaleFactor: dsf });
  const errores = [];
  page.on('pageerror', e => errores.push(e.message));
  const dir = path.join(salida, f);
  fs.mkdirSync(dir, { recursive: true });
  for (const [i, e] of escenas.entries()) {
    if (opcion('--solo') && e.id !== opcion('--solo')) continue;
    await page.goto(pathToFileURL(path.join(pag, 'index.html')).href + `?f=${f}&e=${i}`);
    await page.evaluate(() => window.listo);
    if (errores.length) throw new Error(`escena ${e.id}: ${errores.join(' | ')}`);
    if (cuadros) {
      for (const t of cuadros) {
        await page.evaluate(t => window.pintar(t), t);
        await page.screenshot({ path: path.join(dir, `${e.id}_${t}.png`) });
      }
      continue;
    }
    const n = Math.round((e.dur + cola) * FPS);
    const out = path.join(dir, `${e.id}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-vf', `scale=${borrador ? par(W / 2) : W}:${borrador ? par(H / 2) : H}:flags=lanczos,format=yuv420p`,
      '-c:v', 'libx264', '-preset', borrador ? 'veryfast' : 'medium', '-crf', borrador ? '26' : '16', '-r', String(FPS), out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
    const termino = new Promise((ok, mal) => ff.on('close', c => (c === 0 ? ok() : mal(new Error(`ffmpeg salió con ${c}`)))));
    const cdp = await page.context().newCDPSession(page);
    for (let k = 0; k < n; k++) {
      await page.evaluate(t => window.pintar(t), k / FPS);
      const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 94 });
      if (!ff.stdin.write(Buffer.from(data, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    await termino;
    await cdp.detach();
    if (errores.length) throw new Error(`escena ${e.id}: ${errores.join(' | ')}`);
    console.log(`  ✓ ${f} ${e.id} (${n} cuadros, ${(n / FPS).toFixed(2)} s) -> ${path.relative(RAIZ, out)}`);
  }
  await page.close();
}
await browser.close();
console.log(`OK escenas -> ${path.relative(RAIZ, salida)}`);
