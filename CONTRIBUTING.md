# Contribuir a LUMEN

LUMEN combina un exportador Python y un visor Three.js. Empieza por la [guía de desarrollo](docs/development/setup.md) y el [mapa de arquitectura](docs/architecture/overview.md).

- Usa una rama descriptiva y un commit por cambio. Explica qué flujo probaste y qué limitaciones encontraste.
- Reproduce los problemas con imágenes sintéticas o con imágenes que puedas redistribuir. Indica navegador, dispositivo, tamaño del álbum y pasos.
- Al cambiar el visor, revisa Explorar, Constelación, Cuadrícula y el detalle. Comprueba teclado, movimiento reducido y una pantalla estrecha en los controles que cambies.
- Conserva las atribuciones de VisualAtlas y de los recursos incluidos. La [guía de procedencia](docs/development/provenance.md) describe el origen de cada parte.
- Guarda las colecciones, los sidecars, las exportaciones y las claves locales en las carpetas ignoradas.

```bash
python -m unittest discover -s tests -v
node --test tests/*.test.mjs
```

Para preparar una versión, sigue la [guía de releases](docs/development/releases.md). Los problemas de privacidad se pueden describir con datos ficticios en un informe privado.
