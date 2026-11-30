# Roadmap

| Fase | Alcance | Prueba de salida |
| --- | --- | --- |
| Share | Carpeta, derivados, visor, sitio aislado y HTTPS | Un visitante externo abre el álbum elegido y puede consultar la resolución completa |
| Library | Catálogo persistente, cambios incrementales, álbumes, usuarios y enlaces revocables | La biblioteca sigue siendo privada ante consultas directas al servidor |
| Intelligence | Paletas avanzadas, similitud, búsqueda textual, personas y animales | Resultados almacenados, evaluados y disponibles sin ejecución de modelos durante la navegación |
| Constellations | Relaciones por atributo, filtros y transiciones espaciales | El usuario puede entender por qué están unidas dos fotos y navegar en bibliotecas grandes |
| Home Server | Pi 5, umbrelOS, ARM64, respaldo e ImmichProvider | Exportación portable y restauración comprobadas |
| Open Source | Distribución y documentación | Instalación reproducible a partir de un repositorio y licencias de terceros verificadas |

Las metas futuras incluyen 60 FPS, consultas indexadas por debajo de 100 ms y bibliotecas de 10.000 fotos. La evidencia medida se registra en [Progreso](development/progress.md).

## Metadatos y personas

**Share.** El exportador extrae datos técnicos de EXIF cuando existen y calcula la paleta a partir de los píxeles. El filtro local de personas consulta por separado las etiquetas de regiones XMP. [Arquitectura actual](architecture/overview.md) · [Personas en la beta](guides/digikam.md)

**Library.** Se propone un catálogo SQLite para indexar fotos, metadatos y personas. Cada persona tendría un ID estable y cada dato conservaría su procedencia, como EXIF de la foto, XMP importado o análisis local. La prueba de salida es importar las etiquetas existentes, actualizar solo las fotos y los sidecars que cambien y medir tiempos de importación y filtrado en bibliotecas de 10.000 a 30.000 fotos. El catálogo podría incorporar XMP incrustado, campos descriptivos IPTC y datos de la API de Immich.

**Intelligence.** El reconocimiento local sería optativo y se ejecutaría al indexar. Las sugerencias de agrupación conservarían su estado de revisión y la versión del modelo. Los nombres, recuadros y vectores faciales quedarían en el catálogo privado.
