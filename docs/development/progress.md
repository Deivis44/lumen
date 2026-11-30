# Progreso

## 28 de noviembre de 2026 · Share v0.1

- Se preparó un clon local independiente y la rama `feat/lumen-share-v0.1` basada en VisualAtlas `3be5e73`. GitHub confirmó la sesión de Deivis44. El remoto original se llama `upstream`. El clon anterior y su lockfile sin seguimiento se preservaron.
- En `lumen_share/` se añadieron proveedor, procesamiento, exportación, inventario y servidor de loopback. En `index.html` y `viewer/vendor/` se adaptó el visor y se incorporó Three.js local. Se desactivó el despliegue automático de Pages heredado.
- Prueba de referencia en Chromium con VisualAtlas, importación sintética y 480 × 320 en IndexedDB. La raíz del servidor heredado mostró un directorio. Consulta la [auditoría](audit.md) para detalles.
- Seis pruebas automatizadas pasaron, incluyendo orientación, EXIF/GPS, colores, transparencia, original íntegro optativo, JPEG de varios fotogramas, error de exportación sin salida parcial e inventario y acceso HTTP.
- Exportación con Pillow 13.0.0 en CachyOS x86-64. Tres imágenes sintéticas, 0,34 s y 1,3 MiB. Treinta, 2,56 s y 4,1 MiB. Set real de 74, 34,61 s y 317 MiB, de los que 478 KiB corresponden a miniaturas. Se cotejó antes y después SHA-256 de los 74 archivos fuente. Se verificaron 296 derivados sin EXIF/XMP, con límites de tamaño y 74 copias en dimensiones completas.
- El primer lote real reveló JPEG MPO con un fotograma auxiliar en cada foto. El procesador exporta el fotograma primario. Los 21 MOV no se procesaron. Las copias se entregan en sRGB.
- Chromium confirmó WebGL, agrupación, filtros y foco progresivo en las tres colecciones. Los filtros de fecha y cámara se probaron con EXIF sintético. La selección real excluye esos campos. La copia enfocada de muestra abrió en 4608 × 3456. Se comprobó que los recursos HTTP se pidieron al propio origen.
- Chromium en emulación táctil de 412 px mostró las colecciones. Con WebGL bloqueado, el visor redirigió a la cuadrícula y mostró las 3, 30 y 74 tarjetas esperadas.
- Cloudflared 2026.11.2 se instaló en el perfil local tras verificar SHA-256. Con aprobación del dueño se inició Quick Tunnel para el inventario de 304 archivos de la colección real. Chromium abrió la URL pública en 3D, en emulación táctil y con el respaldo sin WebGL. Desde el portátil, las respuestas HTTPS de portada, cuadrícula, visor, manifiesto, miniatura y una copia completa coincidieron por SHA-256 con los archivos locales. Se obtuvieron 404 para rutas privadas, listados y fotos fuera del inventario. La prueba HTTPS se hizo desde el propio portátil a través de Cloudflare. Falta una prueba desde otra red.
- Tailscale está instalado y su daemon no estaba activo. Se conserva como alternativa documentada. El túnel Cloudflare se dejó activo para compartir la colección.
- Quedan pendientes las pruebas de ARM64 y Docker, la auditoría del historial antes de publicarlo, el caché persistente, las bibliotecas grandes, la medición de FPS en hardware real y las pruebas en un teléfono Android físico.

## 28 de noviembre de 2026 · Visor personal

