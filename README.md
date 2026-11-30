# Centro de Ayuda de Studio Complex

Sitio estático en GitHub Pages: https://soporte.studiocomplex.com.ar

- Contenido en `fuente/`: `sitio.json` (colecciones) y `articulos/*.html` (un artículo por archivo, con un comentario JSON arriba).
- Imágenes de los artículos en `fuente/img/`.
- Para publicar: `python3 build.py`, commit y push. GitHub Pages sirve la rama `main`.
- Las páginas llevan `noindex`: no aparecen en Google. No subir datos personales de clientes (mails, teléfonos) en las capturas.
