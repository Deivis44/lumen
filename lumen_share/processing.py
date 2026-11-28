"""Orient and encode pixel-only derivatives, with explicit EXIF provenance."""

import shutil
import warnings
from datetime import datetime
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

FORMATS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp", "MPO": ".jpg"}
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))


def exif_text(value):
    if isinstance(value, str):
        return "".join(char for char in value if char.isprintable()).strip()[:120] or None
    return None


def extract_exif(raw):
    exif = raw.getexif()
    details = exif.get_ifd(34665)
    capture_time = details.get(36867, exif.get(36867))
    capture = None
    if isinstance(capture_time, str):
        try:
            capture = datetime.strptime(capture_time.strip(), "%Y:%m:%d %H:%M:%S")
        except ValueError:
            pass
    metadata = {
        "orientation": exif.get(274),
        "camera_make": exif_text(exif.get(271)),
        "camera_model": exif_text(exif.get(272)),
        "capture_time": capture.isoformat() if capture else None,
        "capture_source": "EXIF DateTimeOriginal" if capture else None,
    }
    for name, tag in (("iso", 34855), ("exposure_seconds", 33434),
                      ("f_number", 33437), ("focal_length_mm", 37386)):
        number = details.get(tag, exif.get(tag))
        if number is not None:
            try:
                value = float(number)
                if 0 < value < float("inf"):
                    metadata[name] = value
            except (TypeError, ValueError, OverflowError):
                pass
    return metadata


def clean_pixels(raw):
    oriented = ImageOps.exif_transpose(raw)
    alpha = oriented.convert("RGBA").getchannel("A") if (
        "A" in oriented.getbands() or "transparency" in oriented.info
    ) else None
    color = oriented if oriented.mode in {"RGB", "CMYK", "LAB", "L"} else oriented.convert("RGB")
    profile = raw.info.get("icc_profile")
    normalized = True
    if profile:
        try:
            color = ImageCms.profileToProfile(
                color, ImageCms.ImageCmsProfile(BytesIO(profile)), SRGB, outputMode="RGB"
            )
        except (OSError, ValueError, ImageCms.PyCMSError):
            normalized = False
    clean = Image.new("RGBA" if alpha is not None else "RGB", color.size)
    clean.paste(color.convert("RGB"))
    if alpha is not None:
        clean.putalpha(alpha)
    return clean, normalized


def palette(image):
    sample = image.copy()
    sample.thumbnail((32, 32))
    if sample.mode == "RGBA":
        flat = Image.new("RGB", sample.size, "#181818")
        flat.paste(sample, mask=sample.getchannel("A"))
        sample = flat
    quantized = sample.quantize(colors=6).convert("RGB")
    return ["#%02x%02x%02x" % rgb for _, rgb in sorted(quantized.getcolors(), reverse=True)]


def process_photo(stream, site: Path, ident, sizes, keep_original):
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(stream, formats=("JPEG", "PNG", "WEBP")) as raw:
            # JPEGs with an auxiliary frame (e.g. gain maps) open as MPO.
            # Their first frame is the primary photograph.
            if raw.format != "MPO" and getattr(raw, "is_animated", False):
                raise ValueError("imagen animada fuera del alcance de Share")
            extension = FORMATS[raw.format]
            try:
                metadata = extract_exif(raw)
            except (OSError, TypeError, ValueError, SyntaxError):
                metadata = {}
            clean, color_normalized = clean_pixels(raw)

    full_ext = ".png" if clean.mode == "RGBA" else ".jpg"
    paths = {
        "thumb": f"thumbs/{ident}.webp",
        "preview": f"previews/{ident}.webp",
        "large": f"large/{ident}.webp",
        "full": f"full/{ident}{full_ext}",
    }
    for key, size, quality in zip(("thumb", "preview", "large"), sizes, (82, 87, 90)):
        reduced = clean.copy()
        reduced.thumbnail((size, size), Image.Resampling.LANCZOS)
        reduced.save(site / paths[key], quality=quality)

    if full_ext == ".png":
        clean.save(site / paths["full"], icc_profile=SRGB.tobytes())
    else:
        clean.save(site / paths["full"], quality=95, subsampling=0, icc_profile=SRGB.tobytes())
    if keep_original:
        paths["original"] = f"originals/{ident}{extension}"
        stream.seek(0)
        with (site / paths["original"]).open("xb") as target:
            shutil.copyfileobj(stream, target)

    colors = palette(clean)
    width, height = clean.size
    metadata.update({
        "width": width, "height": height, "palette": colors,
        "palette_source": "pixel_quantization", "color_normalized": color_normalized,
    })
    return paths, metadata
