# LUMEN

LUMEN transforma una selección explícita de fotos en una colección espacial. La fase Share utiliza el renderer de VisualAtlas y una CLI de Python. Mantén la navegación, el enfoque y las transiciones de Three.js durante refactorizaciones.

- Preserva los originales. Lee las carpetas de entrada en solo lectura y mantén los derivados en un directorio separado.
- Trata la salida de `export` como el límite público. Usa identificadores sintéticos y formatos explícitos. Las copias públicas no llevan GPS, EXIF, XMP ni nombres de origen. Fecha y cámara requieren opciones separadas.
- El servidor comparte solo rutas enumeradas y escucha únicamente en loopback. Antes de iniciar un túnel, muestra el inventario exacto y solicita autorización explícita. Nunca uses el servidor de desarrollo de VisualAtlas como origen de un túnel.
- En esta laptop, reutiliza el puerto 8776 para la vista previa de trabajo. Si una prueba necesita otro puerto, detén ese servidor al terminar.
- No añadas fotos, secretos, informes privados ni exports a Git. Mantén los avisos MIT y revisa cada recurso antes de redistribuirlo.
- Conserva `upstream`, usa ramas descriptivas y commits Conventional Commits. Una publicación externa requiere autorización.
- Evita dependencias de Immich, Internet, IA o la Raspberry Pi para Share. Mantén la CLI en Python, el visor en JS y el proveedor local separado del procesamiento.
- Instala con `python -m pip install -r requirements.txt` dentro de un entorno virtual. Ejecuta `python -m unittest discover -s tests -v`. Revisa `docs/development/progress.md` al retomar el proyecto y registra resultados medidos.
