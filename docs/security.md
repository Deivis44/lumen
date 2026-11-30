# Seguridad y publicación

La carpeta elegida es el conjunto autorizado para preparar una vista previa. El recorrido incluye descendientes visibles y omite enlaces simbólicos. Revisa su contenido antes de aprobarlo para Internet. El exportador escribe un destino nuevo, fuera del origen, y el servidor rechaza archivos extra, rutas ajenas al manifiesto y enlaces. Publicar la carpeta de desarrollo de VisualAtlas expondría material fuera de este límite.

El manifiesto predeterminado contiene números sintéticos, dimensiones orientadas y colores inferidos de los píxeles. Se reconstruyen las copias para descartar EXIF, GPS y otros bloques ajenos a la imagen. La fecha y cámara son optativas. Los originales optativos preservan todos los datos y los informes privados guardan rutas relativas del disco. Mantén esos informes fuera de cualquier directorio público. El título se comparte y debe revisarse junto con lo que revelan los propios píxeles.

El servidor admite GET y HEAD para su inventario, desactiva caché compartida y pide a buscadores no indexar. El visor limita sus recursos al propio origen mediante CSP. Controla el directorio exportado y mantenlo estable mientras sirves. Los archivos ya descargados pueden conservarse o reenviarse.

## Personas en vista local

El piloto de [digiKam](guides/digikam.md) lee los sidecars de un álbum separado cuando se habilita explícitamente. El servidor entrega los nombres únicamente en loopback y con la clave de sesión. Los nombres no forman parte de la exportación. Sirve cualquier colección destinada a un túnel con un proceso aparte, sin las opciones de Personas.

## Elegir mecanismo HTTPS

- **Cloudflare Quick Tunnel**. Recomendado para una prueba temporal. Utiliza el puerto local exacto, no necesita cuenta ni dominio para el modo básico y asigna una URL cambiante sin garantía de disponibilidad. [Documentación oficial](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)
- **Tailscale Funnel**. Alternativa pública con un nombre `ts.net`. Requiere daemon, tailnet, MagicDNS, HTTPS y permisos de Funnel. Después de autorizarlos, se puede probar con `tailscale funnel 8080` en primer plano. Detén el proceso y verifica el estado con `tailscale funnel status`. [Documentación oficial](https://tailscale.com/docs/features/tailscale-funnel) · [CLI](https://tailscale.com/docs/reference/tailscale-cli/funnel)

Para ambos mecanismos, revisa la colección desde localhost, muestra el inventario exacto, obtén autorización explícita antes de iniciar el túnel y prueba la URL desde otra red. Comprueba la revocación al cerrarlo. Mantén las interfaces administrativas y bibliotecas fuera del puerto publicado. El enlace básico no autentica al visitante.

## GitHub

Los forks de VisualAtlas heredan la visibilidad pública. Un repositorio privado independiente puede seguir el remoto `upstream` sin pertenecer a la red de forks. Antes de cualquier publicación, revisa el historial heredado, sobre todo la pista musical y las configuraciones de proveedores originales. [Reglas de visibilidad de GitHub](https://docs.github.com/en/pull-requests/reference/forks#visibility-of-forks)
