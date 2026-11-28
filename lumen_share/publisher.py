"""Build and enumerate a standalone collection from an explicit folder."""

import html
import json
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path

from PIL import Image

from .processing import process_photo
from .provider import local_photos, open_regular

ROOT = Path(__file__).resolve().parent.parent
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; "
    "object-src 'none'"
)
STATIC = {
    "index.html", "gallery.html", "photos.json", "LICENSE", "NOTICE",
    "assets/viewer.js", "assets/three.module.min.js", "assets/three-LICENSE.txt",
}
RENDITIONS = {
    "thumb": ("thumbs", r"webp"),
    "src": ("previews", r"webp"),
    "large": ("large", r"webp"),
    "full": ("full", r"jpg|png"),
    "original": ("originals", r"jpg|png|webp"),
}

SHARE_ASSETS = ("share.css", "preferences.js")
SHARE_PROFILE = 'data-lumen-share="2"'
SHARE_HEAD = (
    f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
    '<meta name="robots" content="noindex, nofollow">'
    '<link rel="stylesheet" href="assets/share.css">'
    '<script src="assets/preferences.js"></script>'
)


def view_controls(active):
    views = (
        ("explore", "Explorar", "index.html"),
        ("cluster", "Constelación", "index.html?view=cluster"),
        ("grid", "Cuadrícula", "gallery.html"),
    )
    items = []
    for key, label, href in views:
        current = ' aria-current="page"' if key == active else ""
        items.append(
            f'<a href="{href}" data-lumen-mode="{key}"{current}>'
            f'<span class="lumen-icon lumen-icon--{key}" aria-hidden="true"></span>{label}</a>'
        )
    return (
        '<div class="lumen-controls">'
        f'<nav class="lumen-modes" aria-label="Vista de la colección">{"".join(items)}</nav>'
        '<label class="lumen-theme">'
        '<span class="lumen-icon lumen-icon--theme" aria-hidden="true"></span>'
        '<select id="lumen-theme" aria-label="Tema de la colección">'
        '<option value="system">Sistema</option><option value="light">Claro</option>'
        '<option value="dark">Oscuro</option></select></label></div>'
    )


def write_viewer(site, title):
    text = (ROOT / "index.html").read_text(encoding="utf-8")
    text, count = re.subn(r'<script type="importmap">[^<]+</script>', "", text)
    if count != 1:
        raise ValueError("no se encontró el importmap de VisualAtlas")
    start = '<script type="module">'
    if text.count(start) != 1:
        raise ValueError("no se encontró el módulo del visor")
    before, after = text.split(start)
    script, tail = after.split("</script>", 1)
    if script.count("from 'three';") != 1:
        raise ValueError("importación de Three.js inesperada")
    script = script.replace("from 'three';", "from './three.module.min.js';", 1)
    # Archive adapters are inactive and CSP blocks external network calls. Remove
    # both upstream key assignments from the standalone bundle as well.
    for key in ("FLICKR_KEY", "BHL_KEY"):
        script, count = re.subn(
            rf"^    const {key}\s*=.*$",
            f"    const {key} = '';",
            script,
            flags=re.MULTILINE,
        )
        if count != 1:
            raise ValueError(f"asignación de configuración inesperada: {key}")

    title = html.escape(title)
    before = re.sub(r"^    @import url\('https://fonts.googleapis.com/[^\n]+\n", "", before, flags=re.MULTILINE)
    before = before.replace(
        '<html lang="en">', f'<html lang="es" {SHARE_PROFILE} data-lumen-view="spatial">', 1
    )
    before = before.replace("<title>VisualAtlas</title>", f"<title>{title} · LUMEN</title>", 1)
    before = before.replace(
        "</head>",
        f"{SHARE_HEAD}</head>",
        1,
    )
    identity = (
        '<header class="lumen-identity">'
        '<button id="wordmark" type="button" aria-label="Centrar colección">'
        '<span class="lumen-icon lumen-icon--explore" aria-hidden="true"></span>'
        'LUMEN</button>'
        f'<span id="breadcrumb" title="{title}">{title}</span></header>'
    )
    before, count = re.subn(
        r'<div id="wordmark">.*?</svg></div>\s*<div id="breadcrumb"></div>',
        lambda _: identity + view_controls("explore"),
        before,
        flags=re.DOTALL,
    )
    if count != 1:
        raise ValueError("no se encontraron los controles del visor original")
    before = before.replace(
        'Drag to pan &nbsp;·&nbsp; Scroll to fly &nbsp;·&nbsp; Click to focus',
        '<span class="lumen-desktop-hint">Arrastra · rueda para avanzar · clic para abrir</span>'
        '<span class="lumen-touch-hint">Desliza · pellizca · toca para abrir</span>',
        1,
    )
    before = before.replace("View record ↗", "Resolución completa ↗", 1)
    (site / "index.html").write_text(
        before + '<script type="module" src="assets/viewer.js"></script>' + tail,
        encoding="utf-8",
    )
    (site / "assets" / "viewer.js").write_text(script, encoding="utf-8")
    for name in SHARE_ASSETS:
        shutil.copyfile(ROOT / "viewer" / name, site / "assets" / name)
    for name in ("three.module.min.js", "three-LICENSE.txt"):
        shutil.copyfile(ROOT / "viewer" / "vendor" / name, site / "assets" / name)
    for name in ("LICENSE", "NOTICE"):
        shutil.copyfile(ROOT / name, site / name)


