// Escenas animadas de datos: arma UNA escena (la que dice ?e=N) para un formato (?f=9x16 | 4x5) y expone
// window.pintar(t): deja la escena exactamente como se ve en el segundo t. No hay animaciones CSS ni timers:
// todo sale de t, así la grabación (escenas.mjs) es determinista cuadro a cuadro. Ver motor/escenas/LEEME.md.
(() => {
  const D = JSON.parse(document.getElementById('datos').textContent);
  const Q = new URLSearchParams(location.search);
  const F = Q.get('f') || '9x16';
  const E = D.escenas[+(Q.get('e') || 0)];
  document.body.classList.add('f' + F);

  // ---------- utilidades ----------
  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const rico = s => esc(s).replace(/\*(.+?)\*/g, '<em>$1</em>').replace(/\n/g, '<br>');
  const ico = n => `<span class="ico">${D.iconos[n] || ''}</span>`;
  const clamp = p => Math.max(0, Math.min(1, p));
  const EASE = {
    out: p => 1 - (1 - p) ** 3,
    inout: p => (p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2),
    lineal: p => p,
    pop: p => { const c = 1.6; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2; },
  };
  const COLOR = { celeste: '#3DAAD2', azul: '#27529E', naranja: '#E89064', violeta: '#7664CA', arena: '#DDC5A2', blanco: '#FFFFFF' };
  const color = c => COLOR[c] || c || COLOR.celeste;
  const num = (v, dec = 0) => v.toLocaleString('es-AR', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  const decimales = v => (String(v).split('.')[1] || '').length;

  const tweens = [];
  const tw = (t0, dur, fn, e = 'out') => tweens.push({ t0, dur: Math.max(dur, 1e-3), fn, e });
  const cada = fn => tweens.push({ cada: fn });  // se llama en cada cuadro con t
  const entra = (el, t0, { dur = .55, dy = 14, escala = 1, e = 'out' } = {}) => {
    if (!el) return;
    tw(t0, dur, p => { el.style.opacity = Math.min(1, p * 1.4); el.style.transform = `translateY(${(1 - p) * dy}px) scale(${escala + (1 - escala) * p})`; }, e);
  };
  // cuenta de "desde" a "hasta"; "paso" redondea los valores intermedios (p. ej. 100 -> 3.700, 3.800, 3.900)
  const contar = (el, t0, dur, hasta, { desde = 0, dec, pre = '', suf = '', paso } = {}) => {
    const d = dec ?? decimales(hasta);
    const q = paso || 10 ** -d;
    tw(t0, dur, p => { el.innerHTML = pre + num(p >= 1 ? hasta : Math.round((desde + (hasta - desde) * p) / q) * q, d) + suf; });
  };

  // ---------- escenario ----------
  const raiz = document.getElementById('escenario');
  raiz.innerHTML = `<div id="brillo"><i class="b1"></i><i class="b2"></i></div>
    <header class="cab"><img src="logo.png" alt="">${E.etiqueta ?? D.etiqueta ? `<span class="eyebrow">${esc(E.etiqueta ?? D.etiqueta)}</span>` : ''}</header>
    ${E.sello ? `<div class="sello">${rico(E.sello.texto || E.sello)}</div>` : ''}
    <section class="contenido${E.sello ? ' con-sello' : ''}"></section>
    ${E.nota ? `<div class="nota">${rico(E.nota)}</div>` : ''}`;
  const C = raiz.querySelector('.contenido');
  if (E.zona?.[F]) {  // zona de contenido propia de esta escena: {"9x16": {"c0": "11.5%", "c1": "60.5%"}}
    for (const [k, v] of Object.entries(E.zona[F])) document.body.style.setProperty('--' + k, v);
  }
  const b1 = raiz.querySelector('.b1'), b2 = raiz.querySelector('.b2');
  cada(t => {  // el brillo deriva con el tiempo del VIDEO (continuo entre escenas)
    const T = (E.inicio || 0) + t;
    b1.style.transform = `translateX(${Math.sin(T / 4.5) * 8}%)`;
    b2.style.transform = `translateX(${-Math.sin(T / 5.7) * 8}%)`;
  });
  entra(raiz.querySelector('.eyebrow'), E.t_etiqueta ?? 0, { dur: .4, dy: 6 });
  entra(raiz.querySelector('.nota'), E.t_nota ?? .3, { dur: .5, dy: 4 });
  entra(raiz.querySelector('.sello'), E.sello?.t ?? -1, { dur: .45, dy: 6, escala: .9 });
  if (E.sin_logo) raiz.querySelector('.cab img').style.visibility = 'hidden';

  // fila/grilla de íconos que cambian de A a B ("casa" -> "edificio")
  function iconos(cfg, t0) {
    const n = cfg.total, dest = cfg.destacados;
    const cols = (typeof cfg.columnas === 'object' ? cfg.columnas?.[F] : cfg.columnas) || Math.min(n, 10);  // número o {"9x16": 10, "4x5": 5}
    const el = document.createElement('div');
    el.className = 'iconos';
    el.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
    if (cfg.ancho) el.style.width = cfg.ancho;
    for (let i = 0; i < n; i++) el.insertAdjacentHTML('beforeend', `<div class="slot"><span class="ico a">${D.iconos[cfg.de || 'casa'] || ''}</span><span class="ico b">${D.iconos[cfg.a || 'edificio'] || ''}</span></div>`);
    const slots = [...el.children];
    slots.forEach((s, i) => {
      const a = s.querySelector('.a'), b = s.querySelector('.b');
      b.style.opacity = 0;
      entra(s, t0 + i * (cfg.paso ?? .04), { dur: .35, dy: 8 });
      if (i < dest) {
        const tm = (cfg.t_cambio ?? t0 + 1) + i * (cfg.paso_cambio ?? .1);
        tw(tm, .45, p => { a.style.opacity = 1 - p; b.style.opacity = p; b.style.transform = `scale(${.55 + .45 * p})`; }, 'pop');
      }
    });
    return el;
  }

  // ---------- tipos de escena ----------
  const TIPOS = {};

  TIPOS.numero = () => {
    C.innerHTML = `<div class="numero"><div class="grande"><span class="n">${esc(E.numero)}</span><span class="de">${rico(E.de || '')}</span></div>
      <div class="texto">${rico(E.texto || '')}</div></div>`;
    const n = C.querySelector('.n');
    tw(0, .6, p => { n.style.transform = `scale(${1.35 - .35 * p})`; n.style.transformOrigin = '0 80%'; }, 'pop');
    entra(C.querySelector('.de'), E.t_de ?? .12, { dy: 10 });
    entra(C.querySelector('.texto'), E.t_texto ?? .35);
    if (E.iconos) C.querySelector('.numero').append(iconos(E.iconos, E.iconos.t ?? .6));
  };

  // Mapa de la Ciudad (motor/mapa_ciudad.py): barrios pintados por grupo, cámara, rótulos, barras o un dato.
  TIPOS.mapa = () => {
    const M = D.mapa;
    if (!M) throw new Error('la escena de mapa necesita el mapa de la Ciudad');
    const clave = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/\./g, '').trim();
    const barrio = n => { const b = M.barrios[clave(n)]; if (!b) throw new Error(`barrio desconocido: ${n}`); return b; };
    const conDato = !!E.dato;
    C.innerHTML = `<div class="mapa-esc${conDato ? ' con-dato' : ''}">${E.titulo ? `<div class="titulo">${rico(E.titulo)}</div>` : ''}
      <div class="cuerpo"><div class="mapa-caja"><div class="mapa-mundo"></div><div class="rotulos"></div><div class="atribucion">${esc(M.atribucion)}</div></div></div></div>`;
    entra(C.querySelector('.titulo'), 0, { dy: 8 });
    const cuerpo = C.querySelector('.cuerpo'), caja = C.querySelector('.mapa-caja'), mundo = C.querySelector('.mapa-mundo');
    const rot = C.querySelector('.rotulos');

    // capa SVG: velo fuera de la Ciudad, límites de todos los barrios y los grupos pintados
    const todos = Object.values(M.barrios);
    let svg = `<svg width="${M.ancho}" height="${M.alto}" viewBox="0 0 ${M.ancho} ${M.alto}">
      <defs><mask id="fuera"><rect width="${M.ancho}" height="${M.alto}" fill="#fff"/>${todos.map(b => `<path d="${b.d}" fill="#000"/>`).join('')}</mask></defs>
      <rect width="${M.ancho}" height="${M.alto}" fill="#050a14" opacity=".74" mask="url(#fuera)"/>
      <rect width="${M.ancho}" height="${M.alto}" fill="#0A1220" opacity=".22"/>
      ${todos.map(b => `<path d="${b.d}" fill="none" stroke="rgba(255,255,255,.30)" stroke-width="1" vector-effect="non-scaling-stroke"/>`).join('')}`;
    const pintar = [];
    (E.grupos || []).forEach((g, gi) => {
      g.barrios.forEach((n, k) => {
        svg += `<path data-g="${gi}" data-k="${k}" d="${barrio(n).d}" fill="${color(g.color)}" fill-opacity="0" stroke="${color(g.color)}" stroke-opacity="0" stroke-width="1.6" vector-effect="non-scaling-stroke"/>`;
      });
    });
    svg += '</svg>';
    mundo.style.width = M.ancho + 'px'; mundo.style.height = M.alto + 'px';
    mundo.innerHTML = `<img src="${M.archivo}" width="${M.ancho}" height="${M.alto}" alt="">` + svg;
    (E.grupos || []).forEach((g, gi) => {
      const t0 = g.t ?? 0;
      mundo.querySelectorAll(`path[data-g="${gi}"]`).forEach(p => {
        const k = +p.dataset.k;
        const tk = g.tiempos?.[k] ?? t0 + k * (g.paso ?? .09);
        tw(tk, .6, q => { p.setAttribute('fill-opacity', (g.opacidad ?? .55) * q); p.setAttribute('stroke-opacity', q); });
      });
    });

    // barras por grupo (al costado del mapa)
    let barrasEl = null;
    const grupos = (E.grupos || []).filter(g => g.barras);
    if (grupos.length) {
      barrasEl = document.createElement('div');
      barrasEl.className = 'barras';
      grupos.forEach(g => {
        const el = document.createElement('div');
        el.className = 'grupo';
        el.innerHTML = `<div class="nombre"><i style="background:${color(g.color)}"></i>${rico(g.nombre)}</div>${g.detalle ? `<div class="detalle">${rico(g.detalle)}</div>` : ''}` +
          g.barras.map(b => `<div class="fila"><div class="et">${rico(b.etiqueta)}</div><div class="pista"><div class="barra${b.tenue ? ' tenue' : ''}" style="background:${color(b.color || g.color)}"></div><div class="val"></div></div></div>`).join('');
        barrasEl.append(el);
        entra(el, g.t_nombre ?? g.t ?? 0, { dy: 10 });
      });
      cuerpo.append(barrasEl);
    }
    let datoEl = null;
    if (conDato) {
      datoEl = document.createElement('div');
      datoEl.className = 'dato';
      datoEl.innerHTML = `<div class="texto">${rico(E.dato.texto)}</div>`;
      if (E.dato.iconos) datoEl.append(iconos(E.dato.iconos, E.dato.iconos.t ?? (E.dato.t ?? 0) + .3));
      cuerpo.append(datoEl);
      entra(datoEl.querySelector('.texto'), E.dato.t ?? 0);
    }

    // tamaño de la caja del mapa (depende del formato y de lo que la acompaña)
    const cw = cuerpo.clientWidth, ch = cuerpo.clientHeight, asp = M.ancho / M.alto;
    let w, h;
    if (conDato && F === '9x16') { w = cw; h = Math.round(ch * (E.alto_mapa ?? .62)); }
    else if (conDato) { h = ch; w = Math.round(cw * .5); }
    else if (barrasEl && F === '9x16' && E.leyenda !== 'costado') {  // mapa a todo el ancho, leyenda debajo
      cuerpo.style.flexDirection = 'column';
      barrasEl.classList.add('abajo');
      const disp = ch - barrasEl.offsetHeight - 14;  // la caja toma la silueta de la Ciudad, lo más grande posible
      w = Math.min(cw, Math.round(disp * asp)); h = Math.round(w / asp);
      caja.style.alignSelf = 'center';
    }
    else {  // la caja toma la proporción de la Ciudad (sin franjas vacías)
      h = ch; w = Math.round(h * asp);
      const tope = Math.round(cw * (E.ancho_mapa ?? (F === '9x16' ? .58 : .5)));
      if (w > tope) { w = tope; h = Math.round(w / asp); }
      caja.style.alignSelf = 'center';
    }
    caja.style.width = w + 'px'; caja.style.height = h + 'px';

    // barras: el ancho de cada una es proporcional a su valor (misma escala para todas)
    if (barrasEl) {
      const max = E.escala_barras ?? Math.max(...grupos.flatMap(g => g.barras.map(b => b.valor)));
      barrasEl.querySelectorAll('.grupo').forEach((el, gi) => {
        const g = grupos[gi];
        el.querySelectorAll('.fila').forEach((f, bi) => {
          const b = g.barras[bi], barra = f.querySelector('.barra'), val = f.querySelector('.val');
          const pista = f.querySelector('.pista').clientWidth - 62;
          const tb = b.t ?? (g.t ?? 0) + .5 + bi * .3;
          const db = b.dur ?? .7;
          tw(tb, db, p => { barra.style.width = Math.max(2, pista * b.valor / max * p) + 'px'; barra.style.opacity = p ? '' : 0; });
          contar(val, tb, db, b.valor, { suf: b.unidad ?? ' %', paso: b.paso });
          tw(tb, .25, p => { val.style.opacity = p; });
        });
      });
    }

    // cámara: de un encuadre a otro (cajas de barrios en px del mapa)
    const cajaDe = lista => {
      if (!lista || lista === 'ciudad') { const bs = Object.values(M.barrios).map(b => b.caja); return [Math.min(...bs.map(b => b[0])), Math.min(...bs.map(b => b[1])), Math.max(...bs.map(b => b[2])), Math.max(...bs.map(b => b[3]))]; }
      const bs = lista.map(n => barrio(n).caja);
      return [Math.min(...bs.map(b => b[0])), Math.min(...bs.map(b => b[1])), Math.max(...bs.map(b => b[2])), Math.max(...bs.map(b => b[3]))];
    };
    const camara = (b, margen, cubrir) => {  // cubrir: llena la caja (sin bordes vacíos) aunque recorte
      const bw = b[2] - b[0], bh = b[3] - b[1];
      const s = (cubrir ? Math.max : Math.min)(w / (bw * (1 + margen)), h / (bh * (1 + margen)));
      return { s, cx: (b[0] + b[2]) / 2, cy: (b[1] + b[3]) / 2 };
    };
    const enc = E.encuadre || {};
    const A = camara(cajaDe(enc.desde), enc.margen_desde ?? .04, enc.cubrir_desde), B = camara(cajaDe(enc.hasta || enc.desde), enc.margen ?? .25);
    const rotulos = (E.rotulos || []).map((r, i) => {
      const o = typeof r === 'string' ? { barrio: r } : r;
      const el = document.createElement('div');
      el.className = 'rotulo';
      el.textContent = o.texto || o.barrio;
      rot.append(el);
      entra(el, o.t ?? .5 + i * .3, { dur: .4, dy: 6, escala: .8 });
      return { el, b: barrio(o.barrio), dx: o.dx || 0, dy: o.dy || 0 };
    });
    let cam = A;
    tw(enc.t ?? 0, enc.dur ?? 0, p => {
      const s = Math.exp(Math.log(A.s) + (Math.log(B.s) - Math.log(A.s)) * p);
      cam = { s, cx: A.cx + (B.cx - A.cx) * p, cy: A.cy + (B.cy - A.cy) * p };
    }, 'inout');
    cada(() => {
      if (E.encuadre) {  // con cámara: el mapa base siempre cubre toda la caja (sin franjas fuera de la imagen)
        const s = Math.max(cam.s, w / M.ancho, h / M.alto);
        const mx = w / (2 * s), my = h / (2 * s);
        cam = { s, cx: Math.max(mx, Math.min(M.ancho - mx, cam.cx)), cy: Math.max(my, Math.min(M.alto - my, cam.cy)) };
      }
      const tx = w / 2 - cam.cx * cam.s, ty = h / 2 - cam.cy * cam.s;
      mundo.style.transform = `translate(${tx}px, ${ty}px) scale(${cam.s})`;
      for (const r of rotulos) {  // el rótulo sigue al barrio (centrado en su centro), sin salirse de la caja
        const rw = r.el.offsetWidth, rh = r.el.offsetHeight;
        r.el.style.left = Math.max(4, Math.min(w - rw - 4, r.b.centro[0] * cam.s + tx + r.dx - rw / 2)) + 'px';
        r.el.style.top = Math.max(4, Math.min(h - rh - 14, r.b.centro[1] * cam.s + ty + r.dy - rh / 2)) + 'px';
      }
    });
    entra(caja, 0, { dur: .4, dy: 0, escala: .98 });
  };

  // Dos (o más) columnas con un valor cada una, que crecen y cuentan; arriba un título y una tarjeta opcional.
  TIPOS.comparar = () => {
    C.innerHTML = `<div class="comparar">${E.titulo ? `<div class="titulo">${rico(E.titulo)}</div>` : ''}
      ${E.tarjeta ? `<div class="tarjeta">${ico(E.tarjeta.icono || 'obra')}<div>${rico(E.tarjeta.texto)}</div></div>` : ''}
      <div class="columnas">${E.columnas.map(c => `<div class="col"><div class="valor"></div><div class="hueco"><div class="pilar" style="background:${color(c.color)}"></div></div>
        <div class="nombre">${rico(c.nombre)}</div>${c.sub ? `<div class="sub">${rico(c.sub)}</div>` : ''}</div>`).join('')}</div></div>`;
    entra(C.querySelector('.titulo'), E.t_titulo ?? 0, { dy: 10, escala: .9, e: 'pop' });
    entra(C.querySelector('.tarjeta'), E.tarjeta?.t ?? .8);
    const cols = [...C.querySelectorAll('.col')];
    const max = Math.max(...E.columnas.map(c => c.valor));
    const alto = cols[0].clientHeight - 80;
    cols.forEach((el, i) => {
      const c = E.columnas[i], pilar = el.querySelector('.pilar'), val = el.querySelector('.valor');
      const tc = c.t ?? 1.5 + i;
      entra(el.querySelector('.nombre'), c.t_nombre ?? tc - .4, { dy: 6 });
      entra(el.querySelector('.sub'), c.t_nombre ?? tc - .4, { dy: 6 });
      const hueco = el.querySelector('.hueco');  // lugar de la columna (punteado) hasta que crece
      hueco.style.height = alto * c.valor / max + 'px';
      const tn = c.t_nombre ?? tc - .4;
      cada(t => {  // estado de carga: borde punteado + brillo que recorre el lugar hasta que crece la columna
        const p = EASE.out(clamp((t - tn) / .5)), fin = 1 - clamp((t - tc) / .4);
        hueco.style.borderColor = `rgba(255,255,255,${.3 * p})`;
        const x = ((t - tn) * 70) % 160 - 30, a = .05 * p * fin, b = .16 * p * fin;
        hueco.style.background = `linear-gradient(170deg, rgba(255,255,255,${a}) ${x - 25}%, rgba(255,255,255,${b}) ${x}%, rgba(255,255,255,${a}) ${x + 25}%)`;
      });
      const dc = c.dur ?? .8;
      tw(tc, dc, p => { pilar.style.height = Math.max(3, alto * c.valor / max * p) + 'px'; pilar.style.opacity = p > 0 ? 1 : 0; });
      const suf = c.unidad ? `<small>${esc(c.unidad)}</small>` : '';
      tw(tc, .2, p => { val.style.opacity = p; });
      contar(val, tc, dc, c.valor, { pre: esc(c.prefijo || ''), suf, paso: c.paso });
    });
  };

  // Pregunta + ilustración (casa en su lote -> lo que el Código permite construir) + píldora.
  TIPOS.pregunta = () => {
    C.innerHTML = `<div class="pregunta"><div class="titulo">${rico(E.titulo)}</div><div class="ilus"></div>
      ${E.pildora ? `<div class="pildora">${rico(E.pildora.texto)}</div>` : ''}</div>`;
    entra(C.querySelector('.titulo'), 0, { dy: 12 });
    const il = C.querySelector('.ilus');
    const R = E.ilustracion || {};
    // dibujo en un lienzo de 480x220 (se ajusta abajo y centrado)
    il.innerHTML = `<svg viewBox="0 0 480 220" preserveAspectRatio="xMidYMax meet">
      <line x1="20" y1="200" x2="460" y2="200" stroke="rgba(255,255,255,.55)" stroke-width="2"/>
      <g id="lote"><path d="M150 200 L150 212 M330 200 L330 212 M150 208 L330 208" stroke="#3DAAD2" stroke-width="2" fill="none"/>
        <text x="240" y="220" text-anchor="middle" font-size="11" font-weight="600" fill="#3DAAD2" letter-spacing="1.5">${esc(R.lote || 'LOTE')}</text></g>
      <g id="envolvente"><rect id="env" x="150" y="200" width="180" height="0" fill="rgba(61,170,210,.10)" stroke="#3DAAD2" stroke-width="2" stroke-dasharray="7 6"/>
        <g id="pisos"></g></g>
      <g id="casa" fill="rgba(255,255,255,.06)" stroke="#fff" stroke-width="2.4" stroke-linejoin="round">
        <path d="M178 200 L178 148 L222 114 L266 148 L266 200 Z"/><path d="M210 200 L210 172 L234 172 L234 200"/></g>
      <text id="codigo" x="342" y="44" font-size="13" font-weight="600" fill="#fff">${(R.texto || 'lo que permite|el Código').split('|').map((l, i) => `<tspan x="342" dy="${i ? 17 : 0}">${esc(l)}</tspan>`).join('')}</text>
    </svg>`;
    const casa = il.querySelector('#casa'), env = il.querySelector('#env'), pisos = il.querySelector('#pisos'), cod = il.querySelector('#codigo'), lote = il.querySelector('#lote');
    const altoEnv = 172, nPisos = R.pisos || 8;
    for (let i = 1; i < nPisos; i++) pisos.insertAdjacentHTML('beforeend', `<line x1="150" x2="330" y1="${200 - altoEnv * i / nPisos}" y2="${200 - altoEnv * i / nPisos}" stroke="rgba(61,170,210,.35)" stroke-width="1"/>`);
    const lineas = [...pisos.children];
    const tc = R.t_casa ?? .5;
    tw(R.t_lote ?? 1.2, .5, p => { lote.style.opacity = p; });
    const te = R.t_envolvente ?? 3;
    tw(te, 1.4, p => { env.setAttribute('y', 200 - altoEnv * p); env.setAttribute('height', altoEnv * p); }, 'inout');
    lineas.forEach((l, i) => tw(te + .15 + 1.2 * (i + 1) / nPisos, .3, p => { l.style.opacity = p; }));
    tw(R.t_texto ?? te + 1.4, .5, p => { cod.style.opacity = p; });
    cada(t => {  // la casa entra y, cuando aparece lo que permite el Código, queda en segundo plano
      const p = EASE.out(clamp((t - tc) / .6)), q = EASE.out(clamp((t - te) / 1));
      casa.style.opacity = p * (1 - .45 * q); casa.style.transform = `translateY(${(1 - p) * 10}px)`;
    });
    if (E.pildora) entra(C.querySelector('.pildora'), E.pildora.t ?? te, { dy: 8, escala: .85, e: 'pop' });
  };


  // ---------- edificio con dos unidades (A y B) ----------
  // Edificio ilustrado (no es una propiedad real): pisos con dos ventanas cada uno; en el piso "piso" se encienden
  // las unidades. Debajo (9:16) o al costado (4:5), una tarjeta por unidad con estado y precio.
  TIPOS.edificio = () => {
    const B = E.edificio || {}, U = E.unidades || [];
    const pisos = B.pisos || 6, piso = B.piso ?? 3;  // piso desde abajo (1 = el de abajo)
    const x0 = 30, ancho = 160, techo = 40, suelo = 290, hp = (suelo - 40 - techo) / pisos;
    const vw = 50, vh = Math.min(26, hp * .62), gx = (ancho - 2 * vw) / 3;
    let ventanas = '';
    for (let k = 0; k < pisos; k++) {
      const y = techo + 12 + k * hp, nro = pisos - k;
      for (let c = 0; c < 2; c++) {
        const x = x0 + gx + c * (vw + gx);
        const u = nro === piso ? U[c] : null;
        ventanas += `<g class="vent${u ? ' unidad' : ''}" data-k="${k}" data-c="${c}">
          <rect x="${x}" y="${y}" width="${vw}" height="${vh}" rx="3" fill="rgba(255,255,255,.05)" stroke="rgba(255,255,255,.32)" stroke-width="1.4"/>
          ${u ? `<rect class="luz" x="${x}" y="${y}" width="${vw}" height="${vh}" rx="3" fill="${color(u.color)}" fill-opacity="0" stroke="${color(u.color)}" stroke-width="2.2" stroke-opacity="0"/>
          <text class="letra" x="${x + vw / 2}" y="${y + vh / 2 + 6}" text-anchor="middle" font-size="17" font-weight="700" fill="#fff" opacity="0">${esc(u.letra)}</text>` : ''}</g>`;
      }
    }
    const svg = `<svg viewBox="0 26 220 268" preserveAspectRatio="xMidYMid meet">
      <line x1="4" y1="${suelo}" x2="216" y2="${suelo}" stroke="rgba(255,255,255,.5)" stroke-width="2"/>
      <g class="cuerpo-edif"><rect x="${x0}" y="${techo}" width="${ancho}" height="${suelo - techo}" rx="4" fill="rgba(39,82,158,.22)" stroke="#fff" stroke-width="2.2"/>
        <rect x="${x0 - 6}" y="${techo - 8}" width="${ancho + 12}" height="10" rx="3" fill="rgba(255,255,255,.08)" stroke="#fff" stroke-width="2"/>
        <path d="M${x0 + ancho / 2 - 16} ${suelo} V${suelo - 34} H${x0 + ancho / 2 + 16} V${suelo}" fill="rgba(255,255,255,.06)" stroke="#fff" stroke-width="2"/>
        ${ventanas}</g></svg>`;
    const tarjeta = u => `<div class="unidad-t" style="--c:${color(u.color)}"><div class="cab-u"><span class="letra-u">${esc(u.letra)}</span>
        ${u.estado ? `<span class="estado${u.check ? ' ok' : ''}">${u.check ? ico('check') : ''}${rico(u.estado)}</span>` : ''}</div>
        ${u.precio != null ? `<div class="precio"></div>` : ''}${u.sub ? `<div class="sub">${rico(u.sub)}</div>` : ''}</div>`;
    C.innerHTML = `<div class="edif">${E.titulo ? `<div class="titulo">${rico(E.titulo)}</div>` : ''}
      <div class="cuerpo"><div class="ilus">${svg}</div><div class="unidades">${U.map(tarjeta).join('')}</div></div>
      ${E.texto ? `<div class="texto">${rico(E.texto.texto ?? E.texto)}</div>` : ''}</div>`;
    entra(C.querySelector('.titulo'), E.t_titulo ?? 0, { dy: 10 });
    entra(C.querySelector('.texto'), E.texto?.t ?? 0, { dy: 10 });
    const t0 = B.t ?? 0;
    entra(C.querySelector('.cuerpo-edif'), t0, { dur: .6, dy: 18 });
    C.querySelectorAll('.vent').forEach(v => {  // las ventanas aparecen de abajo hacia arriba
      const k = +v.dataset.k, c = +v.dataset.c;
      tw(t0 + .2 + (pisos - 1 - k) * .06 + c * .03, .3, p => { v.style.opacity = p; });
    });
    const tu = B.t_unidades ?? t0 + .6;
    C.querySelectorAll('.unidad').forEach((v, i) => {
      const luz = v.querySelector('.luz'), le = v.querySelector('.letra');
      tw(tu + i * .15, .5, p => { luz.setAttribute('fill-opacity', .55 * p); luz.setAttribute('stroke-opacity', p); le.setAttribute('opacity', p); }, 'out');
    });
    C.querySelectorAll('.unidad-t').forEach((el, i) => {
      const u = U[i];
      entra(el, u.t ?? tu + i * .15, { dy: 10 });
      entra(el.querySelector('.estado'), u.t_estado ?? -1, { dur: .45, dy: 4, escala: .8, e: 'pop' });
      entra(el.querySelector('.sub'), u.t_sub ?? -1, { dur: .45, dy: 4 });
      const pr = el.querySelector('.precio');
      if (pr) {
        const tp = u.t_precio ?? -1;
        tw(tp, .2, p => { pr.style.opacity = p; });
        contar(pr, tp, u.dur_precio ?? .6, u.precio, { pre: esc(u.prefijo ?? 'USD '), paso: u.paso, desde: u.desde ?? 0 });
        if (u.t_resalte != null) {  // el precio late una vez (p. ej. cuando la voz dice «precio de salida»)
          pr.style.transformOrigin = '0 60%';
          tw(u.t_resalte, .7, p => { const k = Math.sin(Math.PI * p); pr.style.transform = `scale(${1 + (u.escala_resalte ?? .14) * k})`; pr.style.color = k > .05 ? color(u.color) : ''; }, 'lineal');
        }
      }
    });
  };

  // ---------- línea de tiempo (meses) ----------
  // Una fila por caso: la barra crece hasta "hasta" (mes) y muestra su estado; sin "hasta", sigue con una flecha.
  TIPOS.linea = () => {
    const meses = E.meses || 6;
    C.innerHTML = `<div class="linea">${E.titulo ? `<div class="titulo">${rico(E.titulo)}</div>` : ''}<div class="filas">${(E.filas || []).map(f => `
      <div class="fila-l" style="--c:${color(f.color)}"><span class="letra-u">${esc(f.letra)}</span><div class="pista-l"><div class="barra-l"></div>
        <span class="punta">${ico('move-right')}</span>${f.estado ? `<span class="estado${f.estado.check ? ' ok' : ''}">${f.estado.check ? ico('check') : ''}${rico(f.estado.texto)}</span>` : ''}</div></div>`).join('')}
      <div class="fila-l eje"><span class="letra-u"></span><div class="pista-l">${Array.from({ length: meses + 1 }, (_, i) => `<span class="tick" style="left:${100 * i / meses}%"><i></i>${i}</span>`).join('')}</div></div>
      <div class="eje-t">${rico(E.eje || 'meses publicado')}</div></div></div>`;
    entra(C.querySelector('.titulo'), 0, { dy: 8 });
    entra(C.querySelector('.eje'), E.t_eje ?? 0, { dy: 6 });
    entra(C.querySelector('.eje-t'), E.t_eje ?? 0, { dy: 6 });
    C.querySelectorAll('.fila-l:not(.eje)').forEach((el, i) => {
      const f = E.filas[i], barra = el.querySelector('.barra-l'), punta = el.querySelector('.punta'), est = el.querySelector('.estado');
      const pista = el.querySelector('.pista-l').clientWidth;
      const sigue = f.hasta == null, fin = sigue ? 1 : f.hasta / meses;
      entra(el.querySelector('.letra-u'), (f.t ?? 0) - .3, { dy: 6, escala: .8, e: 'pop' });
      tw(f.t ?? 0, f.dur ?? 1, p => { barra.style.width = pista * fin * p + 'px'; punta.style.left = pista * fin * p + 'px'; }, f.easing || 'lineal');  // lineal: misma velocidad en todas las filas si dur es proporcional
      punta.style.display = sigue ? '' : 'none';
      tw(f.t ?? 0, .2, p => { punta.style.opacity = p; });
      if (est) {
        if (!sigue) est.style.left = Math.min(pista * fin + 10, pista - est.offsetWidth) + 'px';
        else est.classList.add('arriba');  // la que sigue: el estado va arriba del final de la barra
        entra(est, f.estado.t ?? (f.t ?? 0) + (f.dur ?? 1), { dur: .45, dy: 4, escala: .8, e: 'pop' });
      }
    });
  };

  // ---------- cifras: un número grande + barras horizontales comparadas ----------
  TIPOS.cifras = () => {
    const P = E.principal, Bs = E.barras || [];
    C.innerHTML = `<div class="cifras">${E.titulo ? `<div class="titulo">${rico(E.titulo)}</div>` : ''}
      ${P ? `<div class="principal"><div class="n"></div><div class="texto">${rico(P.texto || '')}</div></div>` : ''}
      <div class="barras-h">${Bs.map(b => `<div class="bh" style="--c:${color(b.color)}"><div class="et">${rico(b.nombre)}</div>
        <div class="pista-h"><div class="barra-h"></div><div class="val"></div></div></div>`).join('')}</div></div>`;
    entra(C.querySelector('.titulo'), E.t_titulo ?? 0, { dy: 8 });
    if (P) {
      const n = C.querySelector('.principal .n');
      tw(P.t ?? 0, .25, p => { n.style.opacity = p; });
      tw(P.t ?? 0, .7, p => { n.style.transform = `scale(${1.25 - .25 * p})`; }, 'pop');
      contar(n, P.t ?? 0, P.dur ?? .7, P.valor, { pre: esc(P.prefijo || ''), suf: P.unidad ? `<small>${esc(P.unidad)}</small>` : '', paso: P.paso, dec: P.dec });
      entra(C.querySelector('.principal .texto'), P.t_texto ?? (P.t ?? 0) - .3, { dy: 8 });
    }
    const max = E.max ?? Math.max(...Bs.map(b => b.valor));
    C.querySelectorAll('.bh').forEach((el, i) => {
      const b = Bs[i], barra = el.querySelector('.barra-h'), val = el.querySelector('.val');
      const pista = el.querySelector('.pista-h').clientWidth - (E.ancho_valor ?? 120);
      entra(el.querySelector('.et'), b.t_nombre ?? (b.t ?? 0) - .3, { dy: 6 });
      tw(b.t ?? 0, b.dur ?? .7, p => { barra.style.width = Math.max(2, pista * b.valor / max * p) + 'px'; barra.style.opacity = p ? 1 : 0; });
      tw(b.t ?? 0, .2, p => { val.style.opacity = p; });
      contar(val, b.t ?? 0, b.dur ?? .7, b.valor, { pre: esc(b.prefijo || ''), suf: b.unidad ? `<small>${esc(b.unidad)}</small>` : '', paso: b.paso });
    });
  };

  // ---------- tarjetas de contexto + celular con un comparador (ilustración, sin datos) ----------
  TIPOS.tarjetas = () => {
    const T = E.tarjetas || [], K = E.celular, S = E.stock;  // stock: columna esquemática que sube (sin escala ni valores)
    const filas = K ? Array.from({ length: K.filas || 3 }, (_, i) => `<div class="aviso"><span class="mini">${ico('edificio')}</span>
      <div class="lineas"><i style="width:${[78, 64, 72, 58][i % 4]}%"></i><i style="width:${[46, 52, 40, 50][i % 4]}%"></i></div>
      <span class="cmp${i < (K.marcados ?? 2) ? ' si' : ''}">${ico('check')}</span></div>`).join('') : '';
    C.innerHTML = `<div class="tarjetas-esc">${E.titulo ? `<div class="titulo">${rico(E.titulo)}</div>` : ''}<div class="lista">${T.map(x => `<div class="tarjeta">${ico(x.icono || 'edificio')}<div>${rico(x.texto)}</div></div>`).join('')}</div>
      ${K || S ? `<div class="comparador">${S ? `<div class="stock"><div class="pista-s"><div class="barra-s"></div><span class="flecha-s">${ico(S.icono || 'arrow-up')}</span></div>
        <div class="et-s">${rico(S.texto || 'Departamentos en venta')}</div></div>` : ''}${K ? `<div class="cel"><div class="isla"></div><div class="buscar">${ico('search')}<span>${rico(K.busqueda || 'Comparar')}</span></div>${filas}</div>
        ${K.texto ? `<div class="cap">${rico(K.texto)}</div>` : ''}` : ''}</div>` : ''}</div>`;
    entra(C.querySelector('.titulo'), 0, { dy: 8 });
    C.querySelectorAll('.lista .tarjeta').forEach((el, i) => entra(el, T[i].t ?? i * .8, { dy: 12 }));
    if (S) {  // la columna crece por escalones (como un stock que se acumula) y la flecha la acompaña
      const st = C.querySelector('.stock'), barra = st.querySelector('.barra-s'), fl = st.querySelector('.flecha-s');
      const t0 = S.t ?? .4, d = S.dur ?? 1.6, alto = st.querySelector('.pista-s').clientHeight, tope = S.tope ?? .9;
      entra(st, t0 - .2, { dur: .4, dy: 10 });
      entra(st.querySelector('.et-s'), S.t_texto ?? t0, { dy: 6 });
      tw(t0, d, p => {
        const q = Math.min(1, (Math.floor(p * 7) + EASE.out((p * 7) % 1)) / 7);
        barra.style.height = alto * tope * q + 'px'; fl.style.bottom = alto * tope * q + 4 + 'px';
        fl.style.opacity = p > 0 ? 1 : 0;
      }, 'lineal');
      if (K) {  // mientras no está el celular, la columna va centrada; se corre a su lugar ANTES de que entre (no se pisan)
        const cmp = C.querySelector('.comparador').getBoundingClientRect(), r = st.getBoundingClientRect();
        const dx = cmp.left + cmp.width / 2 - (r.left + r.width / 2), tm = S.t_mover ?? (K.t ?? 1) - .6;
        cada(t => { const q = 1 - EASE.inout(clamp((t - tm) / .55)); st.style.translate = `${dx * q}px 0`; st.style.scale = 1 + .22 * q; });
      }
      if (S.t_brillo != null) tw(S.t_brillo, .7, p => { const k = Math.sin(Math.PI * p); barra.style.boxShadow = `0 0 ${26 * k}px rgba(61,170,210,${.8 * k})`; }, 'lineal');
    }
    if (K) {
      const t0 = K.t ?? 1;
      entra(C.querySelector('.cel'), t0, { dy: 24, escala: .94 });
      C.querySelectorAll('.aviso').forEach((el, i) => {
        entra(el, t0 + .35 + i * .22, { dur: .4, dy: 10 });
        const c = el.querySelector('.cmp.si');
        if (c) tw(t0 + 1.1 + i * .35, .35, p => { c.style.background = `rgba(61,170,210,${p})`; c.style.color = `rgba(255,255,255,${p})`; }, 'pop');
      });
      entra(C.querySelector('.cap'), K.t_texto ?? t0 + .3, { dy: 8 });
    }
  };

  // ---------- frase: renglones grandes, ítems con ícono y logo apilado opcional ----------
  TIPOS.frase = () => {
    const L = E.logo;
    C.innerHTML = `<div class="frase${L ? ' con-logo' : ''}">${L ? `<img class="logo-g" src="logo-grande.png" alt="" style="width:${(L.ancho ?? .5) * 100}%">` : ''}
      <div class="partes">${(E.partes || []).map(x => `<div class="parte ${x.clase || ''}">${rico(x.texto)}</div>`).join('')}</div>
      ${E.items ? `<div class="items">${E.items.map(x => `<div class="item">${ico(x.icono || 'check')}<span>${rico(x.texto)}</span></div>`).join('')}</div>` : ''}</div>`;
    if (L) entra(C.querySelector('.logo-g'), L.t ?? 0, { dur: .7, dy: 10, escala: .9 });
    C.querySelectorAll('.parte').forEach((el, i) => entra(el, E.partes[i].t ?? i * .6, { dy: 14, escala: .94 }));
    C.querySelectorAll('.item').forEach((el, i) => entra(el, E.items[i].t ?? 1 + i * .6, { dy: 10 }));
  };

  if (!TIPOS[E.tipo]) throw new Error(`tipo de escena desconocido: ${E.tipo}`);
  window.listo = (async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
    TIPOS[E.tipo]();
  })();
  window.pintar = t => {
    for (const x of tweens) {
      if (x.cada) continue;
      x.fn(EASE[x.e](clamp((t - x.t0) / x.dur)));
    }
    for (const x of tweens) if (x.cada) x.cada(t);
  };
})();
