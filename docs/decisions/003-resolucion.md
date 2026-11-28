# ADR-003 · Resolución progresiva

**Estado** · Adoptado.

**Contexto** · Las texturas de navegación deben cargar rápido y el usuario necesita inspeccionar píxeles a máxima resolución.

**Alternativas** · Una sola textura por foto o diferentes archivos por nivel.

**Decisión** · Producir miniaturas y previsualizaciones de 256, 640 y 2048 px como valores iniciales. El enfoque solicita 640 px y puede elevar a 2048 px en escritorio. Abrir la copia de dimensiones completas requiere un clic. El original intacto es un enlace distinto y optativo.

**Consecuencias** · Las tarjetas conservan la proporción y la GPU recibe texturas moderadas. Se paga almacenamiento adicional. Las copias se orientan, se pasan a sRGB cuando se puede y pierden los metadatos fuente. HDR y RAW quedan fuera de la primera versión.
