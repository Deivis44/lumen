# Desarrollo local

Si Pillow está disponible en el Python del sistema, puedes trabajar sin instalar nada adicional. Para instalar la versión fijada, usa un Python con `venv` y `pip` disponibles:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

En CachyOS, los paquetes `python-pillow` y `python-pip` proporcionan las alternativas del sistema según lo que ya esté instalado. Los tests usan imágenes sintéticas y un socket HTTP de loopback.

Para desarrollar el flujo completo, consulta el README. Puedes comprobar el módulo generado con `node --check exports/mi-dia/assets/viewer.js`. Para medir, anota cantidad de fotos, tamaño de salida, tiempo de exportación y modo gráfico del navegador. Los datos y outputs locales se ignoran bajo `photos/`, `exports/`, `data/` y `private/`.

La rama `main` local conserva el punto de partida de VisualAtlas. Hay un clon previo independiente para probar el entorno original. En el repositorio LUMEN, usa la CLI para servir colecciones. El comando de desarrollo `npm start` heredado de VisualAtlas corresponde a la vista de archivos públicos de origen y a su mecanismo de importación; requiere conectividad a terceros.
