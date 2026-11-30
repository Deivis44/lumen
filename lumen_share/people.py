"""Read face names from digiKam XMP sidecars for an explicitly selected local album."""

import json
import os
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as XML

from .provider import NOFOLLOW, open_regular

RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
MWG = "{http://www.metadataworkinggroup.com/schemas/regions/}"
MP = "{http://ns.microsoft.com/photo/1.2/}"
MP_INFO = "{http://ns.microsoft.com/photo/1.2/t/RegionInfo#}"
MP_REGION = "{http://ns.microsoft.com/photo/1.2/t/Region#}"
MAX_XMP_BYTES = 512 * 1024
UNSAFE_XML = re.compile(rb"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)


def _property(region, name):
    value = region.get(name)
    if value is not None:
        return value
    for element in region:
        value = element.get(name)
        if value is not None:
            return value
    return region.findtext(f".//{name}", default="")


def face_names(stream):
    raw = stream.read(MAX_XMP_BYTES + 1)
    if len(raw) > MAX_XMP_BYTES:
        raise ValueError("sidecar por encima del límite")
    # DigiKam emits UTF-8 RDF. Reject alternate encodings and DTDs before parsing.
    document = raw.decode("utf-8-sig")
    if UNSAFE_XML.search(raw):
        raise ValueError("declaración XML no admitida")
    root = XML.fromstring(document)
    names = set()
    for region in root.findall(f".//{MWG}RegionList/{RDF}Bag/{RDF}li"):
        if _property(region, f"{MWG}Type").strip().casefold() == "face":
            names.add(_property(region, f"{MWG}Name"))
    for region in root.findall(f".//{MP}RegionInfo//{MP_INFO}Regions/{RDF}Bag/{RDF}li"):
        names.add(_property(region, f"{MP_REGION}PersonDisplayName"))

    cleaned = {unicodedata.normalize("NFC", " ".join(name.split())) for name in names}
    return sorted((name for name in cleaned if 0 < len(name) <= 160), key=str.casefold)


class LocalPeopleAlbum:
    def __init__(self, site, folder, key_file):
        self.folder = folder.resolve(strict=True)
        if not self.folder.is_dir() or self.folder == site or site in self.folder.parents or self.folder in site.parents:
            raise ValueError("elige un álbum local separado de la carpeta que se sirve")
        with open_regular(None, key_file) as stream:
            if os.fstat(stream.fileno()).st_mode & 0o077:
                raise ValueError("la clave de la vista privada debe tener permisos 0600")
            self.key = stream.read(129).strip()
        if not re.fullmatch(rb"[A-Za-z0-9_-]{32,110}", self.key):
            raise ValueError("clave de vista privada inválida")
        with open_regular(None, site / "photos.json") as stream:
            self.photos = [(photo["id"], Path(photo["full"]).name) for photo in json.load(stream)]

    def read(self):
        labels = {}
        skipped = 0
        directory = os.open(self.folder, os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW)
        try:
            for ident, filename in self.photos:
                try:
                    with open_regular(directory, filename):
                        pass
                except (OSError, ValueError):
                    continue
                for sidecar in (filename + ".xmp", ident + ".xmp"):
                    try:
                        with open_regular(directory, sidecar) as stream:
                            names = face_names(stream)
                        if names:
                            labels[ident] = names
                        break
                    except FileNotFoundError:
                        continue
                    except (OSError, ValueError, XML.ParseError):
                        skipped += 1
                        break
        finally:
            os.close(directory)
        return {"labels": labels, "skipped": skipped}
