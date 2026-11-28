# Auditoría inicial · 28 de noviembre de 2026

Se leyó la propuesta técnica de ocho páginas y se descomprimió e inspeccionó `LUMEN_Share_v0.1.zip` fuera de los repositorios. La primera prueba de la propuesta partía de Immich y la Pi. El alcance acordado para esta sesión empieza en la laptop con una carpeta local.

## VisualAtlas · 3be5e73

El original es una aplicación sin build. `index.html` concentra la UI, Three.js r169 y la gestión del estado. Los archivos públicos usan adaptadores con llamadas directas y, cuando necesitan CORS, un proxy de imágenes. El arranque consulta AIC antes del manifiesto local y añade contenido de AIC para alimentar filtros. El `photos.json` versionado está vacío en esta revisión.

- **Entrada local del navegador.** El selector y arrastre admiten carpetas. Decodifican con concurrencia de cuatro y un tope de 400 archivos. Guardan JPEG de 480 px en IndexedDB. La URL de foco de esa entrada vuelve a apuntar a esa copia. IndexedDB también almacena marcadores.
- **Procesamiento Node.** `exifr` y `sharp` extraen EXIF y color. El script usa mtime como fecha sustitutiva, lee GPS, ofrece geocodificación remota por defecto, escribe `.thumbs` bajo el origen y referencia nombres y originales en el manifiesto. Recorre solo la carpeta inicial. Reutilizar ese flujo para publicar expondría datos de la biblioteca.
- **Visor.** Tres dimensiones mediante planos, chunks, culling del renderer, cámara animada y zoom. El caché de archivos externos tiene LRU. Las texturas de la colección personal permanecen residentes y el presupuesto visible se ajusta por FPS. Se reaprovechan renderizado, interacción, filtros, enfoque y constelación.
- **Filtros.** Fecha, color, orientación, lugar y etiquetas dependen de los campos del manifiesto. El original exige un mínimo para mostrar un color. Share muestra colores presentes en una selección pequeña, descarta etiquetas inferidas de títulos sintéticos y admite modelo de cámara optativo.

Se ejecutó el servidor original sin editar archivos. La raíz enumeró el directorio con la configuración heredada que apunta a un HTML ausente. `/index.html` cargó en Chromium con WebGL y solicitudes a Google Fonts, jsDelivr y AIC. Se importó un PNG sintético de 1200 × 800. IndexedDB abrió `bookmarks` y `uploads`. La vista mostró una foto, un filtro de orientación horizontal y una copia de 480 × 320. El filtro de color quedó sin opciones para una foto. Desde revisión de código se confirmó el uso de esa miniatura en foco de My Uploads.

## Prototipo

El ZIP aporta una CLI Python con artefactos fuera del origen, copias pixel-only e identificación sintética. Su arranque alternativo y sus enlaces de resolución completa son reutilizables como patrón. La composición parcheaba secuencias de texto en el HTML de entrada y mantenía Three.js y tipografía en CDN. No recorría subcarpetas. Solo comprobaba nombres en la raíz y enlaces, con lo que aceptaba archivos adicionales dentro de las carpetas autorizadas. Los originales optativos sustituían la copia de resolución completa. Los fallos de imágenes y la transparencia tampoco estaban cubiertos. LUMEN separa los cuatro niveles, valida el inventario completo y prueba con datos sintéticos.

## Licencias y datos de terceros

- VisualAtlas declara MIT en el README. El commit base carece de archivo LICENSE independiente. Se añadió el texto MIT con atribuciones en LICENSE y NOTICE. [Repositorio original](https://github.com/beneb85/visual-atlas)
- Three.js r169 usa MIT. El archivo distribuido proviene del paquete npm three 0.169.0 y conserva el aviso de los autores. [Licencia original](https://github.com/mrdoob/three.js/blob/r169/LICENSE)
- Inter usa OFL 1.1. La exportación emplea fuentes del sistema para funcionar sin CDN. [Licencia de Inter](https://github.com/rsms/inter/blob/master/LICENSE.txt)
- MediaPipe tiene licencia Apache-2.0 para el código. El recurso Hand Landmarker se carga por separado en upstream. La licencia específica del binario no se verificó. Share desactiva los gestos por cámara y excluye modelos y SDK del sitio. [Licencia de MediaPipe](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE)
- El MP3 se identifica como *Into The Deep* de Pamela Yuen y lleva un aviso de copyright de derechos reservados en parte. No se encontró permiso de redistribución en los archivos revisados. Se excluyó de las exportaciones y del árbol de trabajo de LUMEN. El historial upstream conserva el archivo.
- Los derechos de materiales de los archivos públicos varían por pieza y fuente. La exportación no incluye sus imágenes. El empaquetado neutraliza dos asignaciones de claves de proveedores y la CSP limita las solicitudes al origen local. Revísense la pista y las configuraciones de proveedores del historial antes de publicar código heredado.
