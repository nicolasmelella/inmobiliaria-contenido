import json, os
P="/home/user/inmobiliaria-contenido/hyperframes/aguero-1600-prueba"
C=P+"/compositions"
for f in os.listdir(C): os.remove(os.path.join(C,f))
IMGH=2112
SIZES={"living-comedor":3231,"living":3088,"balcon":3152,"cocina":3152,"dormitorio":3206,"vestidor":3203,"toilette":3024,"pileta":3152}
def wpx(n): return SIZES[n]*IMGH/2100

COMMON_CSS = """
    #root { position: absolute; inset: 0; font-family: "Poppins", sans-serif; color: #fff; overflow: hidden; }
"""

def foto_scene(sid, img, dur, x0, x1, s0, s1, tag, texto, first=False, last_whip=True):
    shift = wpx(img)-1080
    xa, xb = -x0*shift, -x1*shift
    top = -(IMGH-1920)/2
    texto_html = texto
    v = json.dumps([
        {"id":f"{sid}-tag","type":"string","label":"Etiqueta","default":tag},
        {"id":f"{sid}-texto","type":"string","label":"Texto","default":texto.replace("<br />"," ")},
    ], ensure_ascii=False)
    entrada = "" if first else f"""
    tl.fromTo("#{sid}-cam", {{ x: {xa+380:.0f}, filter: "blur(18px)" }}, {{ x: {xa:.0f}, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, 0);
    tl.fromTo("#{sid}-cam", {{ x: {xa:.0f} }}, {{ x: {xb:.0f}, duration: {dur-0.65:.2f}, ease: "none", immediateRender: false }}, 0.4);"""
    if first:
        entrada = f"""
    tl.fromTo("#{sid}-cam", {{ x: {xa:.0f} }}, {{ x: {xb:.0f}, duration: {dur-0.25:.2f}, ease: "none" }}, 0);"""
    salida = f"""
    tl.to("#{sid}-cam", {{ x: {xb-380:.0f}, filter: "blur(18px)", duration: 0.25, ease: "power3.in" }}, {dur-0.25:.2f});
    tl.to(["#{sid}-tag", "#{sid}-texto"], {{ opacity: 0, filter: "blur(8px)", duration: 0.16, ease: "power2.in", stagger: 0.03 }}, {dur-0.3:.2f});""" if last_whip else ""
    return f"""<template>
  <style>{COMMON_CSS}
    #{sid}-foto {{ position: absolute; inset: 0; }}
    #{sid}-cam {{ position: absolute; left: 0; top: {top:.0f}px; height: {IMGH}px; width: {wpx(img):.0f}px; }}
    #{sid}-zoom {{ position: absolute; inset: 0; }}
    #{sid}-img {{ display: block; height: {IMGH}px; width: auto; }}
    #{sid}-velo {{ position: absolute; inset: 0;
      background: linear-gradient(to top, rgba(8,18,42,0.94) 0%, rgba(18,42,87,0.70) 30%, rgba(18,42,87,0) 55%),
                  linear-gradient(to bottom, rgba(8,18,42,0.55) 0%, rgba(8,18,42,0) 22%); }}
    #{sid}-tag {{ position: absolute; left: 132px; top: 975px; padding: 10px 26px; border-radius: 999px;
      background: #fff; color: #606060; font-size: 28px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; }}
    #{sid}-texto {{ position: absolute; left: 132px; top: 1050px; width: 640px; font-size: 60px; font-weight: 700;
      line-height: 1.15; letter-spacing: -0.01em; text-shadow: 0 2px 18px rgba(0,0,0,0.35); }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-composition-variables='{v}'>
    <div id="{sid}-foto" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
      <div id="{sid}-cam"><div id="{sid}-zoom"><img id="{sid}-img" src="assets/fotos/{img}.jpg" alt="" /></div></div>
      <div id="{sid}-velo"></div>
      <div id="{sid}-tag" data-var-text="{sid}-tag">{tag}</div>
      <div id="{sid}-texto">{texto_html}</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});{entrada}
    tl.fromTo("#{sid}-zoom", {{ scale: {s0} }}, {{ scale: {s1}, duration: {dur:.2f}, ease: "none", transformOrigin: "50% 50%" }}, 0);
    tl.fromTo("#{sid}-tag", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, 0.25);
    tl.fromTo("#{sid}-texto", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 0.3);{salida}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

# --- Gancho / título -------------------------------------------------------
def gancho(dur):
    sid="titulo"; img="living-comedor"; shift=wpx(img)-1080
    xa,xb=-0.22*shift,-0.40*shift; top=-(IMGH-1920)/2
    v=json.dumps([
      {"id":"titulo-linea1","type":"string","label":"Título","default":"Departamento en Recoleta"},
      {"id":"titulo-linea2","type":"string","label":"Subtítulo","default":"2 Ambientes – Cochera Fija"}],ensure_ascii=False)
    return f"""<template>
  <style>{COMMON_CSS}
    #titulo-foto {{ position: absolute; inset: 0; }}
    #titulo-cam {{ position: absolute; left: 0; top: {top:.0f}px; height: {IMGH}px; width: {wpx(img):.0f}px; }}
    #titulo-zoom {{ position: absolute; inset: 0; }}
    #titulo-img {{ display: block; height: {IMGH}px; width: auto; }}
    #titulo-velo {{ position: absolute; inset: 0;
      background: linear-gradient(to bottom, rgba(18,42,87,0.80) 0%, rgba(18,42,87,0.55) 45%, rgba(8,18,42,0.25) 62%, rgba(8,18,42,0.85) 100%); }}
    #titulo-etiqueta {{ position: absolute; left: 132px; top: 470px; padding: 12px 30px; border-radius: 999px;
      background: linear-gradient(90deg, #5cd6e6, #1450b8); font-size: 28px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; }}
    #titulo-linea1 {{ position: absolute; left: 132px; top: 548px; width: 740px; font-size: 96px; font-weight: 700; line-height: 1.06; letter-spacing: -0.02em; }}
    #titulo-linea1 .w {{ display: inline-block; }}
    #titulo-linea2 {{ position: absolute; left: 132px; top: 772px; font-size: 46px; font-weight: 600; color: #ddc5a2; }}
    #titulo-ubicacion {{ position: absolute; left: 132px; top: 1120px; width: 640px; font-size: 38px; line-height: 1.35; color: rgba(255,255,255,0.92); }}
  </style>
  <div id="root" data-composition-id="titulo" data-width="1080" data-height="1920" data-composition-variables='{v}'>
    <div id="titulo-foto" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
      <div id="titulo-cam"><div id="titulo-zoom"><img id="titulo-img" src="assets/fotos/{img}.jpg" alt="" /></div></div>
      <div id="titulo-velo"></div>
      <div id="titulo-etiqueta">En venta</div>
      <h1 id="titulo-linea1"><span class="w">Departamento</span><br /><span class="w">en</span> <span class="w">Recoleta</span></h1>
      <div id="titulo-linea2" data-var-text="titulo-linea2">2 Ambientes – Cochera Fija</div>
      <div id="titulo-ubicacion">Agüero al 1600<br />a metros de Av. Santa Fe</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    // Frame 0 ya muestra el título completo (miniatura).
    tl.fromTo("#titulo-cam", {{ x: {xa:.0f} }}, {{ x: {xb:.0f}, duration: {dur-0.25:.2f}, ease: "none" }}, 0);
    tl.fromTo("#titulo-zoom", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {dur:.2f}, ease: "none", transformOrigin: "50% 50%" }}, 0);
    tl.fromTo("#titulo-etiqueta", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "expo.out" }}, 0.2);
    tl.fromTo("#titulo-ubicacion", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 0.9);
    tl.to("#titulo-cam", {{ x: {xb-380:.0f}, filter: "blur(18px)", duration: 0.25, ease: "power3.in" }}, {dur-0.25:.2f});
    tl.to(["#titulo-etiqueta", "#titulo-linea1 .w", "#titulo-linea2", "#titulo-ubicacion"], {{ opacity: 0, filter: "blur(8px)", duration: 0.16, ease: "power2.in", stagger: 0.025 }}, {dur-0.35:.2f});
    window.__timelines["titulo"] = tl;
  </script>
