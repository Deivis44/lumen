# Progreso

## 28 de noviembre de 2026 · Share v0.1

- Se preparó un clon local independiente y la rama `feat/lumen-share-v0.1` basada en VisualAtlas `3be5e73`. GitHub confirmó la sesión de Deivis44. El remoto original se llama `upstream`. El clon anterior y su lockfile sin seguimiento se preservaron.
- En `lumen_share/` se añadieron proveedor, procesamiento, exportación, inventario y servidor de loopback. En `index.html` y `viewer/vendor/` se adaptó el visor y se incorporó Three.js local. Se desactivó el despliegue automático de Pages heredado.
- Prueba de referencia en Chromium con VisualAtlas, importación sintética y 480 × 320 en IndexedDB. La raíz del servidor heredado mostró un directorio. Consulta la [auditoría](audit.md) para detalles.
- Seis pruebas automatizadas pasaron, incluyendo orientación, EXIF/GPS, colores, transparencia, original íntegro optativo, JPEG de varios fotogramas, error de exportación sin salida parcial e inventario y acceso HTTP.
- Exportación con Pillow 13.0.0 en CachyOS x86-64. Tres imágenes sintéticas, 0,34 s y 1,3 MiB. Treinta, 2,56 s y 4,1 MiB. Set real de 74, 34,61 s y 317 MiB, de los que 478 KiB corresponden a miniaturas. Se cotejó antes y después SHA-256 de los 74 archivos fuente. Se verificaron 296 derivados sin EXIF/XMP, con límites de tamaño y 74 copias en dimensiones completas.
- El primer lote real reveló JPEG MPO con un fotograma auxiliar en cada foto. El procesador exporta el fotograma primario. Los 21 MOV no se procesaron. Las copias se entregan en sRGB.
- Chromium confirmó WebGL, agrupación, filtros y foco progresivo en las tres colecciones. Los filtros de fecha y cámara se probaron con EXIF sintético. La selección real excluye esos campos. La copia enfocada de muestra abrió en 4608 × 3456. Se comprobó que los recursos HTTP se pidieron al propio origen.
- Chromium en emulación táctil de 412 px mostró las colecciones. Con WebGL bloqueado, el visor redirigió a la cuadrícula y mostró las 3, 30 y 74 tarjetas esperadas.
- Cloudflared 2026.11.2 se instaló en el perfil local tras verificar SHA-256. Con aprobación del dueño se inició Quick Tunnel para el inventario de 304 archivos de la colección real. Chromium abrió la URL pública en 3D, en emulación táctil y con el respaldo sin WebGL. Desde el portátil, las respuestas HTTPS de portada, cuadrícula, visor, manifiesto, miniatura y una copia completa coincidieron por SHA-256 con los archivos locales. Se obtuvieron 404 para rutas privadas, listados y fotos fuera del inventario. La prueba HTTPS se hizo desde el propio portátil a través de Cloudflare. Falta una prueba desde otra red.
- Tailscale está instalado y su daemon no estaba activo. Se conserva como alternativa documentada. El túnel Cloudflare se dejó activo para compartir la colección.
- Quedan pendientes las pruebas de ARM64 y Docker, la auditoría del historial antes de publicarlo, el caché persistente, las bibliotecas grandes, la medición de FPS en hardware real y las pruebas en un teléfono Android físico.

## 28 de noviembre de 2026 · Visor personal

- Se añadió una barra común para Explorar, Constelación y Cuadrícula, con tema claro, oscuro o del sistema. Se verificó navegación por historial, acceso directo a Constelación, persistencia entre vistas y respaldo sin WebGL en Chromium.
- Se limitaron a seis las solicitudes de miniaturas en vuelo y se presentan texturas según visibilidad y tamaño proyectado. También se omite la variante grande durante el enfoque si tiene las mismas dimensiones que la previsualización. En la cuadrícula las miniaturas se decodifican de forma asíncrona y se limita el trabajo fuera de pantalla.
- Tres corridas con la misma colección sintética de 300 imágenes en Chromium, caché desactivada y ventana de 1100 × 740. A los 1,6 s después de que el visor declaró listo el manifiesto, la versión anterior había pedido 300 miniaturas y la nueva 95 en cada corrida. El resultado mide solicitudes iniciales. Las texturas visitadas todavía pueden acumularse durante una sesión larga.
- Se probó la barra en emulación táctil a 360 px, la persistencia del tema, los tres modos y la cuadrícula de respaldo. Quedan por medir memoria y FPS en un dispositivo físico y colecciones de miles de fotos.
- Se preparó una vista previa local de las 74 fotos con la UI actualizada. Los HTML y JavaScript de la colección publicada conservan sus hashes. Consulta [Diseño](../design.md) para las siguientes prioridades.
- Se preparó una instantánea independiente para el repositorio privado personal, con créditos visibles a VisualAtlas, sin historial original ni imágenes. La copia de desarrollo conserva el remoto de referencia upstream. Consulta [Procedencia](provenance.md).
