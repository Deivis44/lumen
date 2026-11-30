# Roadmap UI/UX de LUMEN

**Propuesta del 28 de noviembre de 2026** · Base `eea5301` · [Benchmarking](benchmarking.md).

## Dirección de producto

Una persona que abre una colección debe poder orientarse, descubrir una foto, verla con atención y volver al lugar desde donde venía. **Explorar** ofrece profundidad y movimiento. **Constelación** ayuda a leer el conjunto con un criterio visible. **Cuadrícula** facilita localizar y recorrer fotos. El detalle debería ser reconocible en los tres recorridos y conservar su relación con el punto de origen. La selección múltiple y la publicación pertenecen al contexto del propietario.

La identidad se construye con fotografía, ritmo, espacio, tipografía y una marca discreta. El vidrio separa acciones del fondo donde aporta legibilidad. Las fotos son superficies casi rectas y conservan proporción, orientación y color. Se probará el acabado sobre fotografías claras, oscuras, verticales y panorámicas, en ambos temas.

## P0 · Línea base y fluidez de cámara

### Medición

1. Registrar recorridos repetibles con la colección local de 74 fotos y con sets de 300, 1.000 y 10.000 imágenes sintéticas o licenciadas. Comparar las mismas dimensiones, formatos y distribución.
2. Probar el portátil con aceleración real y un Android físico. Usar 60 Hz como referencia e incluir una pantalla de mayor refresco o un reloj simulado para la prueba de independencia temporal. La emulación comprueba tamaños, eventos y fallback.
3. Medir arranque en frío, reentrada con caché y uso sostenido de arrastre, rueda, trackpad, pinza, enfoque, retorno y cambio de modo. Repetir al menos tres veces por configuración con resolución, DPR, backend gráfico, red y commit registrados.
4. Registrar tiempo hasta la primera imagen visible e interactuable, mediana, p95 y p99 de cuadro en movimiento, latencia de evento a actualización si está instrumentada, tareas largas, transferencias y texturas residentes. Usar `renderer.info` para conteos. Estimar bytes de texturas desde sus formatos y dimensiones. Medir GPU por separado cuando el entorno tenga temporizador compatible. [Antecedentes](../development/progress.md)

**Metas iniciales propuestas.** Para 74 fotos, p95 inferior a 20 ms durante navegación en el portátil a 60 Hz y a 33,3 ms en Android con calidad adaptada. Conservar los registros que ya sean mejores. Los lotes grandes sirven para fijar presupuestos posteriores. Al medir, incluir cuadros perdidos aunque la integración de cámara acote sus pasos.

### Controlador

- Convertir suavizado y decaimiento a tiempo real. Para conservar el carácter a 60 Hz, reemplazar el factor por cuadro `a60` por `α(dt) = 1 − (1 − a60)^(dtMs / 16,667)`. Integrar el desplazamiento en unidades por segundo e inicializar reloj y estado de gestos al volver de una pestaña suspendida.
- En el enfoque actual, un factor `0,055` deja alrededor de un 5 % del trayecto tras 53 cuadros con objetivo fijo. En ese modelo ideal son aproximadamente 0,44 s a 120 Hz, 0,89 s a 60 Hz y 1,77 s a 30 Hz. Separar este efecto de tirones por textura, red o composición. El vuelo Bézier existente sí avanza con tiempo y sirve de comparación. [Bucle actual](../../index.html#L4738)
- Normalizar `WheelEvent.deltaMode` y calibrar pasos de rueda, trackpad y pinza. El panorama sigue al puntero mientras se arrastra. La inercia entra al soltar. Limitar velocidad y medir distancia de frenado. Probar posteriormente zoom anclado al puntero o al punto medio de pinza con un plano de referencia si no hay una foto bajo el gesto.
- Evaluar Pointer Events y captura del puntero, con limpieza al perder foco o recibir `pointercancel`. Mantener umbrales de clic y arrastre. Los atajos de cámara no capturan flechas cuando está enfocado un control. La pinza en el detalle inspecciona una imagen. En Explorar cambia la profundidad.
- Tratar **libre**, **encuadrando**, **enfoque** y **retorno** como estados de cámara. Un arrastre significativo cancela el vuelo desde la posición visible. Un toque mantiene su intención de seleccionar. Registrar la posición de retorno una vez. Preservar la foto activa al cambiar de modo cuando esté disponible.
- Llevar `prefers-reduced-motion` al canvas. Quitar la deriva ambiental y ofrecer encuadres breves o directos. La cuadrícula y una lista DOM operable con teclado dan acceso al mismo conjunto. [Movimiento por interacción](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) · [Foco visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)

**Alternativas.** Ensayar primero suavizado exponencial, que conserva el perfil de movimiento con pocas dependencias. Un resorte críticamente amortiguado ofrece más control si se necesita, a costa de ajuste adicional. Un paso fijo puede ayudar si se detecta inestabilidad con intervalos irregulares. Todo cabe en el controlador actual.

**Aceptación.** Reproducir una misma secuencia a 30, 60 y 120 Hz. Usar como tolerancia inicial ±10 % para tiempo de asentamiento y ±15 % para distancia de frenado. Verificar interrupción a mitad de vuelo, retorno, Escape, rotación de móvil y que un selector abierto no mueva la cámara. Probar tacto en dispositivo físico.

## P0 · Vidrio, fotografía y marca

| Elemento | Propuesta | Cómo comprobarla |
| --- | --- | --- |
| Controles | Reservar vidrio con desenfoque de 8–12 px, como rango inicial, para la navegación principal y el panel activo. Dock, pistas y controles secundarios pueden usar un fondo translúcido sin filtro. Mantener un borde fino funcional. | Comparar contraste en ambos temas con fotos de luminosidad variable. Evaluar p95 de cuadro al activar y desactivar el filtro durante el mismo recorrido. Mantener alternativa sin filtro en pantallas táctiles y un fondo sólido con transparencia reducida. |
| Fotos de cuadrícula y detalle | Comparar un radio de 0–3 px frente a los 13 px de la cuadrícula actual. El diálogo sí puede conservar su propio radio. Mantener `object-fit: contain` para inspección y panorámicas. | Verificar verticales, panorámicas y transparencias sin pérdida de contenido. Evaluar la diferencia en móvil y escritorio. |
| Planos 3D | Comparar esquina recta sin máscara frente a una máscara compartida de 1–2/128. La actual usa 6/128. | Revisar aliasing, aspecto durante foco, hit test cerca del borde y coste de muestreo. La foto debe conservar proporción, orientación y color. |
| Marca | Comparar un wordmark LUMEN con espaciado óptico frente al mismo wordmark con un monograma angular monocromático. Si el monograma funciona, derivar de él el favicon. El nombre de la colección recibe más jerarquía. | Revisar el símbolo a 16 y 24 px, temas claro y oscuro y títulos largos. Hacer inequívoca la acción **Encuadrar** y comprobar que la marca no roba atención ni añade controles redundantes. |
| Microinteracciones | Usar cambios breves de tinta, contorno u opacidad para hover, foco y selección. Mantener tamaño de foto y posición de controles al apuntar. | Probar toque, ratón y teclado. Estado activo visible sin depender solo del color. Objetivo táctil de diseño de 44 px donde el espacio lo permita. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) |

