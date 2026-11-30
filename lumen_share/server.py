"""Serve a verified collection on loopback using an explicit path allowlist."""

import json
import os
import secrets
import shutil
from contextlib import contextmanager
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from mimetypes import guess_type
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from .people import LocalPeopleAlbum
from .provider import NOFOLLOW, open_regular
from .publisher import CSP, inventory


@contextmanager
def open_asset(root, name):
    parts = PurePosixPath(name).parts
    directory = root
    try:
        if len(parts) == 2:
            directory = os.open(parts[0], os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW, dir_fd=root)
        with open_regular(directory, parts[-1]) as stream:
            yield stream
    finally:
        if directory != root:
            os.close(directory)


class CollectionHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, allowed, root, people=None, **kwargs):
        self.allowed = allowed
        self.root = root
        self.people = people
        super().__init__(*args, **kwargs)

    def log_message(self, *_):
        # No URLs, visitor IPs or client-supplied headers in normal logs.
        return

    def end_headers(self):
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("Content-Security-Policy", CSP + "; frame-ancestors 'none'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        super().end_headers()

    def send_people(self, include_body):
        port = self.server.server_port
        loopback_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        authorization = self.headers.get("Authorization", "").encode("utf-8")
        if (self.people is None or self.headers.get("Host") not in loopback_hosts
                or not secrets.compare_digest(authorization, b"Bearer " + self.people.key)):
            self.send_error(404)
            return
        try:
            content = json.dumps(self.people.read(), ensure_ascii=False).encode()
        except OSError:
            self.send_error(503)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        if include_body:
            self.wfile.write(content)

    def send_asset(self, include_body):
        try:
            path = urlsplit(self.path)
        except ValueError:
            self.send_error(404)
            return
        if path.scheme or path.netloc or not path.path.startswith("/"):
            self.send_error(404)
            return
        if path.path == "/__lumen/people":
            self.send_people(include_body)
            return
        name = "index.html" if path.path == "/" else path.path.removeprefix("/")
        if name not in self.allowed:
            self.send_error(404)
            return
        started = False
        try:
            with open_asset(self.root, name) as stream:
                info = os.fstat(stream.fileno())
                if info.st_nlink != 1:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", guess_type(name)[0] or "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(info.st_size))
                if name.startswith("originals/"):
                    self.send_header("Content-Disposition", f'attachment; filename="{PurePosixPath(name).name}"')
                started = True
                self.end_headers()
                if include_body:
                    shutil.copyfileobj(stream, self.wfile)
        except (OSError, ValueError):
            if not started:
                self.send_error(404)

    def do_GET(self):
        self.send_asset(include_body=True)

    def do_HEAD(self):
        self.send_asset(include_body=False)


def serve(site, port, people_album=None, people_key_file=None):
    allowed = frozenset(inventory(site))
    if bool(people_album) != bool(people_key_file):
        raise ValueError("indica juntos el álbum local y el archivo de clave")
    people = LocalPeopleAlbum(site, people_album, people_key_file) if people_album else None
    root = os.open(site, os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW)
    try:
        handler = partial(CollectionHandler, allowed=allowed, root=root, people=people)
        with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
            print(f"http://127.0.0.1:{server.server_port} · {len(allowed)} archivos", flush=True)
            server.serve_forever()
    finally:
        os.close(root)
