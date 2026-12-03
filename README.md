# Skynailss · SK10.6

Sitio estático del estudio de uñas, desarrollado por TenTen. HTML, CSS y JavaScript nativos; sin dependencias de ejecución ni compilación. Conserva el diseño SK09 R9 y el contenido multimedia provisional.

## Ejecutar

Desde la raíz: `python -m http.server 8000` y abrir `http://localhost:8000/`.
Para publicar, ejecutar `python tools/build.py --dist` y subir solo `dist/` (no los archivos de desarrollo). El comando exige que la página generada esté sincronizada y que `dist/` no exista. El archivo `_headers` está preparado para Cloudflare Static Assets; verificar su aplicación en el servidor elegido.

## Mantenimiento

- `index.html`: portada; `colecciones.html`: catálogo y filtros.
- `styles.css`: identidad visual y reglas responsive; `app.js`: cotizador, galería, contactos y reproducción multimedia.
- `index.html` es la única fuente de edición de las páginas. Actualizar sus bloques JSON y enlaces sociales y ejecutar `python tools/build.py` para regenerar `colecciones.html`. No editar la página generada a mano. Los dos HTML se mantienen listos para publicar; no se requiere compilación en el servidor.
- `python tools/build.py --check`: comprueba que colecciones esté sincronizada con la portada.
- `assets/`: recursos multimedia y variantes responsive. Google Fonts se utiliza sin costo; la carga local de fuentes queda pendiente.
- `python tests/check_project.py`: integridad estática (requiere Python 3 y Node.js). Añadir `--release` para exigir datos comerciales e indexación.

- `docs/history/`: auditorías y trazabilidad multimedia de versiones anteriores; no se publican.

## Antes de la entrega

Confirmar WhatsApp, ubicación y tarifas; sustituir contenido definitivo, configurar CMS, verificar SEO, fuentes, cabeceras HTTP y rendimiento en producción. Instagram y TikTok corresponden a las URLs entregadas por la clienta. La consulta por WhatsApp sin número permite copiar el mensaje y abrir Instagram; no simula un envío. Mantener noindex hasta la aprobación comercial.