**Alternativas y riesgo.** Una base translúcida sin filtro tiene un coste y contraste más previsibles. El vidrio sobre un canvas en movimiento exige medir la composición. Evitar cambiar opacidad o filtro en cada cuadro, y evitar añadir un recurso por foto para conseguir un borde. Mantener Satoshi opcional para el sitio propio y Manrope OFL para el proyecto. [Estilos actuales](../../viewer/share.css) · [Fuentes](../../README.md#tipografía)

## P0 · Densidad, red y memoria

- Priorizar la foto en foco, miniaturas legibles y planos visibles que permanecerán. Mantener el límite actual de solicitudes como punto de partida. Añadir histéresis en los cambios de nivel de detalle para que un movimiento corto no recargue las mismas fotos. Los resultados tardíos no sustituyen la foto seleccionada posterior.
- Usar presupuesto de bytes y referencias compartidas entre planos. Desalojar LRU fuera de vista y proteger las texturas del foco y de las fotos visibles. Una textura RGBA8 de 256 × 256 equivale a 0,25 MiB base y unos 0,33 MiB con una cadena completa de mipmaps. Una de 2048 × 2048 son 16 MiB base. Son estimaciones de textura decodificada. WebP ahorra transferencia y no elimina ese coste de GPU.
- Sustituir el corte por índice de manifiesto por relevancia de pantalla y ajustar el culling según perfil. Evitar recorrer todos los planos si el coste lineal aparece en la traza. Probar instancias o atlases solo si la evidencia apunta a llamadas de dibujo o cambios de textura. Un renderer de puntos distal puede evitar fotos ilegibles y no reemplaza el foco fotográfico. [PixPlot, Galaxy Nodes y Embedding Atlas](benchmarking.md)
- Conservar los niveles actuales de 256, 640 y 2048 px y la copia completa bajo acción explícita. Evaluar teselas solo para archivos muy grandes o zoom profundo, si se justifica el coste de exportarlas. Evitar ajustar DPR en cada cuadro. Si se introduce adaptación, usar histéresis y comprobar que la calidad puede recuperarse.

**Aceptación.** En recorridos repetidos, la memoria estimada se estabiliza. No se producen ráfagas de re-solicitudes al atravesar regiones ni fotos inaccesibles por el orden del manifiesto. Comparar primera foto, p95, bytes y legibilidad a distancia. Un perfil escritorio que empeore el tacto requiere variantes separadas o reversión del cambio.

## P1 · Continuidad, detalle y selección

1. **Estado compartido.** Separar foto activa, selección múltiple, filtros y cámara. Compartir IDs de la publicación entre los modos, con URL para el estado publicable y almacenamiento local para preferencias. La estabilidad de un enlace entre reexportaciones depende de garantizar primero IDs persistentes.
2. **Filtros coordinados.** Un lugar para criterio, fichas activas, recuento y reset. Constelación muestra por qué agrupó y devuelve a la última foto si permite el filtro. En móvil, usar un panel inferior limitado por teclado, altura útil y safe areas. Si el filtro deja cero fotos, ofrecer una salida clara.
3. **Inspección común.** Partir del diálogo actual, medir pinch, pantalla completa, cambios rápidos y restauración de posición. Evaluar PhotoSwipe cargado al abrir el detalle si mantener el zoom nativo cuesta más. Conservar proporciones, teclado, fallback de enlace y la copia completa explícita. [PhotoSwipe](https://photoswipe.com/getting-started/)
4. **Metadatos.** Dimensiones y acciones fotográficas primero. El inspector secundario muestra fecha, cámara y otros campos autorizados. Los valores inferidos y ausentes se distinguen. **Copia a resolución completa** y **Original intacto** son acciones diferentes.
5. **Selección.** Modo explícito de selección múltiple con recuento, quitar elemento y limpiar. Shift selecciona rango solo en un orden definido. En móvil, un modo explícito separa selección de tocar para enfocar. Conservar ID al filtrar y mostrar cuántos seleccionados quedan fuera de la vista.

**Aceptación.** El usuario encuentra las mismas fotos filtradas en los tres modos, abre una foto solo con teclado o tacto, la inspecciona y vuelve al mismo contexto. Sin WebGL sigue accediendo al detalle. Un filtro puede ocultar una foto, mientras que un cambio de vista preserva la intención del usuario.

## P2 · Relaciones y publicación

- Probar **Ver relacionadas** con paleta y fecha autorizada antes de añadir modelos. Mostrar pocas coincidencias con el motivo del vínculo y una salida al universo. Después, si aporta utilidad, evaluar vecinos sobre embeddings originales e indexación local. Versionar el extractor y tratar la reducción dimensional como disposición visual. [Referencias comparadas](benchmarking.md)
- Renderizar aristas de la selección y el trayecto activo. Precalcular posiciones o calcular un vecindario pequeño aparte del render. Evaluar un motor de fuerzas solo si mejora esa lectura y conserva respuesta. Exportar exclusivamente relaciones admitidas para la colección.
- Diseñar publicación para el propietario con selección, resumen de fotos y resolución, revisión de metadatos, vista previa, enlace y estado de acceso. Contraseña, caducidad y revocación requieren verificar autorización en servidor para manifiesto y archivos. Usar las referencias de flujo sin trasladar la complejidad del panel al visitante. [Immich](https://docs.immich.app/features/sharing/) · [Pixieset](https://help.pixieset.com/hc/en-us/articles/115003795572-Collection-download-settings) · [Seguridad local](../security.md)
- Evaluar un proveedor Immich al necesitar biblioteca permanente y un catálogo privado. Mantener API, proceso de indexación y visor público separados. Fijar las licencias del código, modelos y datos concretos antes de integrarlos.

## Secuencia de entregas

| Orden | Entrega | Criterio de salida |
| --- | --- | --- |
| 1 | Línea base de cámara y render | Trazas comparables y prueba en móvil físico |
| 2 | Cámara por tiempo, cancelación y movimiento reducido | Tacto, rueda, teclado y retorno consistentes entre tasas de refresco |
| 3 | Vidrio localizado, fotos casi rectas y marca refinada | Contraste en ambos temas y composición sin regresión medida |
| 4 | Presupuesto de texturas y culling según perfil | Memoria estabilizada y ninguna foto inaccesible por su orden |
| 5 | Vistas coordinadas, detalle y selección | Cambiar de modo e inspeccionar sin perder contexto |
| 6 | Vecinos y publicación | Vínculos explicables y revisión de materiales antes de publicar |

Fotografía, marca y contraste pueden diseñarse después de capturar la línea base. Comparar por separado cambios de cámara y de composición para saber cuál produce una mejora o una regresión.

## Material de vidrio en Share

- La variante clara se usa en la navegación, los controles de colección y las barras flotantes. El borde recibe un reflejo localizado que responde al puntero y la selección de vista se desplaza dentro de una sola barra. La variante regular usa más opacidad en filtros y acciones del detalle para sostener la lectura. [Materiales](https://developer.apple.com/design/human-interface-guidelines/materials) · [Adopción de Liquid Glass](https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass)
- En la web se combinan CSS, un filtro de fondo y reflejos locales. La refracción y la adaptación óptica por píxel de las implementaciones nativas requieren otra evaluación de rendimiento y compatibilidad. [Óptica de Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/) · [SwiftUI](https://developer.apple.com/documentation/SwiftUI/Applying-Liquid-Glass-to-custom-views) · [AppKit](https://developer.apple.com/documentation/appkit/nsglasseffectview) · [UIKit](https://developer.apple.com/documentation/uikit/uiglasseffect)
- Movimiento reducido acorta la entrada y desactiva el reflejo que sigue al puntero. Transparencia reducida y contraste alto usan superficies sólidas. En tacto se acota el desenfoque a las barras compactas.
