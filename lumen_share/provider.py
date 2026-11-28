"""Read supported files from a user-selected directory on Linux."""

import os
import stat
from contextlib import contextmanager
from pathlib import Path

SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
NOFOLLOW = os.O_NOFOLLOW | os.O_CLOEXEC


@contextmanager
def open_regular(directory, name):
    fd = os.open(name, os.O_RDONLY | os.O_NONBLOCK | NOFOLLOW, dir_fd=directory)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("se esperaba un archivo regular")
        yield stream


def local_photos(source):
    def raise_walk_error(error):
        raise error

    root = os.open(source, os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW)
    try:
        for directory, subdirs, files, fd in os.fwalk(
            ".", dir_fd=root, follow_symlinks=False, onerror=raise_walk_error
        ):
            subdirs[:] = sorted(name for name in subdirs if not name.startswith("."))
            for name in sorted(files):
                if name.startswith(".") or Path(name).suffix.lower() not in SUFFIXES:
                    continue
                if stat.S_ISREG(os.stat(name, dir_fd=fd, follow_symlinks=False).st_mode):
                    yield Path(directory) / name, fd
    finally:
        os.close(root)
