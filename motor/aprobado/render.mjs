// Motor de estáticas de Proyecto Dos Realty.
// Estilo de los carruseles APROBADOS del diseñador (portada / cajas / numerado / cierre con script).
// Uso: node motor/aprobado/render.mjs ejemplo/aprobado-educativo.json [carpeta-salida]
// Lee una pieza en JSON, arma cada slide con motor/aprobado/estilos.css y exporta PNG
// 1080x1350 (feed) o 1080x1920 (story) en salida/aprobado/<nombre>/.

import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

// playwright: local (npm i -D playwright) o global (entorno cloud)
const { chromium } = createRequire(import.meta.url)('playwright');

const RAIZ = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..');
const ICONOS = path.join(RAIZ, 'node_modules/lucide-static/icons');

const piezaPath = process.argv[2];
if (!piezaPath) { console.error('Uso: node motor/aprobado/render.mjs <pieza.json> [salida]'); process.exit(1); }
const pieza = JSON.parse(fs.readFileSync(piezaPath, 'utf8'));
const baseDir = path.dirname(path.resolve(piezaPath));
const nombre = path.basename(piezaPath, '.json');
const salida = path.resolve(process.argv[3] || path.join(RAIZ, 'salida', 'aprobado', nombre));
fs.mkdirSync(salida, { recursive: true });

// Íconos lineales (lucide). Nombre corto -> archivo.
const ALIAS = {
  casa: 'house', llave: 'key-round', documento: 'file-text', reloj: 'hourglass', tasacion: 'badge-dollar-sign',
  ubicacion: 'map-pin', dormitorio: 'bed-double', bano: 'bath', cochera: 'car', m2: 'ruler', jardin: 'trees',
  luz: 'sun', seguridad: 'shield-check', check: 'circle-check', flecha: 'arrow-right', legal: 'scale',
  banco: 'landmark', calculadora: 'calculator', edificio: 'building-2', telefono: 'phone', whatsapp: 'message-circle',
  ambientes: 'layout-grid', antiguedad: 'calendar', expensas: 'receipt', pileta: 'waves', terraza: 'sun-medium',
  balcon: 'fence', amenities: 'sparkles', estrella: 'star',
};
function icono(n) {
  if (!n) return '';
  const f = path.join(ICONOS, (ALIAS[n] || n) + '.svg');
  if (!fs.existsSync(f)) { console.warn(`  ⚠ ícono "${n}" no existe`); return ''; }
  return fs.readFileSync(f, 'utf8').replace(/<!--.*?-->/gs, '').replace(/ width="24"| height="24"/g, '')
    .replace(/stroke="currentColor"/, '').replace(/stroke-width="2"/, '');
}
// Texto: escapa HTML, **negrita**, saltos de línea con \n
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const t = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
const url = p => pathToFileURL(path.isAbsolute(p) ? p : path.join(baseDir, p)).href;
const LOGO = f => pathToFileURL(path.join(RAIZ, 'marca', f)).href;

// Gradientes del manual (para piezas sin foto)
const GRADIENTES = {
  azul: 'linear-gradient(160deg,var(--celeste),var(--azul) 60%,#0d2350)',
  'celeste-azul': 'linear-gradient(135deg,#5fd3e6,var(--celeste) 25%,var(--azul) 80%)',
  'azul-violeta': 'linear-gradient(135deg,var(--azul),#3a63c9 45%,var(--violeta) 85%,#c07ae0)',
  'violeta-celeste': 'linear-gradient(135deg,var(--violeta),#6a86e0 50%,#5fd3e6)',
  negro: 'linear-gradient(90deg,var(--negro) 0%,#2a2a2a 55%,#7a7a7a 100%)',
};
// Ítem de caja: "Palermo | USD 152.000" -> fila de tabla (valor a la derecha, en acento)
const vineta = (v, i) => v === 'ninguna' ? '' : v === 'numero' ? `<span class="nro">${i + 1}</span>` : icono(v || 'check');
const item = (txt, v, i) => {
  const [a, b] = String(txt).split(' | ');
  return b !== undefined
    ? `<li class="fila-tabla">${vineta(v, i)}<span>${t(a)}</span><span class="valor">${t(b)}</span></li>`
    : `<li>${vineta(v, i)}<span>${t(a)}</span></li>`;
};
const cajasHTML = cs => (cs || []).map(c => `<div class="caja"><div class="tag">${t(c.tag)}</div><ul>${c.items.map((x, i) => item(x, c.vineta, i)).join('')}</ul></div>`).join('');
const flecha = cls => `<div class="flecha ${cls || ''}">${icono('flecha')}</div>`;
const fondo = (s, blur, tinte) => s.foto
  ? `<div class="bg ${blur ? 'blur' : ''}" style="background-image:url('${url(s.foto)}');background-position:${s.encuadre || 'center'}"></div><div class="tinte ${tinte || ''}"></div>`
  : `<div class="bg" style="background:${GRADIENTES[s.fondo] || GRADIENTES.azul}"></div>`;
const logo = (s, f = 'logo-horizontal-blanco.png') => s.logo === false ? '' : `<img class="logo" src="${LOGO(f)}">`;
const marco = s => s.marco === false ? '' : '<div class="marco"></div>';

