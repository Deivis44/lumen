# ADR-004 · Portabilidad de la colección

**Estado** · Adoptado para Share. Contenedores pendientes.

**Contexto** · El trabajo empieza en AMD64 y podrá migrar luego a ARM64.

**Alternativas** · Exigir Docker desde el comienzo o documentar un formato de salida portable y probar contenedores al preparar la Pi.

**Decisión** · Usar Python + Pillow para generar sitios estáticos y un servidor pequeño. Mantener fuentes, informes y colecciones en volúmenes separados.

**Consecuencias** · Una colección puede trasladarse sin reprocesar imágenes. La imagen multiarch, las pruebas en ARM64 y el empaquetado umbrelOS quedan para Home Server.
