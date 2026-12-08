// Ficha + recorrido interactivo — arma la página desde los datos embebidos (#datos) que escribe recorrido.mjs.
// Con ?reel arma la "puesta en escena" del reel (fondo, cabecera, marco, cursor, cámara y placa final) y expone
// window.demo para que la grabación la recorra cuadro a cuadro.
{
  const D = JSON.parse(document.getElementById('datos').textContent);
  const REEL = new URLSearchParams(location.search).has('reel');
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  // Íconos: SVG de lucide-static que recorrido.mjs embebe al armar la página (contenido propio, no del usuario).
  const ico = n => { const s = el('span', 'ico'); s.innerHTML = (D.iconos || {})[n] || ''; return s; };
  const foto = n => `fotos/${n}.jpg`;
  const app = document.getElementById('app');
  const wa = D.contacto.wa;
  const enlace = (txt, href, cls) => { const a = el('a', cls, txt); a.href = href; if (/^https?:/.test(href)) { a.target = '_blank'; a.rel = 'noopener'; } return a; };
  const P = D.portada;

  // ---------- Navegación ----------
  const nav = el('nav', 'nav');
  const logoN = el('img'); logoN.src = 'logo.png'; logoN.alt = D.marca;
  const links = el('div', 'links');
  const secciones = [['ficha', 'Ficha'], ['recorrido', 'Recorrido'], ['oportunidad', (D.oportunidad || {}).menu || 'Destacados'], ['perfiles', (D.perfiles || {}).menu || 'Para quién'], ['zona', 'La zona'], ['contacto', 'Contacto']]
    .filter(([id]) => id === 'recorrido' || id === 'contacto' || D[id]);
  secciones.forEach(([id, t]) => links.append(enlace(t, `#${id}`)));
  nav.append(logoN, el('span', 'pastilla', `${P.operacion} · ${P.barrio}`), links, enlace('Coordinar visita', wa, 'btn btn-blanco'));

  // ---------- Portada ----------
  const hero = el('section', 'hero');
  const hf = el('div', 'hero-foto'); hf.style.setProperty('--foto', `url(${foto(P.foto)})`);
  const tx = el('div', 'hero-texto');
  const datos = el('ul', 'datos'); P.datos.forEach(d => datos.append(el('li', null, d)));
  const precio = el('div', 'precio'); precio.append(el('b', null, P.precio)); if (P.expensas) precio.append(el('span', null, P.expensas));
  const botones = el('div', 'botones');
  const empezar = enlace('Empezar el recorrido  →', '#recorrido', 'btn btn-blanco'); empezar.id = 'empezar';
  botones.append(empezar);
  if (D.ficha) botones.append(enlace('Ver la ficha', '#ficha', 'btn btn-borde'));
  tx.append(el('div', 'eyebrow', `${P.direccion} · ${P.barrio}`), el('h1', null, P.titulo), el('p', 'bajada', P.bajada), datos, precio, botones);
  hero.append(hf, tx);

  const seccion = (id, eyebrow, titulo, intro) => {
    const s = el('section', 'seccion'); s.id = id;
    s.append(el('div', 'eyebrow revela', eyebrow), el('h2', 'revela', titulo));
    if (intro) s.append(el('p', 'intro revela', intro));
    return s;
  };
  const fuente = (s, txt, corta) => { if (txt) s.append(el('p', 'fuente revela', txt)); if (corta) s.append(el('p', 'fuente-corta revela', corta)); };

  // ---------- Ficha ----------
  const partes = [hero];
  if (D.ficha) {
    const F = D.ficha;
    const s = seccion('ficha', 'Ficha', F.titulo || 'La propiedad en detalle', F.intro);
    const g = el('div', 'ficha');
    F.datos.forEach(d => { const c = el('div', 'dato revela'); const t = el('div'); t.append(el('small', null, d.etiqueta), el('b', null, d.valor)); c.append(ico(d.icono), t); g.append(c); });
    s.append(g); fuente(s, F.fuente, F.fuente_corta); partes.push(s);
  }

  // ---------- Recorrido ----------
  const PARADAS = [];
  const rec = seccion('recorrido', 'Recorrido', 'Elegí un ambiente');
  const tabs = el('div', 'tabs'); rec.append(tabs);
  const grillas = [];
  D.grupos.forEach((g, gi) => {
    const t = el('button', 'tab' + (gi ? '' : ' activa'), g.nombre); t.dataset.g = gi; tabs.append(t);
    const gr = el('div', 'grilla'); gr.hidden = gi > 0; grillas.push(gr); rec.append(gr);
    g.paradas.forEach(p => {
      const i = PARADAS.length; PARADAS.push({ ...p, grupo: g.nombre, gi });
      const b = el('button', 'tile'); b.dataset.i = i;
      const im = el('img'); im.src = foto(p.fotos[0]); im.alt = p.titulo; im.loading = REEL ? 'eager' : 'lazy';
      b.append(im, el('span', 'num', String(i + 1).padStart(2, '0')), el('span', 'nombre', p.titulo));
      b.onclick = () => abrir(i); gr.append(b);
    });
  });
  const verGrupo = gi => {
    tabs.querySelectorAll('.tab').forEach(t => t.classList.toggle('activa', +t.dataset.g === gi));
    grillas.forEach((g, k) => { g.hidden = k !== gi; });
  };
  tabs.onclick = e => { const t = e.target.closest('.tab'); if (t) verGrupo(+t.dataset.g); };
  partes.push(rec);

  // ---------- Oportunidad ----------
  if (D.oportunidad) {
    const O = D.oportunidad;
    const s = seccion('oportunidad', O.etiqueta || 'Por qué esta propiedad', O.titulo, O.intro);
    const ops = el('div', 'ops');
    O.items.forEach(it => { const c = el('article', 'op revela'); if (it.cifra) c.append(el('div', 'cifra', it.cifra)); c.append(el('h3', null, it.titulo), el('p', null, it.texto)); ops.append(c); });
    s.append(ops); fuente(s, O.fuente, O.fuente_corta); partes.push(s);
  }

  // ---------- Perfiles: para quién es ----------
  if (D.perfiles) {
    const PF = D.perfiles;
    const s = seccion('perfiles', PF.etiqueta || 'Pensado para', PF.titulo, PF.intro);
    const g = el('div', 'perfiles');
    PF.items.forEach(p => {
      const c = el('article', 'perfil revela'); c.dataset.perfil = p.id || '';
      const cab = el('div', 'perfil-cab'); cab.append(ico(p.icono || 'persona'), el('h3', null, p.titulo));
      const ul = el('ul', 'razones');
      p.razones.forEach(r => { const li = el('li'); li.append(ico('check'), el('span', null, r)); ul.append(li); });
      c.append(cab, ul);
      g.append(c);
    });
    s.append(g); fuente(s, PF.fuente, PF.fuente_corta); partes.push(s);
  }

  // ---------- Zona: mapa con los lugares (los mismos para todos los perfiles) ----------
  if (D.zona) {
    const Z = D.zona, M = D.mapa;
    const s = seccion('zona', Z.etiqueta || 'La zona', Z.titulo, Z.intro);
    // Categoría: la del ítem o la que sale de su ícono. Las categorías filtran los pines (como en los portales).
    const CAT = { subte: 'Transporte', colectivo: 'Transporte', super: 'Supermercados', compras: 'Compras', gastronomia: 'Gastronomía',
      salud: 'Salud', parque: 'Plazas y parques', estudio: 'Universidades', museo: 'Cultura y turismo' };
    const catDe = it => it.categoria || CAT[it.icono] || 'Otros';
    const cats = [...new Set(Z.items.map(catDe))];
    const pins = [];
    const fl = el('div', 'filtros revela');
    [['', 'Todo'], ...cats.map(c => [c, c])].forEach(([id, t]) => {
      const b = el('button', 'chip' + (id ? '' : ' activa')); b.dataset.cat = id;
      const ic = id && Z.items.find(it => catDe(it) === id); if (ic) b.append(ico(ic.icono || 'ubicacion'));
      b.append(el('span', null, t)); fl.append(b);
    });
    fl.onclick = e => { const b = e.target.closest('.chip'); if (b) filtrar(b.dataset.cat); };
    s.append(fl);
    if (M) {
      const caja = el('div', 'mapa revela');
      const im = el('img'); im.src = M.archivo; im.alt = `Mapa de la zona de ${Z.centro?.nombre || P.direccion}`; im.width = M.ancho; im.height = M.alto;
      caja.append(im);
      const ubicar = (e, xy) => { e.style.left = xy[0] + '%'; e.style.top = xy[1] + '%'; e.classList.toggle('izq', xy[0] < 35); e.classList.toggle('der', xy[0] > 65); e.classList.toggle('abajo', xy[1] < 35); };
      const casa = el('div', 'pin casa'); casa.title = Z.centro?.nombre || P.direccion; casa.append(ico('casa')); ubicar(casa, M.centro);
      const ar = M.alto / M.ancho;  // para medir en las mismas unidades en x y en y
      Z.items.forEach((it, k) => {
        if (!M.items[k]) return;
        let [x, y] = M.items[k];
        // Un lugar pegado a la propiedad (subte de la esquina, súper a 2 cuadras) se corre hacia afuera y una
        // línea fina lo une con su punto real, así no queda tapado por el pin de la casa.
        const dx = x - M.centro[0], dy = (y - M.centro[1]) * ar, d = Math.hypot(dx, dy), MIN = 9;
        if (d < MIN) {
          const ang = d > 0.01 ? Math.atan2(dy, dx) : -Math.PI / 2;
          x = M.centro[0] + Math.cos(ang) * MIN; y = M.centro[1] + Math.sin(ang) * MIN / ar;
          const ln = el('span', 'guia'); const [rx, ry] = M.items[k];
          const lx = x - rx, ly = (y - ry) * ar;
          ln.style.left = rx + '%'; ln.style.top = ry + '%'; ln.style.width = `calc(${Math.hypot(lx, ly)} * 1% )`;
          ln.style.transform = `rotate(${Math.atan2(ly, lx)}rad)`;
          const pt = el('span', 'punto'); pt.style.left = rx + '%'; pt.style.top = ry + '%';
          ln.dataset.k = pt.dataset.k = k; caja.append(ln, pt);
        }
        const p = el('button', 'pin'); p.dataset.k = k; p.setAttribute('aria-label', `${it.nombre}, ${it.distancia || ''}`);
        const r = el('span', 'rotulo'); r.append(el('b', null, it.nombre), el('span', null, [it.detalle, it.distancia].filter(Boolean).join(' · ')));
        p.append(ico(it.icono || 'ubicacion'), r);
        ubicar(p, [x, y]); pins[k] = p; caja.append(p);
      });
      caja.append(casa);
      caja.onclick = e => { const p = e.target.closest('.pin[data-k]'); marcar(p ? +p.dataset.k : -1); };
      const fig = el('figure', 'mapa-fig'); fig.append(caja, el('figcaption', 'atrib', 'El pin azul es la propiedad: marca la cuadra, no el edificio. ' + M.atribucion + '.'));
      s.append(fig);
    }
    // «Por qué Recoleta»: datos del barrio con fuente (no dependen de la unidad), en tarjetas debajo del mapa.
    if (Z.datos?.items?.length) {
      const b = el('div', 'datos-barrio revela');
      if (Z.datos.titulo) b.append(el('h3', 'datos-tit', Z.datos.titulo));
      const g = el('div', 'datos-grilla');
      Z.datos.items.forEach(it => {
        const c = el('article', 'dato');
        c.append(el('div', 'cifra', it.cifra), el('h4', null, it.titulo));
        if (it.texto) c.append(el('p', null, it.texto));
        if (it.fuente) c.append(el('small', null, 'Fuente: ' + it.fuente));
        g.append(c);
      });
      b.append(g); s.append(b);
    }
    function marcar(k) { pins.forEach((p, i) => p && p.classList.toggle('activo', i === k)); }
    const filtrar = c => {
      fl.querySelectorAll('.chip').forEach(b => b.classList.toggle('activa', b.dataset.cat === (c || '')));
      Z.items.forEach((it, k) => { const f = !!c && catDe(it) !== c; s.querySelectorAll(`.pin[data-k="${k}"], .guia[data-k="${k}"], .punto[data-k="${k}"]`).forEach(e => e.classList.toggle('fuera', f)); });
      marcar(-1);
    };
    fuente(s, Z.fuente, Z.fuente_corta); partes.push(s);
  }

  // ---------- Contacto ----------
  const C = D.contacto;
  const ct = el('section', 'contacto'); ct.id = 'contacto';
  const lineas = el('div', 'lineas');
  lineas.append(el('span', null, `WhatsApp ${C.whatsapp}`), enlace(C.email, `mailto:${C.email}`));
  if (C.oficina) lineas.append(el('span', null, `Oficina: ${C.oficina}`));
  const bwa = enlace('Escribinos por WhatsApp', wa, 'btn btn-blanco'); bwa.id = 'whatsapp';
  const firma = el('div', 'firma'); const lg2 = el('img'); lg2.src = 'logo.png'; lg2.alt = D.marca; firma.append(lg2);
  ct.append(el('div', 'eyebrow', 'Visitas'), ...(C.frase ? [el('p', 'script', C.frase)] : []), el('h2', null, C.titulo), el('p', null, C.bajada), bwa, lineas, firma, el('div', 'pie', `${D.marca} · ${C.matricula}`));
  partes.push(ct);

  // ---------- Tarjeta (modal) ----------
  const modal = el('div', 'modal'); const velo = el('div', 'velo'); const tar = el('div', 'tarjeta');
  const visor = el('div', 'visor'); const cont = el('span', 'contador'); const cerrarB = el('button', 'cerrar', '×');
  cerrarB.setAttribute('aria-label', 'Cerrar');
  const puntos = el('div', 'puntos');
  const info = el('div', 'info'); const eb = el('div', 'eyebrow'); const h3 = el('h3'); const pp = el('p');
  const acc = el('div', 'acciones');
  const fl = el('div', 'flechas'); const ant = el('button', 'flecha nav-ant', '‹'); const sig = el('button', 'flecha nav-sig', '›');
  ant.setAttribute('aria-label', 'Anterior'); sig.setAttribute('aria-label', 'Siguiente');
  fl.append(ant, sig); acc.append(enlace('Coordinar visita', wa, 'btn btn-blanco'), fl); info.append(eb, h3, pp, acc);
  visor.append(cont, cerrarB, puntos); tar.append(visor, info); modal.append(velo, tar);
  app.append(...partes, modal);
  if (!REEL) document.body.prepend(nav);

  let actual = -1, angulo = 0, reloj = null;
  function mostrarAngulo(k) {
    angulo = k;
    visor.querySelectorAll('img').forEach((im, j) => im.classList.toggle('activa', j === k));
    puntos.querySelectorAll('i').forEach((d, j) => d.classList.toggle('activa', j === k));
  }
  function abrir(i) {
    i = (i + PARADAS.length) % PARADAS.length; actual = i;
    const p = PARADAS[i];
    visor.querySelectorAll('img').forEach(im => im.remove()); puntos.textContent = '';
    p.fotos.forEach((f, j) => {
      const im = el('img'); im.src = foto(f); im.alt = `${p.titulo} (${j + 1})`; visor.insertBefore(im, cont);
      if (p.fotos.length > 1) { const d = el('i'); d.onclick = () => mostrarAngulo(j); puntos.append(d); }
    });
    cont.textContent = `${String(i + 1).padStart(2, '0')} / ${String(PARADAS.length).padStart(2, '0')}`;
    eb.textContent = `${p.grupo} · Parada ${String(i + 1).padStart(2, '0')}`;
    h3.textContent = p.titulo; pp.textContent = p.texto || '';
    mostrarAngulo(0); verGrupo(p.gi);
    clearInterval(reloj);
    if (p.fotos.length > 1) reloj = setInterval(() => mostrarAngulo((angulo + 1) % p.fotos.length), D.angulo_ms || 1700);
    modal.classList.add('abierto');
  }
  function cerrar() { modal.classList.remove('abierto'); clearInterval(reloj); actual = -1; }
  cerrarB.onclick = cerrar; velo.onclick = cerrar;
  ant.onclick = () => abrir(actual - 1); sig.onclick = () => abrir(actual + 1);
  document.addEventListener('keydown', e => {
    if (actual < 0) return;
    if (e.key === 'Escape') cerrar();
    if (e.key === 'ArrowRight') abrir(actual + 1);
    if (e.key === 'ArrowLeft') abrir(actual - 1);
  });

  if (!REEL) {
    // apariciones al hacer scroll + barra sólida pasada la portada
    const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('visible'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' }) : null;
    document.querySelectorAll('.revela').forEach((r, k) => { r.style.transitionDelay = `${(k % 4) * 70}ms`; io ? io.observe(r) : r.classList.add('visible'); });
    const alScroll = () => nav.classList.toggle('solida', scrollY > 40);
    addEventListener('scroll', alScroll, { passive: true }); alScroll();
  } else {
    // ---------- Modo reel ----------
    document.body.classList.add('reel', 'pre');
    const fondo = el('div'); fondo.id = 'fondo';
    const escena = el('div'); escena.id = 'escena';
    const cab = el('header', 'reel-cab');
    const lg3 = el('img'); lg3.src = 'logo.png'; lg3.alt = D.marca;
    const h2 = el('h2');
    D.reel.titulo.split('\n').forEach((l, k) => { if (k) h2.append(el('br')); const b = /^\*(.*)\*$/.exec(l); h2.append(b ? el('b', null, b[1]) : document.createTextNode(l)); });
    cab.append(lg3, h2, el('div', 'eyebrow', D.reel.bajada));
    const cur = el('div'); cur.id = 'cursor';
    cur.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M3 2l7.5 19 2.6-7.9L21 10.5z" fill="#fff" stroke="#080808" stroke-width="1.2" stroke-linejoin="round"/></svg><span class="onda"></span>';
    escena.append(cab, app, cur);
    const fin = el('div'); fin.id = 'final';
    const lgF = el('img'); lgF.src = 'logo.png'; lgF.alt = D.marca;
    const F = D.reel.final || {};
    const cta = el('div', 'cta'); cta.append(el('span', null, F.cta || 'Coordiná tu visita'), el('b', null, `WhatsApp ${C.whatsapp}`), el('span', null, C.email));
    fin.append(lgF, C.frase ? el('p', 'script', C.frase) : el('div', 'linea-a'), el('h2', null, F.titulo || `${P.direccion}\n${P.barrio}`), el('div', 'precio-f', F.precio || P.precio), cta, el('div', 'eyebrow', `${D.marca} · ${C.matricula}`));
    fin.querySelector('h2').style.whiteSpace = 'pre-line';
    document.body.append(fondo, escena, fin);
    document.querySelectorAll('.revela').forEach((r, k) => { r.style.transitionDelay = `${(k % 5) * 110}ms`; });

    window.__ev = []; // eventos para los efectos de sonido: {t, tipo}
    let t0 = 0;
    const sonido = tipo => window.__ev.push({ t: performance.now() - t0, tipo });
    const esperar = ms => new Promise(r => setTimeout(r, ms));
    const anim = (ms, paso) => new Promise(r => { const t0 = performance.now(); const f = t => { const k = Math.min(1, (t - t0) / ms); paso(k); k < 1 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); });
    const suave = k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2;
    // cámara: escala y posición actuales de #escena
    let cam = { s: 1, x: 0, y: 0 };
    const local = (sel, fx = .5, fy = .5) => {
      const r = document.querySelector(sel).getBoundingClientRect(), m = new DOMMatrix(getComputedStyle(escena).transform);
      return [(r.left + r.width * fx - m.e) / m.a, (r.top + r.height * fy - m.f) / m.a];
    };
    let cx = 300, cy = 690;
    const ponerCursor = () => { cur.style.transform = `translate(${cx}px,${cy}px)`; };
    ponerCursor();
    const correr = async guion => { t0 = performance.now(); for (const [accion, ...a] of guion) await window.demo[accion](...a); };
    window.demo = {
      correr, esperar,
      async intro(ms = 1600) { sonido('whoosh'); document.body.classList.remove('pre'); await esperar(ms); },
      async mostrar() { cur.style.opacity = 1; await esperar(350); },
      async ocultar() { cur.style.opacity = 0; await esperar(350); },
      async mover(sel, ms = 800, fx = .55, fy = .55) {
        const [x0, y0] = [cx, cy]; const [x1, y1] = local(sel, fx, fy);
        // curva suave: punto de control desplazado en perpendicular
        const dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy) || 1, k2 = Math.min(60, d * .18);
        const qx = (x0 + x1) / 2 - dy / d * k2, qy = (y0 + y1) / 2 + dx / d * k2;
        document.querySelectorAll('.foco').forEach(e => e.classList.remove('foco'));
        await anim(ms, k => { const t = suave(k), u = 1 - t; cx = u * u * x0 + 2 * u * t * qx + t * t * x1; cy = u * u * y0 + 2 * u * t * qy + t * t * y1; ponerCursor(); });
        document.querySelector(sel).classList.add('foco');
      },
      async clic(sel, accionar = true) {
        const e = document.querySelector(sel);
        cur.classList.remove('clic'); void cur.offsetWidth; cur.classList.add('clic'); sonido('clic');
        e.classList.add('presionado'); await esperar(170); e.classList.remove('presionado', 'foco');
        if (accionar && sel !== '#empezar') { e.click(); if (e.matches('.tile, .nav-sig, .nav-ant')) sonido('abrir'); }
      },
      async desplazar(sel, ms = 1200) {
        const desde = app.scrollTop, hasta = Math.min(document.querySelector(sel).offsetTop, app.scrollHeight - app.clientHeight);
        sonido('whoosh');
        await anim(ms, k => { app.scrollTop = desde + (hasta - desde) * suave(k); });
      },
      compactar(si = true) { document.body.classList.toggle('compacta', !!si); return esperar(0); },
      revelar(sel) { document.querySelectorAll(`${sel} .revela`).forEach(r => r.classList.add('visible')); return esperar(0); },
      async camara(sel, s = 1.12, ms = 1000, fy = .45) {
        const W = innerWidth, H = innerHeight;
        if (sel === 'inicio' || s === 1) cam = { s: 1, x: 0, y: 0 };
        else {
          const [lx, ly] = local(sel);
          const x = Math.min(0, Math.max(W - W * s, W / 2 - s * lx)), y = Math.min(0, Math.max(H - H * s, H * fy - s * ly));
          cam = { s, x, y };
        }
        escena.style.transitionDuration = `${ms}ms`;
        escena.style.transform = `translate(${cam.x}px, ${cam.y}px) scale(${cam.s})`;
        await esperar(ms);
      },
      async final(ms = 3200) { sonido('golpe'); fin.classList.add('visible'); await esperar(ms); },
    };
    // control de las animaciones CSS cuadro a cuadro (lo usa la grabación)
    window.__tick = dt => { for (const a of document.getAnimations()) { if (!a.__v) { a.__v = 1; a.pause(); a.currentTime = 0; } else a.currentTime += dt; } };
  }
}
