# Probar Personas con digiKam

El piloto lee los nombres de regiones de rostro de archivos XMP junto a copias de una colección. Una foto puede contener varias personas. El filtro de una persona se combina con color, orientación, fecha y cámara. Se conserva al navegar en la misma pestaña.

## Qué archivos admite la beta

XMP representa metadatos en RDF/XML. Un archivo auxiliar o *sidecar* guarda esos datos junto a la foto y permite etiquetarla sin editar la imagen. LUMEN admite regiones MWG marcadas como `Face` y regiones Microsoft Photo con `PersonDisplayName`. El lector usa el nombre para filtrar y admite tanto `photo-00001.jpg.xmp` como `photo-00001.xmp`. [Especificación XMP de Adobe](https://github.com/adobe/xmp-docs/blob/master/Specifications.md)

digiKam es la primera herramienta validada de extremo a extremo. Para probar una exportación de otra herramienta, conserva los nombres de las copias y verifica que sus sidecars incluyan las regiones compatibles. La beta requiere sidecars separados. El XMP incrustado, las etiquetas generales y los catálogos internos quedan fuera del flujo actual.

## Preparar el álbum

1. Exporta una colección y copia los archivos de su carpeta `full/` a un directorio local nuevo fuera de la exportación. Conserva los nombres `photo-00001.jpg` o `photo-00001.png` para que LUMEN pueda encontrar la foto correspondiente.
2. En **Settings → Configure digiKam → Collections**, registra la carpeta como colección local. Si quieres un álbum hijo, registra su carpeta padre.
3. En **Metadata → Behavior**, activa **Face Tags (including face areas)**. En **Sidecars**, selecciona **Write to XMP sidecar only**. Confirma las etiquetas en la vista People y escribe los metadatos pendientes en los archivos del álbum. Las sugerencias sin confirmar se tratan en digiKam antes de la exportación. [Configuración de metadatos](https://docs.digikam.org/en/setup_application/metadata_settings.html) · [Vista Personas](https://docs.digikam.org/en/left_sidebar/people_view.html)

## Abrir la vista local

```bash
mkdir -p private
python -c 'from pathlib import Path; import secrets; p=Path("private/people.key"); p.touch(mode=0o600, exist_ok=False); p.write_text(secrets.token_urlsafe(32))'
python -m lumen_share serve exports/mi-dia --port 8080 \
  --people-album /ruta/al/album-local --people-key-file private/people.key
```

En otra terminal abre la dirección local con el texto del archivo de clave en el fragmento `#people=…`. En Linux también puedes abrirla con este comando.

```bash
xdg-open "http://127.0.0.1:8080/#people=$(cat private/people.key)"
```

Al abrir la vista, LUMEN retira la clave de la barra de direcciones y la guarda solo para la sesión de esa pestaña. Abre **Filtros → Persona**. Recarga la página cuando digiKam escriba etiquetas nuevas.

Esta vista está pensada para la laptop. Para publicar una colección, usa el comando `serve` sin los argumentos de Personas. Los XMP, los nombres y la clave permanecen fuera de la exportación y no forman parte de su inventario.