const LAYOUTS = {
  portada: s => `${fondo(s, false)}${marco(s)}
    <div class="bloque">
      ${s.icono ? `<div class="icono-circulo">${icono(s.icono)}</div>` : ''}
      <h1 class="sombra">${t(s.titulo)}</h1>
      ${s.bajada ? `<div class="bajada sombra">${t(s.bajada)}</div>` : ''}
      ${s.flecha === false ? '' : flecha()}
    </div>${logo(s)}`,

  cajas: s => `${fondo(s, true, 'fuerte')}
    <div class="pila">
      ${s.encabezado ? `<div class="encabezado"><div class="icono-circulo">${icono(s.encabezado.icono || 'casa')}</div><div class="pildora">${t(s.encabezado.texto)}</div></div>` : ''}
      ${cajasHTML(s.cajas)}
    </div>${s.flecha === false ? '' : flecha('abajo-der')}`,

  numerado: s => `${fondo(s, false, 'fuerte')}
    <div class="lista">
      ${s.titulo ? `<div class="cabecera sombra">${t(s.titulo)}</div>` : ''}
      ${(s.items || []).map((it, i) => `<div class="fila"><div class="cab"><div class="num sombra">${String(i + 1).padStart(2, '0')}</div><div class="barra"></div><div class="titulo sombra">${t(it.titulo)}</div></div>${it.valor ? `<div class="valor sombra">${t(it.valor)}</div>` : ''}${it.texto ? `<div class="texto sombra">${t(it.texto)}</div>` : ''}</div>`).join('')}
    </div>${s.flecha === false ? '' : flecha('abajo-der')}`,

  cierre: s => `${fondo(s, false)}
    <div class="bloque">
      ${s.firma ? `<div class="firma sombra">${t(s.firma)}</div>` : ''}
      ${s.bajada ? `<div class="bajada sombra">${t(s.bajada)}</div>` : ''}
      ${s.pregunta ? `<div class="pregunta sombra">${t(s.pregunta)}</div>` : ''}
      ${s.cta ? `<div class="cta">${t(s.cta)}</div>` : ''}
    </div>${logo(s)}`,

  propiedad: s => `${fondo(s, false, 'prop')}${marco(s)}
    <div class="bloque">
      <div class="chips">
        ${s.operacion ? `<span class="chip">${esc(s.operacion)}</span>` : ''}
        ${s.barrio ? `<span class="chip borde">${icono('ubicacion')}${esc(s.barrio)}</span>` : ''}
      </div>
      <h1 class="sombra">${t(s.titulo)}</h1>
      ${s.bajada ? `<div class="bajada sombra">${t(s.bajada)}</div>` : ''}
      ${s.datos ? `<div class="datos">${s.datos.map(d => `<span class="dato">${icono(d.icono)}${t(d.texto)}</span>`).join('')}</div>` : ''}
      ${s.precio ? `<div class="precio sombra">${t(s.precio)}${s.expensas ? `<small>+ ${esc(s.expensas)} expensas</small>` : ''}</div>` : ''}
    </div>${logo(s)}`,

  ficha: s => `${fondo(s, true, 'fuerte')}
    <div class="pila">
      ${s.encabezado ? `<div class="encabezado"><div class="icono-circulo">${icono(s.encabezado.icono || 'casa')}</div><div class="pildora">${t(s.encabezado.texto)}</div></div>` : ''}
      <div class="caja"><div class="tag">${t(s.tag || 'Ficha técnica')}</div>
        <div class="grilla">${(s.datos || []).map(d => `<span class="dato">${icono(d.icono)}<span>${t(d.texto)}</span></span>`).join('')}</div>
      </div>
      ${cajasHTML(s.cajas)}
    </div>${s.flecha === false ? '' : flecha('abajo-der')}`,

  foto: s => `${fondo(s, false, 'suave')}
    <img class="isotipo-esquina" src="${LOGO('logo-simbolo-blanco.png')}">
    ${s.pie ? `<div class="pie"><span class="chip borde">${t(s.pie)}</span></div>` : ''}
    ${s.flecha === false ? '' : flecha('abajo-der')}`,
};

const css = pathToFileURL(path.join(RAIZ, 'motor/aprobado/estilos.css')).href;
const formato = pieza.formato === 'story' ? 'story' : 'feed';
const alto = formato === 'story' ? 1920 : 1350;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: alto }, deviceScaleFactor: 1 });
const slides = pieza.slides || [];
for (const [i, s] of slides.entries()) {
  const fn = LAYOUTS[s.layout];
  if (!fn) { console.error(`Layout desconocido: ${s.layout}. Opciones: ${Object.keys(LAYOUTS).join(', ')}`); process.exit(1); }
  const fuente = s.fuente ? `<div class="fuente">${esc(s.fuente)}</div>` : '';
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="${css}"></head>
    <body><div class="slide ${formato === 'story' ? 'story' : ''} ${s.grande ? 'grande' : ''} ${(s.items || []).some(x => x.valor) ? 'con-valor' : ''} ${s.layout} ${s.layout === 'propiedad' ? 'prop' : ''} ${s.foto ? '' : 'sin-foto'}">${fn(s)}${fuente}</div></body></html>`;
  const tmp = path.join(salida, `.tmp-${i}.html`);
  fs.writeFileSync(tmp, html);
  await page.goto(pathToFileURL(tmp).href);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForLoadState('networkidle');
  const out = path.join(salida, `${nombre}-${String(i + 1).padStart(2, '0')}-${s.layout}.png`);
  await page.locator('.slide').screenshot({ path: out });
  fs.unlinkSync(tmp);
  console.log('✓', path.relative(RAIZ, out));
}
await browser.close();