</template>
"""

# --- Tarjeta de marca: cochera + Airbnb -------------------------------------
def tarjeta(dur):
    return f"""<template>
  <style>{COMMON_CSS}
    #extras-fondo {{ position: absolute; inset: 0;
      background: radial-gradient(120% 70% at 85% 10%, rgba(61,170,210,0.35), rgba(61,170,210,0) 60%), linear-gradient(165deg, #27529e 0%, #122a57 100%); }}
    #extras-tag {{ position: absolute; left: 132px; top: 560px; padding: 10px 26px; border-radius: 999px; background: #fff; color: #606060;
      font-size: 28px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; }}
    #extras-titulo {{ position: absolute; left: 132px; top: 640px; font-size: 104px; font-weight: 700; line-height: 1.05; letter-spacing: -0.02em; }}
    #extras-bajada {{ position: absolute; left: 132px; top: 770px; font-size: 42px; color: rgba(255,255,255,0.9); }}
    #extras-linea {{ position: absolute; left: 132px; top: 880px; width: 560px; height: 2px; background: rgba(255,255,255,0.3); transform-origin: 0 50%; }}
    #extras-airbnb {{ position: absolute; left: 132px; top: 940px; padding: 12px 30px; border-radius: 999px; background: #ddc5a2; color: #122a57;
      font-size: 34px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }}
    #extras-texto {{ position: absolute; left: 132px; top: 1030px; width: 640px; font-size: 42px; line-height: 1.35; color: rgba(255,255,255,0.9); }}
    #extras-texto b {{ color: #fff; }}
  </style>
  <div id="root" data-composition-id="extras" data-width="1080" data-height="1920">
    <div id="extras-contenido" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
      <div id="extras-fondo"></div>
      <div id="extras-mueve">
        <div id="extras-tag">08 · Extras</div>
        <div id="extras-titulo">Cochera fija</div>
        <div id="extras-bajada">amplia y de fácil acceso</div>
        <div id="extras-linea"></div>
        <div id="extras-airbnb">Apto Airbnb</div>
        <div id="extras-texto">Para vivir o para invertir<br />en <b>alquiler temporario</b></div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#extras-mueve", {{ x: 380, filter: "blur(18px)" }}, {{ x: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, 0);
    tl.fromTo("#extras-tag", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 0.1);
    tl.fromTo("#extras-bajada", {{ opacity: 0, color: "#7f93b8" }}, {{ opacity: 1, color: "rgba(255,255,255,0.9)", duration: 0.3, ease: "power2.out" }}, 0.45);
    tl.fromTo("#extras-linea", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.6, ease: "expo.out" }}, 0.6);
    tl.fromTo("#extras-airbnb", {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, 0.8);
    tl.fromTo("#extras-texto", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 1.0);
    tl.to("#extras-mueve", {{ opacity: 0, filter: "blur(10px)", scale: 0.96, duration: 0.28, ease: "power2.in" }}, {dur-0.3:.2f});
    window.__timelines["extras"] = tl;
  </script>
</template>
"""

# --- Cierre ------------------------------------------------------------------
def cierre(dur):
    v=json.dumps([
      {"id":"cierre-cta","type":"string","label":"Botón","default":"Coordinamos tu visita"},
      {"id":"cierre-whatsapp","type":"string","label":"WhatsApp","default":"WhatsApp +54 9 11 4041-5356"},
      {"id":"cierre-email","type":"string","label":"Email","default":"info@proyectodos.com.ar"}],ensure_ascii=False)
    return f"""<template>
  <style>{COMMON_CSS}
    #cierre-fondo {{ position: absolute; inset: 0; }}
    #cierre-img {{ position: absolute; left: 50%; top: 0; height: 1920px; width: auto; margin-left: -1455px; }}
    #cierre-tinte {{ position: absolute; inset: 0; background: linear-gradient(170deg, rgba(18,42,87,0.80) 0%, rgba(8,8,8,0.92) 70%); }}
    #cierre-pregunta {{ position: absolute; left: 132px; top: 430px; width: 740px; font-size: 76px; font-weight: 700; line-height: 1.1; letter-spacing: -0.02em; }}
    #cierre-pregunta .w {{ display: inline-block; }}
    #cierre-pregunta .acento {{ color: #ddc5a2; }}
    #cierre-cta {{ position: absolute; left: 132px; top: 820px; padding: 20px 40px; border-radius: 999px; background: #fff; color: #27529e;
      font-size: 32px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }}
    #cierre-whatsapp {{ position: absolute; left: 132px; top: 950px; font-size: 38px; font-weight: 600; }}
    #cierre-email {{ position: absolute; left: 132px; top: 1010px; font-size: 34px; color: rgba(255,255,255,0.8); }}
    #cierre-logo {{ position: absolute; left: 118px; top: 1095px; width: 360px; height: auto; }}
    #cierre-pie {{ position: absolute; left: 132px; top: 1195px; font-size: 28px; color: rgba(255,255,255,0.65); }}
  </style>
  <div id="root" data-composition-id="cierre" data-width="1080" data-height="1920" data-composition-variables='{v}'>
    <div id="cierre-contenido" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
      <div id="cierre-fondo"><img id="cierre-img" src="assets/fotos/balcon-2-fondo.jpg" alt="" /></div>
      <div id="cierre-tinte"></div>
      <div id="cierre-pregunta"><span class="w">¿Te</span> <span class="w">gustaría</span> <span class="w">conocer</span> <span class="w">más</span> <span class="w">de</span> <span class="w acento">esta</span> <span class="w acento">propiedad?</span></div>
      <div id="cierre-cta" data-var-text="cierre-cta">Coordinamos tu visita</div>
      <div id="cierre-whatsapp" data-var-text="cierre-whatsapp">WhatsApp +54 9 11 4041-5356</div>
      <div id="cierre-email" data-var-text="cierre-email">info@proyectodos.com.ar</div>
      <img id="cierre-logo" src="assets/logo-horizontal-blanco.png" alt="Proyecto Dos Realty" />
      <div id="cierre-pie">Proyecto Dos Realty · CUCICBA 8809</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#cierre-fondo", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.inOut" }}, 0);
    tl.fromTo("#cierre-pregunta .w", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.13, ease: "power4.out", stagger: 0.08 }}, 0.3);
    tl.fromTo("#cierre-cta", {{ opacity: 0, scale: 0.85, transformOrigin: "0% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.4)" }}, 1.05);
    tl.fromTo(["#cierre-whatsapp", "#cierre-email"], {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out", stagger: 0.08 }}, 1.3);
    tl.fromTo(["#cierre-logo", "#cierre-pie"], {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power2.out", stagger: 0.08 }}, 1.55);
    window.__timelines["cierre"] = tl;
  </script>
</template>
"""

# Cortes en el pulso de 100 BPM (compás = 2,4 s)
escenas = [
  ("titulo",     0.0,  4.8, None),
  ("living",     4.8,  2.4, ("living", 0.50, 0.72, 1.04, 1.0, "01 · Living", "Living luminoso,<br />pisos de madera")),
  ("balcon",     7.2,  2.4, ("balcon", 0.20, 0.42, 1.0, 1.05, "02 · Balcón", "Salida al balcón,<br />rodeado de verde")),
  ("cocina",     9.6,  2.4, ("cocina", 0.18, 0.36, 1.05, 1.0, "03 · Cocina", "Cocina separada,<br />con ventana al verde")),
  ("dormitorio", 12.0, 2.4, ("dormitorio", 0.15, 0.40, 1.0, 1.04, "04 · Dormitorio", "Dormitorio<br />en suite")),
  ("vestidor",   14.4, 2.4, ("vestidor", 0.40, 0.25, 1.05, 1.0, "05 · Vestidor", "Con vestidor<br />propio")),
  ("toilette",   16.8, 2.4, ("toilette", 0.22, 0.40, 1.0, 1.04, "06 · Toilette", "Toilette<br />de recepción")),
  ("pileta",     19.2, 3.6, ("pileta", 0.70, 0.92, 1.0, 1.05, "07 · El edificio", "Pileta, parrilla,<br />SUM y laundry")),
  ("extras",     22.8, 3.6, None),
  ("cierre",     26.4, 4.8, None),
]
TOTAL = 31.2
for sid, st, du, spec in escenas:
    if sid=="titulo": html=gancho(du)
    elif sid=="extras": html=tarjeta(du)
    elif sid=="cierre": html=cierre(du)
    else:
        img,x0,x1,s0,s1,tag,tx = spec
        html=foto_scene(sid,img,du,x0,x1,s0,s1,tag,tx)
    open(f"{C}/{sid}.html","w").write(html)

hosts = "\n".join(f"""      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}"
        data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>""" for sid,st,du,_ in escenas)
cortes = [st for sid,st,du,_ in escenas][1:]
sfx = "\n".join(f"""      <audio id="whoosh-{i+1}" class="clip" src="assets/audio/whoosh.m4a" data-start="{max(0,c-0.3):.2f}" data-duration="0.45" data-track-index="4" data-volume="0.35"></audio>""" for i,c in enumerate(cortes[:-1]))
index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* Proyecto Dos Realty: paleta del manual (marca/estilo.md) */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #122a57; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: "Poppins", sans-serif; color: #fff; }}
      #marco {{ position: absolute; inset: 44px; border: 2px solid rgba(255, 255, 255, 0.35); border-radius: 36px; z-index: 20; }}
      #logo-fijo {{ position: absolute; left: 118px; top: 300px; width: 250px; height: auto; z-index: 21; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{hosts}
      <img id="logo-fijo" class="clip" src="assets/logo-horizontal-blanco.png" alt="Proyecto Dos Realty"
        data-start="0" data-duration="26.4" data-track-index="2" />
      <div id="marco" data-layout-ignore></div>
      <audio id="musica" class="clip" src="assets/audio/musica.m4a" data-start="0" data-duration="{TOTAL}"
        data-track-index="3" data-volume="0.9" data-fade-out="1.2"></audio>
{sfx}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(P+"/index.html","w").write(index)
print("ok")
