import io
import json
import os
import tempfile
import unittest
from functools import partial
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from lumen_share.people import LocalPeopleAlbum, face_names
from lumen_share.server import CollectionHandler


MWG_XMP = b"""<x:xmpmeta xmlns:x="adobe:ns:meta/">
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
 xmlns:mwg-rs="http://www.metadataworkinggroup.com/schemas/regions/">
 <rdf:Description><mwg-rs:Regions rdf:parseType="Resource"><mwg-rs:RegionList><rdf:Bag>
  <rdf:li rdf:parseType="Resource"><mwg-rs:Type>Face</mwg-rs:Type><mwg-rs:Name>Ada</mwg-rs:Name></rdf:li>
  <rdf:li><rdf:Description mwg-rs:Type="Face" mwg-rs:Name="  Ada "/></rdf:li>
  <rdf:li><rdf:Description mwg-rs:Type="Face" mwg-rs:Name="Lin"/></rdf:li>
  <rdf:li><rdf:Description mwg-rs:Type="Pet" mwg-rs:Name="Milo"/></rdf:li>
 </rdf:Bag></mwg-rs:RegionList></mwg-rs:Regions></rdf:Description>
</rdf:RDF></x:xmpmeta>"""

MP_XMP = b"""<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
 xmlns:MP="http://ns.microsoft.com/photo/1.2/"
 xmlns:MPRI="http://ns.microsoft.com/photo/1.2/t/RegionInfo#"
 xmlns:MPReg="http://ns.microsoft.com/photo/1.2/t/Region#">
  <rdf:Description><MP:RegionInfo rdf:parseType="Resource"><MPRI:Regions><rdf:Bag>
    <rdf:li><rdf:Description MPReg:PersonDisplayName="Lin"/></rdf:li>
  </rdf:Bag></MPRI:Regions></MP:RegionInfo></rdf:Description>
</rdf:RDF>"""


class PeopleTests(unittest.TestCase):
    def test_read_named_faces_only(self):
        self.assertEqual(face_names(io.BytesIO(MWG_XMP)), ["Ada", "Lin"])
        self.assertEqual(face_names(io.BytesIO(MP_XMP)), ["Lin"])
        with self.assertRaises(ValueError):
            face_names(io.BytesIO(b'<!DOCTYPE x [<!ENTITY t "a">]><x>&t;</x>'))

    def test_local_private_endpoint_and_album_matching(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            site = directory / "site"
            album = directory / "album"
            site.mkdir()
            album.mkdir()
            (site / "photos.json").write_text(json.dumps([
                {"id": "photo-00001", "full": "full/photo-00001.jpg"},
                {"id": "photo-00002", "full": "full/photo-00002.png"},
            ]))
            key_file = directory / "key"
            key_file.write_bytes(b"fixture-key-for-local-tests-only-0001")
            key_file.chmod(0o600)
            (album / "photo-00001.jpg").touch()
            (album / "photo-00002.png").touch()
            (album / "photo-00001.jpg.xmp").write_bytes(MWG_XMP)
            (album / "photo-00002.xmp").write_bytes(MP_XMP)
            (album / "photo-00003.xmp").write_bytes(MP_XMP)
            people = LocalPeopleAlbum(site, album, key_file)
            root = os.open(site, os.O_RDONLY | os.O_DIRECTORY)
            try:
                handler = partial(CollectionHandler, allowed={"photos.json"}, root=root, people=people)
                with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                    thread = Thread(target=server.serve_forever, daemon=True)
                    thread.start()
                    try:
                        def request(path, headers=None):
                            client = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                            try:
                                client.request("GET", path, headers=headers or {})
                                response = client.getresponse()
                                return response.status, response.read()
                            finally:
                                client.close()

                        auth = {"Authorization": "Bearer " + people.key.decode()}
                        self.assertEqual(request("/__lumen/people")[0], 404)
                        self.assertEqual(request("/__lumen/people", {**auth, "Host": "external.test"})[0], 404)
                        self.assertEqual(request("/photo-00001.jpg.xmp", auth)[0], 404)
                        status, body = request("/__lumen/people", auth)
                        self.assertEqual(status, 200)
                        self.assertEqual(json.loads(body), {
                            "labels": {"photo-00001": ["Ada", "Lin"], "photo-00002": ["Lin"]},
                            "skipped": 0,
                        })
                    finally:
                        server.shutdown()
                        thread.join()
            finally:
                os.close(root)
