#!/usr/bin/env python3
"""Genera el Centro de Ayuda de Studio Complex (estático, GitHub Pages).

Uso: python3 build.py   (desde la carpeta del repo)
- fuente/sitio.json: nombre, dominio y colecciones.
- fuente/articulos/*.html: un artículo por archivo. Arriba, un comentario con JSON
  (titulo, coleccion, resumen, autor, fecha, claves).
  Los <h2 id="..."> arman el índice «En esta página».
- fuente/img/: imágenes de los artículos (se copian a /img/).
"""
import json, re, shutil, pathlib, html

R = pathlib.Path(__file__).resolve().parent
F = R / "fuente"
sitio = json.loads((F / "sitio.json").read_text())

ICONOS = {
    "estrella": '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/><path d="M8.5 20.5h7"/>',
    "tienda": '<path d="M4 9.5V20h16V9.5"/><path d="M3 9.5l2-5h14l2 5c0 1.4-1.1 2.5-2.5 2.5S16 10.9 16 9.5c0 1.4-1.1 2.5-2.5 2.5h-3C9.1 12 8 10.9 8 9.5 8 10.9 6.9 12 5.5 12S3 10.9 3 9.5z"/><path d="M10 20v-5h4v5"/>',
    "bandeja": '<path d="M3 13l2.5-8h13L21 13v6H3z"/><path d="M3 13h5l1.5 2.5h5L16 13h5"/>',
    "grafico": '<path d="M4 20V4M4 20h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
    "tarjeta": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h4"/>',
    "envio": '<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.6"/><circle cx="17" cy="17.5" r="1.6"/>',
}
def icono(nombre, clase="ico"):
    return f'<svg class="{clase}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONOS.get(nombre, ICONOS["estrella"])}</svg>'

# ---- leer artículos
arts = []
for p in sorted((F / "articulos").glob("*.html")):
    txt = p.read_text()
    m = re.match(r"\s*<!--(.*?)-->", txt, re.S)
    meta = json.loads(m.group(1)); cuerpo = txt[m.end():].strip()
    meta["slug"] = p.stem
    meta["toc"] = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', cuerpo)
    meta["cuerpo"] = cuerpo.replace('src="img/', 'src="/img/')
    arts.append(meta)
arts.sort(key=lambda a: a.get("orden", 5))
cols = sitio["colecciones"]
por_col = {c["id"]: [a for a in arts if a["coleccion"] == c["id"]] for c in cols}
cols = [c for c in cols if por_col[c["id"]]]   # solo colecciones con artículos

def n_art(n): return f"{n} artículo" + ("" if n == 1 else "s")
E = html.escape

def pagina(titulo, cuerpo, *, sidebar_activa=None, art_activo=None, hero=False, toc=None):
    side = []
    for c in cols:
        abierta = c["id"] == sidebar_activa
        side.append(f'<li class="{"abierta" if abierta else ""}"><a href="/colecciones/{c["id"]}/" class="col{" actual" if abierta and not art_activo else ""}">{E(c["nombre"])}<span class="flecha" aria-hidden="true"></span></a>')
        if abierta:
            side.append('<ul>' + "".join(
                f'<li><a href="/articulos/{a["slug"]}/" class="{"actual" if a["slug"] == art_activo else ""}">{E(a["titulo"])}</a></li>' for a in por_col[c["id"]]) + '</ul>')
        side.append('</li>')
    toc_html = ""
    if toc:
        toc_html = '<aside class="toc" aria-label="En esta página"><p>En esta página</p><ul>' + "".join(
            f'<li><a href="#{i}">{t}</a></li>' for i, t in toc) + '</ul></aside>'
    buscador = '''<div class="buscar" role="search">
      <svg class="lupa" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>
      <input id="q" type="search" placeholder="Buscar artículos…" autocomplete="off" aria-label="Buscar artículos">
      <ul id="resultados" class="resultados" hidden></ul></div>'''
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex"><title>{E(titulo)}</title><link rel="icon" href="/assets/logo.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/estilo.css"></head>
<body>
<header class="barra"><div class="barra-in">
  <a class="marca" href="/"><img src="/assets/logo.png" alt="" width="36" height="36"><span>{E(sitio["nombre"])}<small>{E(sitio["titulo"])}</small></span></a>
  <nav class="barra-der"><a class="lnk" href="https://studiocomplex.com.ar/" >studiocomplex.com.ar</a><a class="btn" href="https://studiocomplex.com.ar/contacto.html">Hablar con soporte<span aria-hidden="true">↗</span></a></nav>
</div></header>
{'<section class="hero"><div class="hero-in"><p class="eyebrow">Centro de ayuda</p><h1>¿En qué te <em>ayudamos</em>?</h1>' + buscador + '</div></section>' if hero else '<div class="buscar-mini">' + buscador + '</div>'}
<div class="cuerpo{' con-toc' if toc else ''}">
  <nav class="lateral" aria-label="Colecciones"><ul>{"".join(side)}</ul></nav>
  <main class="contenido">{cuerpo}</main>
  {toc_html}
