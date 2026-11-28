# ADR-001 · Reutilizar VisualAtlas

**Estado** · Adoptado para Share.

**Contexto** · El sistema original ya ofrece navegación, enfoque 3D, agrupación y filtros. La revisión fijada está registrada en NOTICE.

**Alternativas** · Reescribir el visor, editar archivos copiados durante cada exportación sin controlar su comportamiento, o implementar un modo Share sobre el visor existente.

**Decisión** · Mantener el motor y añadir un inicio de colección, con empaquetado local de Three.js y una cuadrícula de respaldo.

**Consecuencias** · El HTML original sigue siendo grande y conserva código inactivo de archivos externos. Los puntos de empaquetado se comprueban al exportar. La separación interna del visor se hará cuando una necesidad concreta la justifique.
