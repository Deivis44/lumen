"""Build and enumerate a standalone collection from an explicit folder."""

import html
import json
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path
from urllib.parse import quote

from PIL import Image

from .processing import process_photo
from .provider import local_photos, open_regular

ROOT = Path(__file__).resolve().parent.parent
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; "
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

SHARE_ASSETS = {
    2: ("share.css", "preferences.js"),
    3: ("share.css", "preferences.js", "gallery.js", "manrope.woff2", "manrope-OFL.txt"),
}
SHARE_ASSETS[4] = (*SHARE_ASSETS[3], "camera.mjs")
SHARE_ASSETS[5] = (*SHARE_ASSETS[4], "collection.mjs")
SHARE_ASSETS[6] = (*SHARE_ASSETS[5], "intro.mjs")
SHARE_ASSETS[7] = (*SHARE_ASSETS[6], "sphere.mjs", "photo-zoom.mjs")
SHARE_PROFILE = 8
SHARE_ASSETS[SHARE_PROFILE] = (*SHARE_ASSETS[7], "constellation.mjs")
LUMEN_MARK = (
    '<svg class="lumen-mark" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" '
    'fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="square" '
    'aria-hidden="true" focusable="false">'
    '<path d="M4.2 4.2v11.6h11.6M8.2 4.2v7.6h7.6M12.2 4.2v3.6h3.6"/></svg>'
)
LUMEN_BRAND = f'{LUMEN_MARK}<span>LUMEN</span>'
FAVICON = quote(LUMEN_MARK.replace("currentColor", "#767676"), safe="")
SHARE_HEAD = (
    f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
    '<meta name="robots" content="noindex, nofollow">'
    '<link rel="stylesheet" href="assets/share.css">'
    f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,{FAVICON}">'
    '<script src="assets/preferences.js"></script>'
)


def page_attributes(view, satoshi):
    font = ' data-lumen-font="satoshi"' if satoshi else ""
    return f'data-lumen-share="{SHARE_PROFILE}" data-lumen-view="{view}"{font}'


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
        '<nav class="lumen-modes" data-glass="clear" aria-label="Vista de la colección">'
        f'<span class="lumen-mode-indicator" aria-hidden="true"></span>{"".join(items)}</nav>'
        '<label class="lumen-theme" data-glass="clear">'
        '<span class="lumen-icon lumen-icon--theme" aria-hidden="true"></span>'
        '<span class="lumen-theme-label" aria-hidden="true">Tema</span>'
        '<select id="lumen-theme" aria-label="Tema de la colección">'
        '<option value="system">Sistema</option><option value="light">Claro</option>'
        '<option value="dark">Oscuro</option></select></label></div>'
    )


FILTERS = """<form class="collection-filters">
  <fieldset data-facet="color"><legend>Color dominante</legend><div></div></fieldset>
  <fieldset data-facet="orientation"><legend>Orientación</legend><div></div></fieldset>
  <div class="collection-filter-fields">
    <label data-people-picker hidden>Persona <select name="person"><option value="">Todas</option></select></label>
    <label>Cámara <select name="camera"><option value="">Todas</option></select></label>
    <label>Desde <input type="date" name="from"></label>
    <label>Hasta <input type="date" name="to"></label>
  </div>
  <p class="people-status" hidden></p>
  <div class="collection-filter-footer">
    <output aria-live="polite"></output><button type="button" data-clear-filters>Limpiar filtros</button>
  </div>
</form>"""


ZOOM_CONTROLS = (
    '<button type="button" class="detail-zoom-out" aria-label="Alejar foto">−</button>'
    '<button type="button" class="detail-zoom-in" aria-label="Acercar foto">+</button>'
)


