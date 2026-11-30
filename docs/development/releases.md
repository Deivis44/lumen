# Preparar una release

La primera beta pública distribuye el código, las instrucciones y una colección de ejemplo. Las versiones usan etiquetas Git de la forma `v0.1.0-beta.1`. Las notas de cada versión se conservan en [CHANGELOG](../../CHANGELOG.md).

## Comprobar la candidata

1. Desde un checkout limpio, instala `requirements.txt` y ejecuta las pruebas. Comprueba el visor con el álbum de ejemplo y una ventana estrecha.
2. Exporta la colección de demostración. Comprueba el inventario, la navegación, el respaldo de Cuadrícula, el detalle y resolución completa.
3. Audita el árbol y la historia que llegarán a `main`. Incluye las atribuciones y revisa los recursos generados y de terceros. Confirma que los archivos de prueba con personas sean sintéticos y que las copias privadas, sidecars y claves estén fuera del árbol.
4. Crea las notas de la versión con requisitos, cambios, limitaciones y pasos de arranque. Corre los checks en la rama elegida antes de aprobar la etiqueta.
5. Haz visible únicamente el repositorio previsto y crea la release desde la etiqueta exacta. Revisa el acceso con una sesión sin autenticar después de publicar.

Para Share, el archivo de código fuente que GitHub genera desde la etiqueta y el álbum de ejemplo permiten reproducir la beta. La primera candidata no requiere un instalador, una cuenta en LUMEN ni un servicio de IA. [Releases de GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)

## Colecciones y demos

Las publicaciones personales se generan y revisan por separado. La vista local con Personas se sirve únicamente en loopback y necesita su clave. Aunque una demo se aloje en otro sitio, sus archivos deben ser exclusivamente los de una exportación pública normal.