def write_gallery(site, title, photos):
    cards = []
    for photo in photos:
        label = html.escape(photo["filename"])
        width, height = photo["width"], photo["height"]
        metadata = " · ".join(filter(None, [f"{width} × {height}", photo.get("date"), photo.get("camera")]))
        original = ""
        if photo.get("original"):
            original = f' · <a href="{photo["original"]}" download>Original intacto</a>'
        cards.append(
            f'<figure><a href="{photo["src"]}">'
            f'<img src="{photo["thumb"]}" loading="lazy" decoding="async" alt="{label}" '
            f'width="{width}" height="{height}"></a>'
            f'<figcaption><strong>{label}</strong> · {html.escape(metadata)}<br>'
            f'<a href="{photo["full"]}">Resolución completa</a>{original}</figcaption></figure>'
        )
    title = html.escape(title)
    (site / "gallery.html").write_text(
        f"""<!doctype html>
<html lang="es" {SHARE_PROFILE} data-lumen-view="grid">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{SHARE_HEAD}
<title>{title} · LUMEN</title>
</head>
<body class="lumen-grid">
<header><h1>{title}</h1>{view_controls("grid")}</header>
<main>{"".join(cards)}</main>
<footer><a href="NOTICE">Créditos de VisualAtlas</a></footer>
</body>
</html>
""",
        encoding="utf-8",
    )


def inventory(site):
    with open_regular(None, site / "photos.json") as manifest:
        photos = json.load(manifest)
    if not isinstance(photos, list) or not photos:
        raise ValueError("manifiesto de colección vacío o inválido")
    expected = set(STATIC)
    with open_regular(None, site / "index.html") as index:
        if SHARE_PROFILE.encode() in index.read(256):
            expected.update(f"assets/{name}" for name in SHARE_ASSETS)
    ids = set()
    for photo in photos:
        if not isinstance(photo, dict):
            raise ValueError("entrada inválida en el manifiesto")
        ident = photo.get("id")
        if not isinstance(ident, str) or not re.fullmatch(r"photo-\d{5,}", ident) or ident in ids:
            raise ValueError("identificador inválido o repetido en el manifiesto")
        ids.add(ident)
        for key, (directory, extensions) in RENDITIONS.items():
            path = photo.get(key)
            if key == "original" and path is None:
                continue
            if not isinstance(path, str) or not re.fullmatch(rf"{directory}/{ident}\.({extensions})", path):
                raise ValueError(f"ruta de {key} inválida en el manifiesto")
            expected.add(path)

    directories = {str(Path(path).parent) for path in expected} - {"."}
    seen, found_dirs = set(), set()
    for path in site.rglob("*"):
        relative = path.relative_to(site).as_posix()
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode) and relative in directories:
            found_dirs.add(relative)
        elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and relative in expected:
            seen.add(relative)
        else:
            raise ValueError(f"archivo, enlace o carpeta no admitida: {relative}")
    if expected != seen or directories != found_dirs:
        raise ValueError("faltan archivos de la colección")
    return sorted(expected)


