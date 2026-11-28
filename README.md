# LUMEN Share v0.1

Explora una selección de tus fotografías en el espacio 3D de VisualAtlas. LUMEN genera una colección web por carpeta, con miniaturas, enfoque progresivo y una vista en cuadrícula. El visitante abre la colección en su navegador.

Versión personal mantenida por Deivis44, derivada del visor VisualAtlas de beneb85 y sus colaboradores. [Proyecto original](https://github.com/beneb85/visual-atlas) · [Procedencia y atribución](docs/development/provenance.md)

## Inicio local

Necesitas Linux, Python 3.10+ y Pillow. Si tu sistema ya incluye Pillow, compruébalo con `python -c 'from PIL import Image; print(Image.__version__)'`. Si necesitas instalarlo, consulta la [guía de desarrollo](docs/development/setup.md). Node.js es opcional y se usa para verificar el JavaScript.

Ejecuta estos comandos desde la raíz del repositorio.

```bash
python -m lumen_share export \
  --source "/ruta/a/las/fotos-seleccionadas" \
  --output "$PWD/exports/mi-dia" \
  --title "Mi día"
python -m lumen_share serve "$PWD/exports/mi-dia" --port 8080
```

Abre [127.0.0.1:8080](http://127.0.0.1:8080/). Arrastra para desplazarte, usa la rueda o pinza para avanzar y toca una foto para enfocarla. El selector superior alterna **Explorar**, **Constelación** y **Cuadrícula**. El tema **Sistema**, **Claro** u **Oscuro** se guarda en el navegador. Usa **Filters** para filtrar y **Resolución completa** para abrir la copia al tamaño original. La cuadrícula también funciona sin WebGL. Pulsa Ctrl+C en la terminal del servidor para detenerlo.

Se recorren las subcarpetas visibles y se aceptan JPEG, PNG y WebP estáticos. El destino debe ser nuevo y estar separado de la fuente. Una foto admitida que no pueda procesarse detiene la exportación. Los archivos con otras extensiones se omiten.

- Por defecto se publican dimensiones, proporciones y colores calculados. Las copias públicas pierden EXIF, GPS y nombres de origen.
- `--include-date` añade el día de captura solo si existe en EXIF. `--include-camera` añade el modelo. `--metadata-report private/mi-dia.json` crea un informe privado separado.
- La copia a resolución completa conserva las dimensiones después de aplicar la orientación. Para fotografías opacas se codifica como JPEG y para fotografías con transparencia como PNG.
- `--keep-originals` añade un enlace separado a los archivos intactos. Úsalo solo con autorización para compartirlos, incluidos sus metadatos personales.
- `--sizes 256 640 2048` ajusta el lado largo de las tres previsualizaciones. Las fotos pequeñas conservan su tamaño.

## Compartir por HTTPS

1. Revisa la colección y su inventario exacto con `python -m lumen_share inventory exports/mi-dia`.
2. Con la colección aprobada y el servidor local activo, instala [cloudflared](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/) y abre otra terminal.
3. Ejecuta `cloudflared tunnel --url http://127.0.0.1:8080` y prueba el enlace HTTPS antes de compartirlo.

El enlace sin autenticación permite acceso y descarga a cualquier persona que lo obtenga. Ctrl+C en la terminal de cloudflared revoca el acceso por ese túnel. La laptop debe permanecer encendida, despierta y conectada. Las copias ya descargadas permanecen en los equipos de los visitantes. [Documentación de Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)

Puedes copiar la carpeta exportada a otro equipo para servirla con el mismo comando. Consulta [Seguridad](docs/security.md) para Tailscale Funnel y [Progreso](docs/development/progress.md) para resultados y limitaciones.

## Alcance y atribuciones

Esta versión funciona con carpetas. La biblioteca persistente, Immich, Docker multiarch, Raspberry Pi, RAW/HEIC, video y análisis con modelos quedan para fases posteriores. La fase Share procesa localmente y sirve los recursos del visor desde la misma colección.

El motor visual proviene de VisualAtlas por beneb85 y sus colaboradores. El proyecto original declara MIT para su código. Los avisos y las licencias acompañan cada exportación. [VisualAtlas](https://github.com/beneb85/visual-atlas) · [Atribuciones](NOTICE) · [Auditoría](docs/development/audit.md)

El [mapa de diseño y funciones](docs/design.md) compara las herramientas de referencia y ordena las siguientes mejoras.
