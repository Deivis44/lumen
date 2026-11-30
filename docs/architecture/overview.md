# Arquitectura de Share

La CLI recibe una carpeta que el dueño seleccionó para una colección. El proveedor local recorre esa carpeta en solo lectura. Processing calcula los derivados y extrae EXIF. Publisher selecciona los metadatos autorizados, asigna IDs sintéticos y escribe un sitio autónomo. El servidor valida contra su inventario y escucha en loopback. El navegador carga el manifiesto JSON y renderiza mediante Three.js.

```text
Carpeta seleccionada → provider.py → processing.py → publisher.py → exportación
                                        │                            │
                                        └─ informe privado opcional  └─ servidor → navegador
```

- `lumen_share/provider.py` selecciona archivos regulares por extensión con descriptores de directorio.
- `lumen_share/processing.py` produce píxeles orientados, color y metadatos derivados.
- `lumen_share/publisher.py` prepara el sitio en una carpeta temporal y lo mueve al destino tras la validación. Su manifiesto público solo referencia nombres relativos generados.
- `lumen_share/server.py` verifica y sirve archivos exactos. El túnel externo encapsula ese servidor.
- `lumen_share/people.py` asocia regiones de rostro de sidecars XMP con IDs sintéticos. En modo local, el visor consulta esta asociación por separado con una clave de sesión.
- `index.html` conserva la base visual de VisualAtlas, con una ruta de inicio para colecciones. El modo Share integra el visor exportado con la versión local de Three.js en `viewer/vendor/`.

Los originales, los informes privados y las salidas web permanecen separados del código. El visor conoce el manifiesto. El contrato futuro de biblioteca se diseñará cuando exista un segundo consumidor.

Consulta [los ADR](../decisions/) y la [política de publicación](../security.md).
