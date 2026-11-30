<p align="center">
  <img src="docs/media/lumen-social.jpg" alt="LUMEN Share. Exploración fotográfica en 3D con paisajes de costa, cañón y bosque" width="100%">
</p>

<h1 align="center">LUMEN Share</h1>

<p align="center">
  Convierte una carpeta de fotos en una colección web inmersiva.<br>
  Recorre las imágenes en 3D, acércate a los detalles y comparte la colección desde el navegador.
</p>

<p align="center">
  <a href="#inicio-rápido"><strong>Empezar</strong></a> ·
  <a href="https://github.com/Deivis44/lumen/releases/download/v0.1.0-beta.1/lumen-demo-static.zip">Descargar la demo</a> ·
  <a href="https://github.com/Deivis44/lumen/releases/tag/v0.1.0-beta.1">Beta pública v0.1.0-beta.1</a>
</p>

## Una colección, tres formas de explorar

![Vista Explorar con fotos flotantes y controles de navegación](docs/media/explorar.webp)

| Vista | Qué puedes hacer |
| --- | --- |
| **Explorar** | Mueve la cámara por el espacio, acércate con la rueda o la pinza y toca una foto para enfocarla. |
| **Constelación** | Elige un grupo en el mapa y mira alrededor desde el interior de su esfera. Salta entre grupos o vuelve a la vista general. |
| **Cuadrícula** | Abre una foto a pantalla amplia, recorre la tira de miniaturas y amplía el detalle. Puedes abrir una copia a resolución completa. |

Los filtros se comparten entre las tres vistas. Puedes filtrar por color y orientación, y por fecha y cámara cuando esos datos se incluyeron al exportar. El visor sigue el tema del sistema o te permite elegir claro u oscuro.

<details>
<summary>Ver la cuadrícula de la demo</summary>

![Cuadrícula de LUMEN con imágenes horizontal, vertical y cuadrada en sus proporciones](docs/media/cuadricula.webp)

</details>

Las capturas y la portada usan [las imágenes sintéticas de la demo](examples/demo/README.md).

## Inicio rápido

**Requisitos** · Linux, Python 3.11 o posterior y un navegador moderno. Las vistas 3D usan WebGL. Cuadrícula ofrece una alternativa para equipos con WebGL desactivado.

```bash
git clone https://github.com/Deivis44/lumen.git
cd lumen
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

python -m lumen_share export --source examples/demo --output exports/demo --title "LUMEN Demo"
python -m lumen_share serve exports/demo --port 8080
```

Abre [localhost:8080](http://127.0.0.1:8080/). Pulsa **Ctrl+C** en la terminal para detener el servidor.

Si descargaste la demo ya exportada, descomprímela y sirve la carpeta `lumen-demo` con el mismo comando `serve`. Usa la ruta de la carpeta descomprimida.

## Crear y compartir tu colección

Selecciona una carpeta con las fotos que quieres incluir. LUMEN admite JPEG, PNG y WebP estáticos en la carpeta y sus subcarpetas visibles. Usa un destino nuevo y separado de las fotos de origen.

```bash
python -m lumen_share export \
  --source "/ruta/a/mis-fotos" \
  --output exports/fin-de-semana \
  --title "Fin de semana"

python -m lumen_share inventory exports/fin-de-semana
python -m lumen_share serve exports/fin-de-semana --port 8080
```

El inventario enumera qué archivos servirás. La exportación funciona como un sitio estático para alojarla por separado. Para compartir desde tu laptop, sigue la guía de HTTPS temporal. Un enlace sin autenticación permite entrar a cualquiera que lo tenga. [Guía de publicación y seguridad](docs/security.md)

### Calidad y privacidad

LUMEN conserva los originales y genera las copias en el destino. El navegador carga miniaturas para navegar y previsualizaciones para enfocar. **Resolución completa** abre una copia derivada a tamaño completo. Los derivados públicos excluyen EXIF, GPS, XMP y nombres de archivo de origen.

| Opción | Cuándo usarla |
| --- | --- |
| `--sizes 256 640 2048` | Ajusta el lado largo de miniaturas y vistas previas. |
| `--include-date` · `--include-camera` | Publica el día de captura o el modelo de cámara si existen en los metadatos. Con fecha, Cuadrícula ordena las fotos cronológicamente. |
| `--metadata-report private/coleccion.json` | Guarda un informe fuera del sitio exportado. |
| `--keep-originals` | Incluye los archivos intactos con sus metadatos, incluido GPS si existe. |

### Filtrar por personas

El filtro local **Personas** lee etiquetas de rostro en archivos auxiliares `.xmp` junto a las fotos. La beta admite los esquemas de regiones MWG y Microsoft Photo y está probada con digiKam. El lector funciona con archivos compatibles de cualquier origen sin requerir digiKam instalado.

Habilita un álbum local y abre el visor con su clave de sesión. **Filtros → Persona** aplica la selección en las tres vistas. Los nombres quedan fuera de la colección publicada. [Formatos compatibles y guía de configuración](docs/guides/digikam.md)

## Estado de la beta

Share se centra en exportar carpetas seleccionadas. La biblioteca persistente, la búsqueda semántica, RAW, HEIC, vídeo e Immich están en el roadmap. Queda medir el rendimiento con miles de fotos y verificar la experiencia en teléfonos físicos. [Roadmap](docs/roadmap.md) · [Cambios](CHANGELOG.md)

Para bibliotecas grandes, el siguiente paso propuesto es indexar localmente los metadatos y las personas. Así se pueden reutilizar las etiquetas que ya existen y leer solo los archivos que cambien. [Evolución del catálogo](docs/roadmap.md#metadatos-y-personas)

## Desarrollo y créditos

El visor deriva de [VisualAtlas](https://github.com/beneb85/visual-atlas), de beneb85 y sus colaboradores. Deivis44 mantiene LUMEN. El repositorio conserva el aviso del proyecto original y las licencias de Three.js y Manrope. [Procedencia](docs/development/provenance.md) · [Licencia MIT](LICENSE) · [Avisos](NOTICE)

- [Arquitectura](docs/architecture/overview.md) y [entorno de desarrollo](docs/development/setup.md)
- [Contribuir](CONTRIBUTING.md) y [preparar una release](docs/development/releases.md)