- Se añadió una barra común para Explorar, Constelación y Cuadrícula, con tema claro, oscuro o del sistema. Se verificó navegación por historial, acceso directo a Constelación, persistencia entre vistas y respaldo sin WebGL en Chromium.
- Se limitaron a seis las solicitudes de miniaturas en vuelo y se presentan texturas según visibilidad y tamaño proyectado. También se omite la variante grande durante el enfoque si tiene las mismas dimensiones que la previsualización. En la cuadrícula las miniaturas se decodifican de forma asíncrona y se limita el trabajo fuera de pantalla.
- Tres corridas con la misma colección sintética de 300 imágenes en Chromium, caché desactivada y ventana de 1100 × 740. A los 1,6 s después de que el visor declaró listo el manifiesto, la versión anterior había pedido 300 miniaturas y la nueva 95 en cada corrida. El resultado mide solicitudes iniciales. Las texturas visitadas todavía pueden acumularse durante una sesión larga.
- Se probó la barra en emulación táctil a 360 px, la persistencia del tema, los tres modos y la cuadrícula de respaldo. Quedan por medir memoria y FPS en un dispositivo físico y colecciones de miles de fotos.
- Se preparó una vista previa local de las 74 fotos con la UI actualizada. Los HTML y JavaScript de la colección publicada conservan sus hashes. Consulta [Diseño](../design.md) para las siguientes prioridades.
- Se preparó una instantánea independiente para el repositorio privado personal, con créditos visibles a VisualAtlas, sin historial original ni imágenes. La copia de desarrollo conserva el remoto de referencia upstream. Consulta [Procedencia](provenance.md).

## 28 de noviembre de 2026 · Refinamiento visual

- Satoshi variable se probó desde el WOFF2 oficial de Indian Type Foundry. Se obtuvo del paquete oficial y se sirve solo en la vista propia con `--satoshi`. El binario de Satoshi permanece fuera de Git. El proyecto incluye Manrope variable de 24.532 bytes bajo SIL OFL y su aviso.
- El visor usa transparencia y desenfoque solo en controles pequeños de escritorio. En pantallas táctiles conserva fondos translúcidos sin filtro, y la preferencia de transparencia reducida usa fondos sólidos. Las fotos 3D comparten una máscara de contornos suaves. Se redujo la prominencia de las capas cercanas y se ajustó el enfoque al ancho del viewport.
- La cuadrícula abre un diálogo nativo con imagen adaptativa, anterior y siguiente, cierre por teclado y restauración del foco. La copia completa solo se solicita con una acción explícita. La cuadrícula conserva enlaces sin JavaScript.
- Seis pruebas automatizadas pasaron. Chromium verificó ambos tipos de letra servidos localmente, desenfoque en escritorio y ausencia de filtro en emulación táctil de 360 px, enfoque 3D, cuadrícula de 74 fotos, teclado, respaldo sin WebGL y ausencia de solicitudes externas en la nueva vista personal. Se revisaron capturas de la escena, la cuadrícula y el detalle.
- La vista previa de diseño se activó exclusivamente en loopback. Se conservaron el inventario y los hashes del visor público anterior, y se verificó HTTP 200 en las dos vistas.

## 28 de noviembre de 2026 · Cámara y superficies del visor

- El movimiento de Share usa factores temporales con referencia de 60 Hz. Se normalizan las unidades de rueda y se cancela el encuadre automático cuando hay entrada manual. El retorno termina en la posición de destino y el foco se recalcula si cambia el tamaño de la ventana. Los selectores y campos conservan sus teclas.
- Con movimiento reducido se suprime la deriva, el enfoque y recuadre llegan directamente y los gestos manuales siguen disponibles. El modo de archivo heredado conserva sus controles.
- El vidrio de 10 px se deja en el selector de vistas y el filtro abierto de escritorio. La cuadrícula usa radios de 2 px y los planos 3D una máscara de 2/128. La marca monocromática es común al visor, cuadrícula y favicon. Satoshi permanece disponible en la vista propia.
- Tres pruebas de cámara comprobaron enfoque equivalente a los 900 ms con relojes de 30, 60 y 120 Hz, conversión de rueda y frenado. En el ensayo de frenado, las distancias fueron 27,655, 27,655 y 26,945 unidades, respectivamente. Son pruebas de integración numérica del controlador. No miden FPS físicos.
- Las seis pruebas de exportación pasaron. Chromium verificó los modos, el diálogo, el retorno de foco, el cambio de tamaño con una foto enfocada, el vidrio y el movimiento reducido emulados. También se verificaron el encuadre y la equivalencia de pasos de rueda. La vista local usa el nuevo inventario de 311 archivos. Los 304 archivos del inventario público original conservan sus rutas y el visor público respondió HTTP 200.
- Quedan por perfilar GPU, memoria de texturas y Android físico según el [roadmap de UI/UX](../design/ui-ux-roadmap.md).