def orbit_intro(title, photos):
    sample_count = min(6, len(photos))
    cards = []
    for index in range(sample_count):
        photo = photos[index * len(photos) // sample_count]
        thumb = html.escape(photo["thumb"], quote=True)
        ident = html.escape(photo["id"], quote=True)
        cards.append(
            f'<img class="intro-photo" data-src="{thumb}" data-photo="{ident}" '
            f'width="{photo["width"]}" height="{photo["height"]}" alt="" '
            'fetchpriority="low" decoding="async">'
        )
    return (
        '<div id="load" class="lumen-intro" data-phase="waiting">'
        '<div class="intro-orbit" aria-hidden="true">'
        '<i class="intro-ring"></i><i class="intro-ring intro-ring-inner"></i>'
        '<div class="intro-folder"><i></i></div>'
        '<i class="intro-ring intro-ring-front"></i>'
        f'{"".join(cards)}</div>'
        f'<p role="status"><strong>{title}</strong><span>Abriendo colección…</span></p>'
        '<button type="button" id="skip-intro">Omitir animación</button></div>'
    )


def write_viewer(site, title, satoshi=None, photos=()):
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
    if script.count("from './viewer/camera.mjs';") != 1:
        raise ValueError("importación del controlador de cámara inesperada")
    script = script.replace("from './viewer/camera.mjs';", "from './camera.mjs';", 1)
    for name in ("collection", "intro", "sphere", "photo-zoom", "constellation"):
        module = f"from './viewer/{name}.mjs';"
        if script.count(module) != 1:
            raise ValueError(f"importación del módulo {name} inesperada")
        script = script.replace(module, f"from './{name}.mjs';", 1)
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
        '<html lang="en">', f'<html lang="es" {page_attributes("spatial", satoshi)}>', 1
    )
    before = before.replace("<title>VisualAtlas</title>", f"<title>{title} · LUMEN</title>", 1)
    before = before.replace(
        "</head>",
        f"{SHARE_HEAD}</head>",
        1,
    )
    identity = (
        '<header class="lumen-identity" data-glass="clear">'
        f'<span id="wordmark" class="lumen-brand">{LUMEN_BRAND}</span>'
        f'<span id="breadcrumb" title="{title}">{title}</span>'
        '<a class="lumen-replay" href="index.html?intro=1" aria-label="Repetir introducción" '
        'title="Repetir introducción"><span aria-hidden="true">↻</span></a></header>'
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
    before = before.replace('<div id="load">Loading images…</div>', orbit_intro(title, photos), 1)
    before = before.replace('<canvas id="c"></canvas>',
                            '<canvas id="c" tabindex="0" aria-label="Explorador de fotos" aria-describedby="sphere-status"></canvas>', 1)
    before = before.replace(
        '<div class="insp-body">',
        f'<div class="insp-body">{FILTERS}<div id="legacy-facets">',
        1,
    ).replace(
        '  <div id="info">',
        '  <section class="constellation-groups" id="constellation-groups" data-glass="clear" hidden>'
        '<div class="constellation-top"><label>Agrupar por <select id="constellation-axis">'
        '<option value="color">Color dominante</option><option value="date">Fecha de captura</option>'
        '<option value="orientation">Orientación</option></select></label>'
        '<span id="sphere-status" role="status"></span>'
        '<button id="sphere-drift" type="button" aria-pressed="true" hidden>Giro automático</button></div>'
        '<div id="constellation-list" aria-label="Esferas de la constelación"></div></section>'
        '<details id="constellation-map" class="constellation-map" data-glass="regular" hidden>'
        '<summary>Mapa</summary><div class="constellation-map-plot">'
        '<canvas width="360" height="300" aria-hidden="true"></canvas>'
        '<div class="constellation-map-groups" aria-label="Grupos del mapa"></div>'
        '<span class="constellation-position" role="img" aria-label="Tu ubicación" title="Tu ubicación"></span>'
        '</div></details>'
        '<dialog class="lumen-detail" id="sphere-photo" aria-labelledby="sphere-photo-title">'
        '<figure class="detail-stage"><img alt=""></figure>'
        '<button class="detail-close" data-glass="clear" type="button" aria-label="Cerrar foto" autofocus>×</button>'
        '<div class="detail-footer" data-glass="regular"><h2 id="sphere-photo-title"></h2><div class="detail-actions">'
        f'{ZOOM_CONTROLS}'
        '<a class="detail-full" target="_blank" rel="noopener noreferrer">Resolución completa ↗</a>'
        '<a class="detail-gallery">Ver en galería</a></div></div></dialog>'
        '<p id="share-no-results" role="status" hidden>No hay fotos que coincidan. Prueba a limpiar los filtros.</p>'
        '  <div id="info" data-glass="regular">',
        1,
    ).replace(
        '        <button id="clear">Clear filters</button>\n      </div>',
        '        <button id="clear">Clear filters</button>\n      </div></div>',
        1,
    )
    for old, new in (
        ('View record ↗', 'Resolución completa ↗'),
        ('<span id="info-link-sep"', '<a id="info-gallery">Ver en galería</a>'
         '<button type="button" id="info-inspect">Ampliar foto</button><span id="info-link-sep"'),
        ('id="panel" class="inspector"',
         'id="panel" class="inspector" data-glass="regular" role="region" aria-labelledby="share-filters-title" inert'),
        ('<div id="dock">', '<div id="dock" data-glass="clear">'),
        ('<span class="insp-title">Filters</span>', '<span class="insp-title" id="share-filters-title">Filtros</span>'),
        ('id="panel-close" title="Close"', 'id="panel-close" aria-label="Cerrar filtros"'),
        ('id="dock-filters" data-tip="Filters"',
         'id="dock-filters" aria-label="Filtros" aria-controls="panel" aria-expanded="false"'),
        ('id="dock-filters-sub"', 'id="dock-filters-sub" aria-hidden="true" hidden'),
        ('id="dock-reset" data-tip="Reset camera (keeps collection)"', 'id="dock-reset" aria-label="Encuadrar colección"'),
        ('<span class="dock-lbl">Filter</span>', '<span class="dock-lbl">Filtros</span>'),
        ('<span class="dock-lbl">Reset</span>', '<span class="dock-lbl">Encuadrar</span>'),
        ('<span id="info-title"></span>', '<span id="info-title"></span>'
         '<button id="share-dismiss-focus" type="button" aria-label="Cerrar foto">×</button>'),
    ):
        before = before.replace(old, new, 1)
    (site / "index.html").write_text(
        before + '<script type="module" src="assets/viewer.js"></script>' + tail,
        encoding="utf-8",
    )
    (site / "assets" / "viewer.js").write_text(script, encoding="utf-8")
    for name in SHARE_ASSETS[SHARE_PROFILE]:
        folder = "fonts" if name.startswith("manrope") else ""
        shutil.copyfile(ROOT / "viewer" / folder / name, site / "assets" / name)
    if satoshi:
        with open_regular(None, satoshi) as font:
            if font.read(4) != b"wOF2":
                raise ValueError("usa el archivo WOFF2 variable oficial de Satoshi")
            font.seek(0)
            with (site / "assets" / "satoshi.woff2").open("wb") as target:
                shutil.copyfileobj(font, target)
    for name in ("three.module.min.js", "three-LICENSE.txt"):
        shutil.copyfile(ROOT / "viewer" / "vendor" / name, site / "assets" / name)
    for name in ("LICENSE", "NOTICE"):
        shutil.copyfile(ROOT / name, site / name)


def write_gallery(site, title, photos, satoshi=None):
    cards = []
    for photo in sorted(photos, key=lambda photo: photo.get("date") or "9999"):
        label = html.escape(photo["filename"])
        width, height = photo["width"], photo["height"]
        metadata = " · ".join(filter(None, [f"{width} × {height}", photo.get("date"), photo.get("camera")]))
        original = ""
        attributes = {
            "id": photo["id"], "meta": metadata, "full": photo["full"],
            "date": photo.get("date", ""), "camera": photo.get("camera", ""),
            "color": photo["dominantColor"],
        }
        features = " ".join(f'data-{key}="{html.escape(value, quote=True)}"' for key, value in attributes.items())
        if photo.get("original"):
            original = f' · <a href="{photo["original"]}" download>Original intacto</a>'
            features += f' data-original="{photo["original"]}"'
        if photo["largeEdge"] > photo["previewEdge"]:
            edge = max(width, height)
            preview_width = max(1, round(width * photo["previewEdge"] / edge))
            large_width = max(1, round(width * photo["largeEdge"] / edge))
            features += (
                f' data-large="{photo["large"]}" data-preview-width="{preview_width}"'
                f' data-large-width="{large_width}"'
            )
        aspect = width / height
        cards.append(
            f'<figure style="--photo-ratio:{aspect:.5f}"><a class="lumen-grid-photo" href="{photo["src"]}" {features}>'
            f'<img src="{photo["thumb"]}" loading="lazy" decoding="async" alt="{label}" '
            f'width="{width}" height="{height}"></a>'
            f'<figcaption><strong>{label}</strong>'
            f'<span><a href="{photo["full"]}">Resolución completa</a>{original}</span></figcaption></figure>'
        )
    title = html.escape(title)
    (site / "gallery.html").write_text(
        f"""<!doctype html>
<html lang="es" {page_attributes("grid", satoshi)}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{SHARE_HEAD}
<script type="module" src="assets/gallery.js"></script>
<title>{title} · LUMEN</title>
</head>
<body class="lumen-grid">
<header>
  <div class="lumen-grid-title">
    <span class="lumen-brand">{LUMEN_BRAND}</span>
    <h1>{title}</h1>
    <p>{len(photos)} {"fotografía" if len(photos) == 1 else "fotografías"}</p>
  </div>
  {view_controls("grid")}
</header>
<section class="gallery-tools" hidden>
  <button class="gallery-filmstrip" data-glass="clear" type="button">Abrir tira de fotos</button>
  <details class="gallery-filters"><summary data-glass="clear">Filtros</summary>
    {FILTERS.replace('class="collection-filters"', 'class="collection-filters" data-glass="regular"', 1)}
  </details>
</section>
<p class="gallery-empty" hidden>No hay fotos que coincidan. Prueba a limpiar los filtros.</p>
<main>{"".join(cards)}</main>
<footer><a href="NOTICE">Créditos de VisualAtlas</a></footer>
<dialog id="lumen-detail" class="lumen-detail" aria-labelledby="detail-title">
  <figure class="detail-stage"><img sizes="(max-width: 760px) 84vw, 960px" alt=""></figure>
  <button type="button" class="detail-close" data-glass="clear" aria-label="Cerrar foto" autofocus>×</button>
  <div class="detail-footer" data-glass="regular">
    <div><h2 id="detail-title"></h2><div class="detail-meta"></div></div>
    <div class="detail-actions">
      <button type="button" class="detail-previous" aria-label="Foto anterior">←</button>
      <button type="button" class="detail-next" aria-label="Siguiente foto">→</button>
      {ZOOM_CONTROLS}
      <a class="detail-full" target="_blank" rel="noopener noreferrer">Resolución completa ↗</a>
      <a class="detail-original" download hidden>Original intacto</a>
    </div>
  </div>
  <nav class="detail-strip" aria-label="Miniaturas en orden de captura"></nav>
</dialog>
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
        header = index.read(256)
        version = re.search(rb'data-lumen-share="(\d+)"', header)
        if version:
            profile = int(version.group(1))
            if profile not in SHARE_ASSETS:
                raise ValueError("versión del inventario no compatible")
            expected.update(f"assets/{name}" for name in SHARE_ASSETS[profile])
            if profile >= 3 and b'data-lumen-font="satoshi"' in header:
                expected.add("assets/satoshi.woff2")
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
        capture_times = {}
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
                capture_times[ident] = meta["capture_time"]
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
        write_viewer(site, args.title, args.satoshi, public)
        chronological = sorted(public, key=lambda photo: capture_times.get(photo["id"], "9999"))
        write_gallery(site, args.title, chronological, args.satoshi)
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
