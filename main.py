#!/usr/bin/env python3
"""Entry point for the news-image-20261127 b38 (numbers) front page.

The image itself is rendered at build time by gen.py (Pillow) and shipped
in this repository as entry.png; this program only copies that finished
image into the grader's output directory. It uses nothing but the Python
standard library (os and shutil), because the grader runs with no network
and no third-party packages installed: any import outside the standard
library would fail the run outright, so the copy path stays deliberately
boring, small, and free of cleverness, temp files, or renames.
"""
import hashlib
import os
import shutil

# The rendered front page that ships with this repository, next to this
# file. The grader mounts the repository read-only, so we only ever read
# this file; we never write into the repository directory itself.
SRC_NAME = "entry.png"

# The grader tells us where the finished image must land through the
# MAKEFUN_OUTPUT_DIR environment variable; when it is absent (a local
# smoke run) we fall back to a plain "out" directory next to the cwd.
DEFAULT_OUT_DIR = "out"


def _repo_dir():
    """Directory holding this file, i.e. the repository root at run time."""
    return os.path.dirname(os.path.abspath(__file__))


def _sha256(path):
    """Hex digest of a file, read in bounded chunks to stay small on RAM."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    src = os.path.join(_repo_dir(), SRC_NAME)
    if not os.path.isfile(src):
        raise SystemExit("missing shipped image: %s" % src)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUT_DIR)
    dst = os.path.join(out_dir, SRC_NAME)
    # The grader normally hands us an existing empty output directory;
    # creating it when missing only matters for local smoke runs, and it
    # never touches the mode of any directory, only of the file below.
    os.makedirs(out_dir, exist_ok=True)
    # Copy straight from the repository file to the destination file.
    # No temp file and no rename: a temp file would be created mode 0600
    # and a rename would carry that mode along, leaving the output
    # unreadable to the scorer that runs as another user. A direct
    # copyfile keeps the destination readable, and we then set its mode
    # explicitly to 0644 so every user on the box can read the image.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    # Sanity: the bytes we wrote must be exactly the bytes we shipped,
    # and the file must stay inside the size cap the bounty sets, so a
    # bad build fails loudly here instead of silently shipping a wrong
    # image to the judge. Both checks are cheap and read-only.
    if _sha256(dst) != _sha256(src):
        raise SystemExit("copy mismatch: %s differs from %s" % (dst, src))
    size = os.path.getsize(dst)
    if size > 1048576:
        raise SystemExit("output over the 1 MiB cap: %d bytes" % size)
    print("wrote %s (%d bytes, sha256 %s)" % (dst, size, _sha256(dst)))


if __name__ == "__main__":
    main()