## 28 de noviembre de 2026 · Vidrio y estado de los filtros

- La navegación, el selector de tema y el dock de escritorio usan vidrio con desenfoque de 17 px y un reflejo del borde superior. El panel abierto usa 14 px y un tinte más denso. Las superficies táctiles se mantienen translúcidas sin desenfoque, y la preferencia de transparencia reducida las vuelve opacas.
- El dock muestra el número de filtros activos mientras el panel está cerrado. El panel queda fuera del recorrido de teclado al cerrarse y devuelve el foco al botón cuando corresponde. El recuento de fotografías y la etiqueta accesible se muestran en español.
- Chromium verificó ambos temas, apertura con Espacio, cierre con Escape, contador, retorno del foco, 73 de 74 fotos al aplicar el filtro de prueba y restauración al limpiar. Se probaron la transparencia reducida y el ancho táctil de 360 px. La cuadrícula mantuvo radios de 2 px.
- Las seis pruebas de exportación pasaron. La vista local se actualizó con las mismas 311 rutas admitidas. El inventario de la colección pública y los hashes del visor público se conservaron. Queda medir el coste del filtro en GPU física.

## 28 de noviembre de 2026 · Actualización de la colección publicada

- Con autorización del propietario, la colección publicada pasó a la versión con vidrio reforzado, selector de tema y estado visible de los filtros. Se mantuvo el mismo Quick Tunnel y se reinició solamente el servidor de la colección para que leyera el inventario nuevo. La exportación anterior quedó disponible para revertir el cambio.
- El inventario actualizado contiene 311 archivos. Los SHA-256 de las 296 copias fotográficas coinciden con los de la publicación inicial. El manifiesto solo añadió el tamaño de la previsualización en píxeles.
- Por HTTPS se comprobaron once respuestas, incluidas la portada, la cuadrícula, el manifiesto, la fuente y dos variantes fotográficas. Todas coincidieron por SHA-256 con la exportación local. Cinco rutas ajenas al inventario respondieron 404. La prueba se realizó desde el portátil a través de Cloudflare.

## 30 de noviembre de 2026 · Órbitas, filtros y tira de fotos

- Constelación distribuye las fotos en grupos orbitales con nombre, recuento y acceso directo por color, orientación o fecha de captura disponible. El selector agrupa por mes y pasa a año cuando hay más de 18 meses distintos.
- Explorar, Constelación y Cuadrícula leen los mismos filtros desde la URL. El visor 3D oculta las fotos excluidas, encuadra las coincidencias y limita el recorrido de planos al conjunto filtrado. También se corrigió el sentido de la pinza.
- La tira de Cuadrícula abre una foto grande y permite elegir miniaturas o usar las flechas. Las exportaciones con fecha autorizada ordenan la galería por fecha y hora EXIF, con las fotos sin fecha al final. El HTML y el manifiesto solo incluyen el día.
- La entrada dibuja un planeta y sus anillos con CSS, utiliza hasta seis miniaturas existentes y se retira tras el primer cuadro. Se puede omitir y respeta el movimiento reducido. No se añadió una dependencia de animación.
- La vista previa local reutiliza 74 fotos de prueba y valida 312 archivos. Chromium verificó que el filtro de prueba redujo el conjunto a 2 fotos en las tres vistas, la selección de un grupo, la navegación de la tira y el movimiento reducido en móvil emulado a 360 px. Las seis pruebas de exportación y las pruebas de cámara pasaron. Queda medir rendimiento con GPU física y bibliotecas grandes.

## 30 de noviembre de 2026 · Preludio y constelaciones con profundidad

