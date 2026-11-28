# ADR-005 · Acceso a fotos mediante proveedor local

**Estado** · Adoptado para Share.

**Contexto** · El visor debe aceptar fotos de distintas fuentes en el futuro y funcionar con datos locales hoy.

**Alternativas** · Consultar el almacenamiento desde el visor o separar el recorrido, el procesamiento y el contrato serializado.

**Decisión** · Implementar solo el recorrido local. El visor carga el manifiesto generado por Publisher. Con un segundo origen se podrá estabilizar un contrato privado de proveedor.

**Consecuencias** · Se evitan conectores y abstracciones vacías durante Share. Un futuro ImmichProvider administrará permisos y credenciales en el backend.
