// Recorrido interactivo — arma la página desde los datos embebidos (#datos) que escribe recorrido.mjs.
// Con ?reel se muestra la cabecera del reel, el marco y el cursor que maneja la grabación (window.demo).
(() => {
  const D = JSON.parse(document.getElementById('datos').textContent);
  const REEL = new URLSearchParams(location.search).has('reel');
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const foto = n => `fotos/${n}.jpg`;
  const app = document.getElementById('app');
  const wa = D.contacto.wa;

  // ---------- Portada ----------
  const P = D.portada;
  const hero = el('section', 'hero');
  const hf = el('div', 'hero-foto'); hf.style.setProperty('--foto', `url(${foto(P.foto)})`);
  const barra = el('div', 'barra');
  const logo = el('img'); logo.src = 'logo.png'; logo.alt = D.marca;
  barra.append(logo, el('span', 'pastilla', `${P.operacion} · ${P.barrio}`));
  const tx = el('div', 'hero-texto');
  const datos = el('ul', 'datos'); P.datos.forEach(d => datos.append(el('li', null, d)));
  const precio = el('div', 'precio'); precio.append(el('b', null, P.precio)); if (P.expensas) precio.append(el('span', null, P.expensas));
  const empezar = el('a', 'btn btn-blanco', 'Empezar el recorrido'); empezar.id = 'empezar'; empezar.href = '#recorrido';
  tx.append(el('div', 'eyebrow', `${P.direccion} · ${P.barrio}`), el('h1', null, P.titulo), el('p', 'bajada', P.bajada), datos, precio, empezar);
  hero.append(hf, barra, tx);

  // ---------- Grilla de ambientes ----------
  const PARADAS = [];
  const rec = el('section', 'recorrido'); rec.id = 'recorrido';
  rec.append(el('div', 'eyebrow', 'Recorrido'), el('h2', null, 'Elegí un ambiente'));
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

  // ---------- Tarjeta (modal) ----------
  const modal = el('div', 'modal'); const velo = el('div', 'velo'); const tar = el('div', 'tarjeta');
  const visor = el('div', 'visor'); const cont = el('span', 'contador'); const cerrarB = el('button', 'cerrar', '×');
  cerrarB.setAttribute('aria-label', 'Cerrar');
  const puntos = el('div', 'puntos');
  const info = el('div', 'info'); const eb = el('div', 'eyebrow'); const h3 = el('h3'); const pp = el('p');
  const acc = el('div', 'acciones');
  const visita = el('a', 'btn btn-blanco', 'Coordinar visita'); visita.href = wa; visita.target = '_blank'; visita.rel = 'noopener';
  const fl = el('div', 'flechas'); const ant = el('button', 'flecha nav-ant', '‹'); const sig = el('button', 'flecha nav-sig', '›');
  ant.setAttribute('aria-label', 'Anterior'); sig.setAttribute('aria-label', 'Siguiente');
  fl.append(ant, sig); acc.append(visita, fl); info.append(eb, h3, pp, acc);
  visor.append(cont, cerrarB, puntos); tar.append(visor, info); modal.append(velo, tar); app.append(hero, rec, modal);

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

  // ---------- Contacto ----------
  const C = D.contacto;
  const ct = el('section', 'contacto'); ct.id = 'contacto';
  const lineas = el('div', 'lineas');
  const mail = el('a', null, C.email); mail.href = `mailto:${C.email}`;
  lineas.append(el('span', null, `WhatsApp ${C.whatsapp}`), mail);
  if (C.oficina) lineas.append(el('span', null, `Oficina: ${C.oficina}`));
  const bwa = el('a', 'btn btn-blanco', 'Escribinos por WhatsApp'); bwa.id = 'whatsapp'; bwa.href = wa; bwa.target = '_blank'; bwa.rel = 'noopener';
  const firma = el('div', 'firma'); const lg2 = el('img'); lg2.src = 'logo.png'; lg2.alt = D.marca; firma.append(lg2);
  ct.append(el('div', 'eyebrow', 'Visitas'), el('h2', null, C.titulo), el('p', null, C.bajada), bwa, lineas, firma, el('div', 'pie', `${D.marca} · ${C.matricula}`));
  app.insertBefore(ct, modal);

  // ---------- Modo reel ----------
  if (!REEL) return;
  document.body.classList.add('reel');
  const cab = el('header', 'reel-cab');
  const lg3 = el('img'); lg3.src = 'logo.png'; lg3.alt = D.marca;
  const h2 = el('h2');
  D.reel.titulo.split('\n').forEach((l, k) => { if (k) h2.append(el('br')); const b = /^\*(.*)\*$/.exec(l); h2.append(b ? el('b', null, b[1]) : document.createTextNode(l)); });
  cab.append(lg3, h2, el('div', 'eyebrow', D.reel.bajada));
  document.body.prepend(cab);
  const cur = el('div'); cur.id = 'cursor';
  cur.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M3 2l7.5 19 2.6-7.9L21 10.5z" fill="#fff" stroke="#080808" stroke-width="1.2" stroke-linejoin="round"/></svg><span class="onda"></span>';
  document.body.append(cur);
  let cx = 270, cy = 700;
  const esperar = ms => new Promise(r => setTimeout(r, ms));
  const centro = (sel, fx = .55, fy = .55) => { const r = document.querySelector(sel).getBoundingClientRect(); return [r.left + r.width * fx, r.top + r.height * fy]; };
  window.demo = {
    async mostrar() { cur.style.transitionDuration = '0s'; cur.style.transform = `translate(${cx}px,${cy}px)`; await esperar(30); cur.style.transitionDuration = '.4s'; cur.style.opacity = 1; await esperar(400); },
    async mover(sel, ms = 800, fx = .55, fy = .55) {
      [cx, cy] = centro(sel, fx, fy);
      cur.style.transitionDuration = `${ms}ms`; cur.style.transform = `translate(${cx}px,${cy}px)`;
      document.querySelectorAll('.foco').forEach(e => e.classList.remove('foco'));
      await esperar(ms);
      document.querySelector(sel).classList.add('foco');
    },
    async clic(sel) {
      const e = document.querySelector(sel);
      cur.classList.remove('clic'); void cur.offsetWidth; cur.classList.add('clic');
      e.classList.add('presionado'); await esperar(160); e.classList.remove('presionado', 'foco');
      if (sel === '#empezar') return; // el desplazamiento lo hace desplazar()
      e.click();
    },
    async desplazar(sel, ms = 1200) {
      const caja = app, desde = caja.scrollTop;
      const hasta = Math.min(document.querySelector(sel).offsetTop - 8, caja.scrollHeight - caja.clientHeight);
      const t0 = performance.now();
      await new Promise(r => { const paso = t => { const k = Math.min(1, (t - t0) / ms); const s = k < .5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
        caja.scrollTop = desde + (hasta - desde) * s; k < 1 ? requestAnimationFrame(paso) : r(); }; requestAnimationFrame(paso); });
    },
    esperar,
  };
})();
