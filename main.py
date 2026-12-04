#!/usr/bin/env python3
"""news-image-20261203 entrypoint: place the front page into /output.

The front page (entry.png) is an asset of this repository: a 1024x1024
broadsheet summing up Thursday 3 December 2026 world news, drawn at build
time by draw_image.py from stories reported that day. This program never
touches the network and never draws anything; it only copies the bytes, so
two runs always write identical output.

Paths are resolved from this file, never from the working directory: the
grader runs with cwd / and the repository at /bot. The output folder comes
from MAKEFUN_OUTPUT_DIR (default /output) and is only ever created, never
re-made or re-permissioned — /output is a mount point the grader owns.
"""
import hashlib
import os
import shutil
import sys
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def run():
    here = Path(__file__).resolve().parent
    asset = here / "entry.png"
    if not asset.is_file():
        print("entry.png is missing next to main.py", file=sys.stderr)
        return 1
    dest_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    shutil.copyfile(asset, dest)
    os.chmod(dest, 0o644)
    # The bounty caps the image at 1 MiB: refuse to hand over an oversize file.
    if os.path.getsize(dest) > 1024 * 1024:
        print("entry.png is over the 1 MiB cap", file=sys.stderr)
        return 1
    if digest(asset) != digest(dest):
        print("copied bytes do not match entry.png", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, sha256 %s)"
          % (dest, os.path.getsize(dest), digest(dest)[:16]))
    return 0


if __name__ == "__main__":
    os.umask(0o022)
    raise SystemExit(run())
