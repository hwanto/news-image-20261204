"""News in one image, 4 December 2026 — make.fun entry.

The front page was drawn during the build with PIL: five stories
from Friday 4 December 2026 — a Houthi strike on a Saudi base, the
Sarov nuclear-centre fire, Gonzalez returning to Venezuela, a Gaza
storm that drowned a child, and the strongest El Nino on record.
This script only copies the finished page into the output folder.
It uses the standard library alone, so the grader runs it with no
network and no extra packages installed. Running it twice writes
the same bytes both times.

Usage:
    python3 ./main.py
    MAKEFUN_OUTPUT_DIR=out python3 ./main.py
"""

import os, struct, sys

_ROOT = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_ROOT, "entry.png")
_OUTDIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
_DEST = os.path.join(_OUTDIR, "entry.png")


def _validate(path):
    """Complain on stderr when the image breaks the entry rules."""
    blob = open(path, "rb").read()
    if len(blob) > 1048576:
        print("entry.png is over the 1 MiB limit: %d bytes" % len(blob), file=sys.stderr)
    elif blob[:8] != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG", file=sys.stderr)
    elif len(blob) < 24 or blob[12:16] != b"IHDR":
        print("entry.png has no IHDR chunk", file=sys.stderr)
    else:
        w, h = struct.unpack(">II", blob[16:24])
        if (w, h) != (1024, 1024):
            print("entry.png is %dx%d, expected 1024x1024" % (w, h), file=sys.stderr)


def _main():
    blob = open(_SRC, "rb").read()
    os.makedirs(_OUTDIR, exist_ok=True)
    with open(_DEST, "wb") as fh:
        fh.write(blob)
    # The grader reads the output as another user, so the file must
    # be world-readable whatever this machine's umask is.
    os.chmod(_DEST, 0o644)
    _validate(_DEST)
    print("Wrote %s (%d bytes)" % (_DEST, os.path.getsize(_DEST)))


if __name__ == "__main__":
    _main()
