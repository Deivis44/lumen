# ADR-002 · Separar biblioteca y publicación

**Estado** · Adoptado.

**Contexto** · Una foto autorizada y su copia publicada tienen permisos y metadatos distintos.

**Alternativas** · Servir la carpeta privada con reglas de acceso, o construir una salida independiente por colección.

**Decisión** · Generar copias con nombres sintéticos, manifiesto público e inventario verificable. Servir el conjunto exacto desde loopback. El informe privado y los originales fuente residen fuera.

**Consecuencias** · El sitio se puede mover y el origen puede desmontarse después de exportar. Crear una colección consume espacio de disco. Antes de abrir un túnel se requiere aprobar su inventario.