def export_collection(args):
    source = args.source.resolve(strict=True)
    out = args.output.resolve()
    if not source.is_dir():
        raise ValueError("la entrada debe ser una carpeta")
    if out.exists() or source == out or source in out.parents or out in source.parents:
        raise ValueError("usa una carpeta de salida nueva y separada de las fotos")
    if out.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError("la salida es una carpeta, no un archivo de imagen")
    report = args.metadata_report.resolve() if args.metadata_report else None
    if report and (report.exists() or any(path == report or path in report.parents or report in path.parents
                                          for path in (source, out))):
        raise ValueError("el informe debe ser un archivo nuevo fuera de las fotos y de la colección")
    sizes = args.sizes
    if not 64 <= sizes[0] < sizes[1] < sizes[2] <= 4096:
        raise ValueError("los tamaños deben ser crecientes entre 64 y 4096 px")
    if args.keep_originals:
        print("Aviso: los originales publicados conservan GPS, EXIF y otros datos del archivo fuente.", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=".lumen-", dir=out.parent) as temp:
        site = Path(temp) / "site"
        for directory in ("assets", "thumbs", "previews", "large", "full"):
            (site / directory).mkdir(parents=True)
        if args.keep_originals:
            (site / "originals").mkdir()
        public, private = [], []
        for path, fd in local_photos(source):
            number = len(public) + 1
            ident = f"photo-{number:05}"
            try:
                with open_regular(fd, path.name) as stream:
                    paths, meta = process_photo(stream, site, ident, sizes, args.keep_originals)
            except (OSError, ValueError, Image.DecompressionBombWarning, Image.DecompressionBombError) as error:
                raise ValueError(f"no se pudo procesar {path}: {error}") from error
            if not meta["color_normalized"]:
                print(f"Aviso: no se pudo aplicar el perfil ICC en la foto {number}.", flush=True)

            photo = {
                "id": ident, "filename": f"Foto {number:03}",
                "thumb": paths["thumb"], "src": paths["preview"], "large": paths["large"],
                "previewEdge": min(max(meta["width"], meta["height"]), sizes[1]),
                "largeEdge": min(max(meta["width"], meta["height"]), sizes[2]),
                "full": paths["full"], "meta": {"recordUrl": paths["full"]},
                "width": meta["width"], "height": meta["height"],
                "source": "local", "dominantColor": meta["palette"][0], "palette": meta["palette"],
            }
            if args.include_date and meta.get("capture_time"):
                photo["date"] = meta["capture_time"][:10]
                photo["dateSource"] = meta["capture_source"]
            if args.include_camera and meta.get("camera_model"):
                photo["camera"] = meta["camera_model"]
            if args.keep_originals:
                photo["original"] = paths["original"]
            public.append(photo)
            if report:
                private.append({"id": ident, "source": path.as_posix(), **meta})

        if not public:
            raise ValueError("no se encontraron fotos JPG, PNG o WebP en la carpeta seleccionada")
        (site / "photos.json").write_text(json.dumps(public, ensure_ascii=False), encoding="utf-8")
        write_viewer(site, args.title)
        write_gallery(site, args.title, public)
        inventory(site)
        if report:
            report.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".lumen-", dir=report.parent) as report_temp:
                private_file = Path(report_temp) / "metadata.json"
                private_file.write_text(json.dumps(private, ensure_ascii=False, indent=2), encoding="utf-8")
                private_file.chmod(0o600)
                os.link(private_file, report)
                try:
                    site.rename(out)
                except OSError:
                    report.unlink()
                    raise
        else:
            site.rename(out)
    print(f"{len(public)} fotos exportadas en {out}")
