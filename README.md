# LUMEN Share

LUMEN transforma una carpeta de fotos en una colección web que puedes explorar en 3D, recorrer por constelaciones o abrir en una cuadrícula. La colección conserva los encuadres fotográficos, carga miniaturas para navegar y ofrece resolución completa bajo demanda.

La primera beta pública es [v0.1.0-beta.1](https://github.com/Deivis44/lumen/releases/tag/v0.1.0-beta.1). La descarga incluye una demo web con tres paisajes generados para el proyecto. Se desarrolla a partir del visor [VisualAtlas](https://github.com/beneb85/visual-atlas) de beneb85 y sus colaboradores. Deivis44 mantiene LUMEN. [Procedencia](docs/development/provenance.md) · [Cambios](CHANGELOG.md)

![Vista Explorar con paisajes de demostración](docs/media/explorar.webp)

[Ver captura de Cuadrícula](docs/media/cuadricula.webp)

## Inicio rápido

Necesitas Linux, Python 3.11 o posterior y un navegador moderno. El visor espacial usa WebGL y la cuadrícula ofrece un respaldo. Instala Pillow con la versión fijada por el proyecto. Node.js es opcional para las pruebas del visor.

```bash
git clone https://github.com/Deivis44/lumen.git
cd lumen
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m lumen_share export --source examples/demo --output exports/demo --title "LUMEN Demo"
python -m lumen_share serve exports/demo --port 8080
```

Abre [la colección local](http://127.0.0.1:8080/). Para usar tus imágenes, cambia `--source` a una carpeta elegida y usa un destino nuevo fuera de ella. Se incluyen subcarpetas visibles y archivos JPEG, PNG y WebP estáticos. Un archivo de esos formatos que no se pueda procesar detiene la exportación. Usa Ctrl+C para detener el servidor.

### Explorar una colección

| Vista | Uso |
| --- | --- |
| **Explorar** | Arrastra para moverte, usa la rueda o la pinza para avanzar y toca una foto para enfocarla. La primera visita muestra la entrada, que puedes omitir o repetir con el control junto al título. |
| **Constelación** | Elige un grupo y mira alrededor desde el centro de su esfera. **Mapa** muestra tu posición y permite saltar a otro grupo. **Vista general** invierte el viaje. |
| **Cuadrícula** | Abre una foto y usa la tira o las flechas. Los botones de zoom, la rueda y la pinza permiten ampliar. **Resolución completa** abre la copia a sus dimensiones de captura. |

Los filtros y la foto seleccionada se conservan entre vistas. Al exportar con `--include-date`, la galería ordena las fotos por fecha de captura y deja al final las fotos sin fecha. Puedes escoger el tema claro, oscuro o del sistema.

## Privacidad y publicación

Las copias se generan en el destino, sin cambiar los archivos fuente. El catálogo público contiene dimensiones y colores calculados por defecto. Los JPEG y PNG derivados se guardan sin EXIF, GPS, XMP ni nombres de origen.

| Opción de exportación | Efecto |
| --- | --- |
| `--include-date` | Incluye el día de captura, solo cuando consta en EXIF. |
| `--include-camera` | Incluye el modelo de cámara. |
| `--metadata-report private/mi-dia.json` | Escribe un informe fuera de la colección. |
| `--keep-originals` | Incluye archivos intactos y sus metadatos. Úsala cuando quieras compartirlos. |
| `--sizes 256 640 2048` | Ajusta el lado largo de miniaturas y previsualizaciones. |

Para compartir, comprueba la exportación con `python -m lumen_share inventory exports/mi-dia`. Luego puedes servir la carpeta de forma estática o usar HTTPS temporal con el procedimiento de [Seguridad](docs/security.md). Cualquiera que reciba un enlace sin autenticación puede abrir la colección. El servidor y el túnel que apuntan a la laptop necesitan permanecer activos.

El piloto [Personas con digiKam](docs/guides/digikam.md) consulta archivos XMP en modo local. Los nombres y las regiones de rostro se excluyen de las colecciones públicas.

## Alcance de la beta

Share trabaja con carpetas seleccionadas. La biblioteca persistente, RAW y HEIC, video, modelos locales de búsqueda, Immich y Docker ARM64 forman parte del [roadmap](docs/roadmap.md). El rendimiento con miles de fotos y el uso en un teléfono físico siguen por medir.

El código y los recursos que se redistribuyen llevan sus avisos en [LICENSE](LICENSE) y [NOTICE](NOTICE). La interfaz incluye Manrope bajo SIL OFL. Para usar Satoshi en tu propio sitio, puedes pasar el archivo WOFF2 variable oficial con `--satoshi`. [Satoshi](https://www.fontshare.com/fonts/satoshi) · [Licencia de Fontshare](https://www.fontshare.com/licenses/itf-ffl)

[Arquitectura](docs/architecture/overview.md) · [Desarrollo](docs/development/setup.md) · [Contribuir](CONTRIBUTING.md) · [Preparar una release](docs/development/releases.md)
