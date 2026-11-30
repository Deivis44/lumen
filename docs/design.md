# Diseño y evolución de LUMEN

LUMEN puede organizarse en tres recorridos. En **Explorar** uno se mueve y descubre imágenes. **Constelación** agrupa por atributos y ayuda a leer el conjunto. **Cuadrícula** permite encontrar una foto rápidamente y funciona en equipos sin WebGL. Al abrir una foto, el paso siguiente debería ser verla con comodidad y recorrer sus vecinas. El enfoque está disponible en el espacio 3D y la cuadrícula tiene un visor de detalle con anterior y siguiente. El cierre del visor devuelve el foco a la miniatura. Quedan pendientes el zoom táctil de detalle, la pantalla completa y el estado compartido de selección entre vistas.

Los filtros se conservan al cambiar entre los dos modos 3D y la cámara encuadra la nueva disposición. La cuadrícula es un documento ligero y todavía tiene sus propios controles. La preferencia de tema se guarda en el navegador y se comparte entre las tres vistas del mismo sitio.

## Referencias de producto

| Herramienta | Qué vale la pena estudiar | Aplicación en LUMEN |
| --- | --- | --- |
| VisualAtlas | Movimiento espacial, campo continuo, foco y agrupaciones con pocas acciones visibles | Conservar la entrada 3D y hacer explícitos los modos y la agrupación activa. [VisualAtlas](https://github.com/beneb85/visual-atlas) |
| PicArrange y PixPlot | Clasificación por color y contenido, búsqueda desde una imagen y distribuciones espaciales que se calculan de antemano | Probar similitud desde una foto, procesamiento incremental y constelaciones semánticas con explicaciones. [PicArrange](https://visual-computing.com/projects/picarrange/tutorial-en) · [Implementación de PixPlot en Surprise Machines](https://github.com/rodighiero/surprise-machines) |
| Immich | Búsqueda contextual, OCR, cámara, fecha, ubicaciones y personas. Álbumes compartidos y control sobre el enlace | Integrar en el futuro como fuente privada. Añadir filtros combinables y un flujo de compartir que muestre su alcance. [Búsqueda](https://docs.immich.app/features/searching/) · [Compartir](https://docs.immich.app/features/sharing/) |
| PhotoPrism | Filtros combinables y agrupación de variantes en pilas | Separar duplicados, versiones y ráfagas de las relaciones semánticas. Mostrar cuántas variantes tiene cada grupo. [Filtros](https://docs.photoprism.app/user-guide/search/filters/) · [Pilas](https://docs.photoprism.app/user-guide/organize/stacks/) |
| Ente | Enlaces de álbum con contraseña y caducidad, galería para visitantes y presentación | Usar como referencia para la vista previa de lo que se comparte, el estado del enlace y una futura presentación. [Compartir álbumes](https://help-content.ente.io/help/photos/features/sharing-and-collaboration/public-links) |
| Piwigo | Álbumes, organización y permisos por grupos | Tomar su patrón de permisos como referencia cuando exista una biblioteca con varios usuarios. [Funciones](https://piwigo.org/features) · [Grupos](https://doc.piwigo.org/managing-users/user-groups/) |
| PhotoSwipe y OpenSeadragon | Lightbox con imágenes adaptativas y carga diferida, y zoom profundo por teselas | Evaluar PhotoSwipe para el detalle común y reservar OpenSeadragon para panoramas, escaneos o archivos muy grandes. [PhotoSwipe](https://photoswipe.com/getting-started/) · [OpenSeadragon](https://openseadragon.github.io/) |

## Dirección visual

El 3D mantiene el espacio y el movimiento. Los controles usan superficies redondeadas de alta opacidad, iconos pequeños junto a texto y un acento suave para marcar la selección. El tema claro usa un fondo mineral y el oscuro un gris grafito. El sistema tipográfico usa una sola familia variable. La vista propia admite Satoshi y el proyecto distribuye Manrope con su licencia. Los colores de las fotos se mantienen al cambiar de tema. La interfaz admite foco visible con teclado y concentra el efecto de vidrio en las barras y paneles pequeños. La escena se mantiene nítida. En pantallas táctiles y preferencias de transparencia reducida se omite el filtro de fondo. Una sola máscara compartida redondea ligeramente las esquinas de las fotos 3D.

Usa HTML y CSS con tokens para los controles del visitante. Los tres modos necesitan enlaces, un selector y estados CSS. Para una interfaz administrativa más amplia, evalúa componentes individuales de Web Awesome con recursos locales. Lucide puede aportar un conjunto de iconos coherente si crece el número de acciones. Para el detalle fotográfico, un módulo especializado cargado al abrir la foto evita añadir su coste al arranque del universo. [Web Awesome](https://webawesome.com/docs/) · [Licencia de Lucide](https://lucide.dev/license) · [Carga diferida en PhotoSwipe](https://photoswipe.com/getting-started/)

## Prioridades de implementación

| Prioridad | Entregable | Prueba de salida |
| --- | --- | --- |
| 1 | Presupuesto de texturas y medición en móvil. Tras cargar por visibilidad, liberar texturas que salen de uso sin parpadeos ni recargas constantes | Medir solicitudes iniciales, tiempo a primera miniatura, tiempo de frame p95 y texturas residentes con 100, 1.000 y 10.000 imágenes. Comprobar que la memoria se estabiliza al navegar varias regiones |
| 2 | Completar el visor de detalle común con pinza, pantalla completa y enlace a una foto | Abrir una foto desde cualquiera de las vistas, inspeccionarla y volver a la misma posición |
| 3 | Filtros compartidos entre vistas, línea temporal y álbumes | Mantener el mismo conjunto filtrado y la selección al alternar vistas. Hacer legibles los estados sin resultados |
| 4 | Flujo de publicación con selección, resumen de metadatos, copia de enlace y estado de acceso | Distinguir de forma verificable los archivos incluidos, los permisos y la caducidad. Verificar autorización en cada petición |
| 5 | Constelaciones explicables, similares, personas y búsqueda | Indicar qué atributos conectan cada foto y mantener toda la experiencia disponible sin inferencia en el navegador |

La lista de miniaturas residentes todavía puede crecer con la exploración. La carga por visibilidad reduce el arranque, mientras que un presupuesto de memoria necesita una medición separada. La CPU del navegador todavía actualiza los nodos del layout. Compara primero trazas de CPU/GPU y aplica virtualización espacial, LRU o instanciación donde aparezca el coste.
