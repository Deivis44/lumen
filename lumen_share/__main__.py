"""Command-line entry points for export, inventory and local preview."""

import argparse
import sys
from pathlib import Path

from .publisher import export_collection, inventory
from .server import serve


def main():
    parser = argparse.ArgumentParser(prog="python -m lumen_share")
    commands = parser.add_subparsers(dest="command", required=True)
    export = commands.add_parser("export", help="crear una colección autónoma")
    export.add_argument("--source", type=Path, required=True, help="carpeta seleccionada, incluidas sus subcarpetas")
    export.add_argument("--output", type=Path, required=True, help="carpeta nueva fuera de la entrada")
    export.add_argument("--title", default="Mi colección")
    export.add_argument("--sizes", nargs=3, type=int, default=(256, 640, 2048), metavar=("MINIATURA", "PREVIEW", "GRANDE"))
    export.add_argument("--include-date", action="store_true", help="publicar el día de captura solo si consta en EXIF")
    export.add_argument("--include-camera", action="store_true", help="publicar el modelo de cámara")
    export.add_argument("--keep-originals", action="store_true", help="publicar archivos intactos, incluidos GPS y EXIF")
    export.add_argument("--metadata-report", type=Path, help="guardar un informe privado fuera de la colección")
    for command in ("serve", "inventory"):
        action = commands.add_parser(command)
        action.add_argument("site", type=Path)
        if command == "serve":
            action.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    try:
        if args.command == "export":
            export_collection(args)
        elif args.command == "serve":
            serve(args.site.resolve(strict=True), args.port)
        else:
            print(*inventory(args.site.resolve(strict=True)), sep="\n")
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError) as error:
        print(f"LUMEN: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
