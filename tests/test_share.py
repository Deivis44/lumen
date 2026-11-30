import hashlib
import json
import stat
import tempfile
import threading
import unittest
from argparse import Namespace
from functools import partial
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path

from PIL import Image, ImageCms, TiffImagePlugin

from lumen_share.publisher import export_collection, inventory
from lumen_share.server import CollectionHandler


class ShareTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "photos"
        self.source.mkdir()
        self.site = self.root / "site"
        self.args = Namespace(
            source=self.source, output=self.site, title="Prueba <colección>",
            sizes=(256, 640, 2048), keep_originals=False,
            include_date=False, include_camera=False, metadata_report=None, satoshi=None,
        )

    def write_photo(self, name="album/captura-privada.jpg"):
        photo = self.source / name
        photo.parent.mkdir(parents=True, exist_ok=True)
        exif = Image.Exif()
        exif[274] = 6
        exif[271] = "Marca"
        exif[272] = "Camera de prueba"
        exif[315] = "Autor privado"
        exif[34665] = {36867: "2020:10:03 17:01:00", 33434: TiffImagePlugin.IFDRational(1, 125)}
        exif[34853] = {1: "N", 2: (1.0, 2.0, 3.0), 3: "E", 4: (4.0, 5.0, 6.0)}
        profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        Image.new("RGB", (2400, 1400), "#e43e18").save(photo, exif=exif, icc_profile=profile)
        return photo

    def manifest(self):
        return json.loads((self.site / "photos.json").read_text())

    def test_default_export_orientation_quality_and_privacy(self):
        source = self.write_photo()
        before = hashlib.sha256(source.read_bytes()).hexdigest()
        (self.source / "symlink.jpg").symlink_to(source)
        (self.source / "link-folder").symlink_to(source.parent, target_is_directory=True)
        self.write_photo(".hidden/secret.jpg")
        export_collection(self.args)
        photo, = self.manifest()
        self.assertEqual((photo["width"], photo["height"]), (1400, 2400))
        self.assertEqual(before, hashlib.sha256(source.read_bytes()).hexdigest())
        self.assertFalse({"date", "camera", "original", "gps"} & photo.keys())
        self.assertNotIn("privada", (self.site / "photos.json").read_text())
        self.assertIn("Prueba &lt;colección&gt;", (self.site / "index.html").read_text())
        self.assertNotIn("cdn.jsdelivr.net", (self.site / "index.html").read_text())
        assets = inventory(self.site)
        self.assertEqual(len(assets), 23)
        self.assertIn("assets/preferences.js", assets)
        self.assertIn("assets/share.css", assets)
        self.assertIn("assets/gallery.js", assets)
        self.assertIn("assets/camera.mjs", assets)
        self.assertIn("assets/collection.mjs", assets)
        self.assertIn("assets/intro.mjs", assets)
        self.assertIn("assets/sphere.mjs", assets)
        self.assertIn("assets/constellation.mjs", assets)
        self.assertIn("assets/photo-zoom.mjs", assets)
        page = (self.site / "index.html").read_text()
        self.assertIn("viewBox=", page)
        self.assertIn('aria-controls="panel" aria-expanded="false"', page)
        self.assertIn('aria-labelledby="share-filters-title" inert', page)
        self.assertIn('class="lumen-mark"', (self.site / "gallery.html").read_text())
        self.assertIn("assets/manrope.woff2", assets)
        self.assertNotIn("assets/satoshi.woff2", assets)
        self.assertEqual((photo["previewEdge"], photo["largeEdge"]), (640, 2048))
        for key, expected in {"thumb": 256, "src": 640, "large": 2048, "full": 2400}.items():
            with Image.open(self.site / photo[key]) as copy:
                self.assertEqual(max(copy.size), expected)
                self.assertLess(copy.width, copy.height)
                self.assertFalse(copy.getexif())
                self.assertNotIn("xmp", copy.info)
                if key == "full":
                    self.assertIn("icc_profile", copy.info)

    def test_optional_data_and_intact_original(self):
        source = self.write_photo()
        Image.new("RGBA", (23, 7), (255, 0, 0, 128)).save(self.source / "no-exif.png")
        self.args.include_camera = self.args.include_date = self.args.keep_originals = True
        self.args.metadata_report = self.root / "private" / "metadata.json"
        export_collection(self.args)
        blank, tagged = self.manifest()
        self.assertNotIn("date", blank)
        self.assertNotIn("camera", blank)
        self.assertEqual(tagged["date"], "2020-10-03")
        self.assertEqual(tagged["dateSource"], "EXIF DateTimeOriginal")
        self.assertEqual(tagged["camera"], "Camera de prueba")
        gallery = (self.site / "gallery.html").read_text()
        self.assertLess(gallery.index(f'data-id="{tagged["id"]}"'), gallery.index(f'data-id="{blank["id"]}"'))
        self.assertNotIn("17:01:00", gallery)
        self.assertEqual((self.site / tagged["original"]).read_bytes(), source.read_bytes())
        with Image.open(self.site / blank["full"]) as image:
            self.assertEqual(image.getpixel((0, 0))[-1], 128)
        metadata = json.loads(self.args.metadata_report.read_text())
        self.assertEqual(metadata[1]["orientation"], 6)
        self.assertAlmostEqual(metadata[1]["exposure_seconds"], 1 / 125)
        self.assertEqual(stat.S_IMODE(self.args.metadata_report.stat().st_mode), 0o600)
        self.assertFalse(any("metadata" in path for path in inventory(self.site)))

    def test_empty_existing_overlapping_and_corrupt_leave_no_partial_export(self):
        with self.assertRaisesRegex(ValueError, "no se encontraron fotos"):
            export_collection(self.args)
        self.assertFalse(self.site.exists())
        self.args.output = self.source / "derived"
        with self.assertRaisesRegex(ValueError, "separada"):
            export_collection(self.args)
        self.args.output = self.site
        self.write_photo("a.jpg")
        corrupt = self.source / "z.jpg"
        corrupt.write_bytes(b"not a JPEG")
        with self.assertRaisesRegex(ValueError, "z.jpg"):
            export_collection(self.args)
        self.assertFalse(self.site.exists())
        self.site.mkdir()
        with self.assertRaisesRegex(ValueError, "nueva"):
            export_collection(self.args)

    def test_jpeg_with_auxiliary_frame_exports_primary_image(self):
        primary = Image.new("RGB", (100, 60), "orange")
        auxiliary = Image.new("RGB", (24, 12), "black")
        primary.save(self.source / "hdr.jpg", format="MPO", append_images=[auxiliary])
        with Image.open(self.source / "hdr.jpg") as source:
            self.assertEqual(source.n_frames, 2)
        export_collection(self.args)
        photo, = self.manifest()
        self.assertEqual((photo["width"], photo["height"]), (100, 60))

    def test_inventory_rejects_unexpected_nested_files_and_symlinks(self):
        self.write_photo()
        export_collection(self.args)
        private = self.site / "thumbs" / "extra.txt"
        private.write_text("unrelated")
        with self.assertRaisesRegex(ValueError, "extra.txt"):
            inventory(self.site)
        private.unlink()
        private.symlink_to(self.site / "index.html")
        with self.assertRaisesRegex(ValueError, "extra.txt"):
            inventory(self.site)
        private.unlink()
        (self.site / "assets" / "preferences.js").unlink()
        with self.assertRaisesRegex(ValueError, "faltan archivos"):
            inventory(self.site)

    def test_http_allowlist(self):
        import os

        self.write_photo()
        export_collection(self.args)
        root = os.open(self.site, os.O_DIRECTORY)
        self.addCleanup(os.close, root)
        handler = partial(CollectionHandler, allowed=frozenset(inventory(self.site)), root=root)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
            try:
                for method, path, status in (
                    ("GET", "/", 200),
                    ("HEAD", "/assets/viewer.js", 200),
                    ("GET", "/thumbs/", 404),
                    ("GET", "/thumbs/extra.txt", 404),
                    ("GET", "/%2e%2e/metadata.json", 404),
                    ("GET", "/originals/photo-00001.jpg", 404),
                ):
                    with self.subTest(path=path):
                        connection.request(method, path)
                        response = connection.getresponse()
                        self.assertEqual(response.status, status)
                        self.assertEqual(response.getheader("Cache-Control"), "private, no-store")
                        response.read()
                (self.site / "thumbs" / "photo-00001.webp").unlink()
                (self.site / "thumbs" / "photo-00001.webp").symlink_to(self.site / "index.html")
                connection.request("GET", "/thumbs/photo-00001.webp")
                response = connection.getresponse()
                self.assertEqual(response.status, 404)
                response.read()
            finally:
                connection.close()
                server.shutdown()
                thread.join()