- La primera visita a Explorar muestra una carpeta de vidrio con hasta seis fotos en una órbita elíptica. Después de que el visor dibuja su primer cuadro, las miniaturas vuelan a las posiciones proyectadas de esas mismas fotos. La escena revela el resto de la colección al terminar.
- El preludio se puede omitir y el navegador recuerda la primera visita por colección. Las recargas, los enlaces directos a vistas o filtros y el movimiento reducido usan la carga breve. Solo la primera visita animada solicita las miniaturas del preludio.
- Constelación coloca cada grupo dentro de un volumen esférico sin contornos. La cámara encuadra los grupos dentro del espacio disponible encima de los controles.
- Se verificaron las fases de la entrada, la omisión, la recarga, el encuadre de grupos y el movimiento reducido en Chromium. La vista previa conserva las 74 fotos y valida los 313 archivos del inventario. Pasaron las pruebas de exportación, servidor y cámara.

## 30 de noviembre de 2026 · Interior de las esferas y zoom fotográfico

- La introducción se puede repetir desde el botón junto al título o con `?intro=1`. El parámetro se consume al abrir y la opción de movimiento reducido sigue vigente.
- Desde Constelación se puede entrar a un grupo usando el selector o una de sus fotos. La cámara viaja al centro de una esfera sin contorno. Las fotos se orientan hacia el centro y el arrastre gira la mirada. Rueda y pinza cambian el campo de visión sin desplazar la cámara. Se reutilizan la geometría, los materiales y la caché del visor.
- El detalle de las fotos admite zoom hasta 4× con botones, rueda o pinza. Cuadrícula y el selector de esfera conservan su flujo. Los botones de filtro y tira tienen la misma altura y el panel abre debajo.
- La vista previa de prueba validó 315 archivos. Se comprobaron el giro, el detalle, el zoom, el regreso, la repetición de la entrada, los filtros compartidos y la cuadrícula en Chromium. Pasaron las pruebas de exportación, inventario y cámara. Queda medir el coste de render para grupos grandes.

## 30 de noviembre de 2026 · Constelación pausada y temas monocromos