</div>
<footer class="pie"><div class="pie-in"><a class="marca" href="https://studiocomplex.com.ar/"><img src="/assets/logo.png" alt="" width="32" height="32"><span>{E(sitio["nombre"])}</span></a><span>© 2026 · Partner digital para empresas de Latinoamérica</span></div></footer>
<script src="/assets/indice.js"></script><script src="/assets/buscar.js"></script>
</body></html>
'''

# ---- limpiar salida generada
for d in ("colecciones", "articulos", "img", "reinale"):
    shutil.rmtree(R / d, ignore_errors=True)
shutil.copytree(F / "img", R / "img")

# ---- portada
tarjetas = "".join(f'''<a class="tarjeta" href="/colecciones/{c["id"]}/">{icono(c["icono"], "ico-col")}
  <span><strong>{E(c["nombre"])}</strong><small>{n_art(len(por_col[c["id"]]))}</small></span></a>''' for c in cols)
ultimos = "".join(f'<li><a href="/articulos/{a["slug"]}/">{E(a["titulo"])}<small>{E(a["resumen"])}</small></a></li>' for a in arts[:8])
(R / "index.html").write_text(pagina(f'{sitio["titulo"]} | {sitio["nombre"]}',
    f'<h2 class="sec">Colecciones</h2><div class="grilla">{tarjetas}</div><h2 class="sec">Últimos artículos</h2><ul class="lista">{ultimos}</ul>', hero=True))

# ---- colecciones
for c in cols:
    lista = "".join(f'<li><a href="/articulos/{a["slug"]}/">{E(a["titulo"])}<small>{E(a["resumen"])}</small></a></li>' for a in por_col[c["id"]])
    d = R / "colecciones" / c["id"]; d.mkdir(parents=True)
    (d / "index.html").write_text(pagina(f'{c["nombre"]} | {sitio["titulo"]}', f'''
<nav class="migas"><a href="/">Todas las colecciones</a><span>›</span><span>{E(c["nombre"])}</span></nav>
<h1 class="h1">{E(c["nombre"])}</h1><p class="bajada">{E(c["descripcion"])}</p>
<p class="meta"><span class="avatar">SC</span>Por Equipo Studio Complex · {n_art(len(por_col[c["id"]]))}</p>
<h2 class="sec">Artículos</h2><ul class="lista">{lista}</ul>''', sidebar_activa=c["id"]))

# ---- artículos
for a in arts:
    c = next(c for c in cols if c["id"] == a["coleccion"])
    d = R / "articulos" / a["slug"]; d.mkdir(parents=True)
    (d / "index.html").write_text(pagina(f'{a["titulo"]} | {sitio["titulo"]}', f'''
<nav class="migas"><a href="/">Todas las colecciones</a><span>›</span><a href="/colecciones/{c["id"]}/">{E(c["nombre"])}</a><span>›</span><span>{E(a["titulo"])}</span></nav>
<h1 class="h1">{E(a["titulo"])}</h1>
<p class="meta"><span class="avatar">SC</span><span>Escrito por {E(a["autor"])}<br><small>{E(a["fecha"])}</small></span></p>
<article class="art">{a["cuerpo"]}</article>''', sidebar_activa=c["id"], art_activo=a["slug"], toc=a["toc"]))

# ---- índice de búsqueda
idx = [{"t": a["titulo"], "u": f'/articulos/{a["slug"]}/', "r": a["resumen"], "c": next(c["nombre"] for c in cols if c["id"] == a["coleccion"]),
        "k": (a["claves"] + " " + re.sub(r"<[^>]+>", " ", a["cuerpo"])).lower()} for a in arts]
(R / "assets" / "indice.js").write_text("window.INDICE=" + json.dumps(idx, ensure_ascii=False) + ";\n")

# ---- redirección del link viejo
old = R / "reinale" / "aprobar-resenas"; old.mkdir(parents=True)
(old / "index.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Aprobar reseñas</title><meta http-equiv="refresh" content="0; url=/articulos/lily-aprobar-resenas/"><link rel="canonical" href="/articulos/lily-aprobar-resenas/"><a href="/articulos/lily-aprobar-resenas/">Ir al artículo</a>')

# ---- redirección del artículo con el nombre viejo
o2 = R / "articulos" / "aprobar-resenas-reinale"; o2.mkdir(parents=True, exist_ok=True)
(o2 / "index.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Aprobar reseñas</title><meta http-equiv="refresh" content="0; url=/articulos/lily-aprobar-resenas/"><a href="/articulos/lily-aprobar-resenas/">Ir al artículo</a>')

# ---- 404
(R / "404.html").write_text(pagina(f'No encontrado | {sitio["titulo"]}', '<h1 class="h1">No encontramos esa página</h1><p class="bajada">Puede que el link haya cambiado. Buscá el tema arriba o volvé a <a href="/">todas las colecciones</a>.</p>'))
print(f"OK: {len(cols)} colecciones, {len(arts)} artículos")