- La llegada a una esfera usa una curva de velocidad continua y una duración que aumenta con la distancia y el ángulo de giro. Se redujeron la sensibilidad de arrastre, las teclas y el zoom. La vista general también usa un encuadre más pausado.
- La esfera activa puede girar en reposo a unos 0,8° por segundo. Se detiene al arrastrar, usar zoom, abrir el detalle o el panel, activar movimiento reducido o desactivar **Giro automático**. La vista general no usa ese giro.
- Los temas usan fondo negro `#000` y blanco `#fff`. La interfaz usa grises y conserva el color de las fotos y de las muestras de filtro. El desenfoque y el borde reflectante se limitan a los controles flotantes. En pantallas táctiles se reduce el área y la intensidad del filtro. Las preferencias de transparencia reducida o contraste alto usan controles sólidos. [Materiales de Apple](https://developer.apple.com/design/human-interface-guidelines/materials) · [Contraste de texto WCAG](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- Una simulación de cámara comprobó que la llegada seguía en curso a los 800 ms, que un arrastre de 200 px asentó en 0,51 rad y que la pausa detuvo la deriva. Pasaron las pruebas de exportación y cámara.
- Chromium confirmó píxeles negros y blancos puros en zonas libres de la escena, el filtro de fondo en escritorio y móvil emulado, su desactivación con transparencia reducida y el recorrido completo de una esfera con el nuevo movimiento. Queda medir el coste de composición en hardware físico.

## 30 de noviembre de 2026 · Vuelo continuo y material de vidrio

- Las fotos de la esfera conservan su posición y orientación visibles en el primer cuadro del vuelo. Se interpolan hacia la superficie y el centro mientras el contexto se desvanece. La transición reutiliza las texturas y limita a 120 las fotos de otros grupos que conserva temporalmente.
- Se acortó el vuelo y se alineó su dirección de entrada con el grupo elegido. La deriva de aproximadamente 0,6° por segundo continúa después de arrastrar. Los controles de pausa, movimiento reducido y detalle siguen disponibles.
- El material claro comparte borde, reflejo y respuesta a la presión en las tres vistas. El material regular aumenta la opacidad en filtros y en las acciones del detalle. Se animó el indicador de selección y se respetan contraste alto y transparencia reducida.
- Chromium verificó el reflejo, el indicador, la navegación por grupo desde sus fotos y el detalle en escritorio y móvil emulado. Una simulación de Three.js comprobó la pose inicial, la orientación a mitad de vuelo y la deriva tras arrastrar. Pasaron las pruebas de exportación y cámara. Queda medir el rendimiento gráfico en hardware físico.

## 30 de noviembre de 2026 · Mapa orbital y continuidad del visor

- Constelación coloca el grupo más numeroso en el centro y distribuye los demás en trayectorias inclinadas. Los grupos secundarios orbitan lentamente en la vista general. Las fotos de un grupo ocupan los mismos lugares sobre su esfera desde fuera y desde dentro, y cambian de orientación durante la entrada y la salida.
- El mapa cenital dibuja las trayectorias, marca la posición de la cámara y permite entrar a un grupo. En móvil se puede plegar y se cierra al elegir un destino. Las trayectorias y las fotos de otros grupos se desvanecen durante el vuelo. Movimiento reducido detiene la órbita y evita las transiciones de cámara.
- Los enlaces entre vistas mantienen los filtros, el criterio, la esfera y la foto seleccionada. Al volver de Cuadrícula por el enlace de Constelación, el visor recupera la esfera y orienta la cámara hacia la foto si pertenece al grupo.
- La cuadrícula usa anchos proporcionales para mantener los encuadres sin recorte. El lector conserva un fondo neutro, una barra de vidrio y la tira sin separadores rígidos. La proporción de la foto enfocada se mantiene aunque cambie la orientación.
- La vista previa de prueba valida 316 archivos. Chromium verificó el grupo central, el mapa, el viaje de ida y vuelta y la navegación entre una esfera y Cuadrícula con la misma foto. Una colección sintética verificó imágenes horizontales, verticales y panorámicas. Queda medir el rendimiento con cientos de grupos o miles de fotos en un teléfono físico.

## 30 de noviembre de 2026 · Visor de galería sin marco

- Se retiró el fondo rectangular del visor de Cuadrícula. El espacio alrededor de la foto continúa en el fondo de la página, y el cierre, la barra de vidrio y la tira permanecen accesibles. Las fotos mantienen su proporción y encuadre.
- Chromium comprobó la misma foto horizontal en claro y oscuro, una vertical a 360 px, el desplazamiento de la tira, el zoom y el paso a la siguiente foto. La actualización se aplicó a la vista previa activa en el puerto 8776.

## 2026-11-30 · Piloto digiKam y candidata a primera beta

- El lector de Personas reconoce regiones XMP de rostro MWG y Microsoft. El visor aplica el filtro en Explorar, Constelación y Cuadrícula y conserva la selección durante la navegación en una pestaña. La exportación pública mantiene su inventario separado.
- Prueba real con 74 copias locales y 33 sidecars. Se leyeron ocho etiquetas de personas distintas sin incidencias. En Chromium, una de ellas mostró 13 fotos en las tres vistas. Los hashes de las 74 copias coincidieron con los de sus rendiciones de origen.
- Pasaron ocho pruebas Python y la suite de cámara en Node. Chromium verificó la escena WebGL, la cuadrícula, el detalle, la resolución completa y un ancho móvil emulado de 390 px para la demo sintética. La demo estática contiene 31 archivos.
- La candidata incluye el inicio rápido, capturas reproducibles, ejemplos sintéticos, guía de contribución y flujo de releases. La rama de distribución parte del historial revisado que ya estaba en GitHub y recibe una instantánea nueva.
- Pendiente medir el rendimiento en bibliotecas grandes y en teléfonos físicos. El piloto consulta un álbum local acotado. Un catálogo de personas persistente se evaluará con la fase Library.
