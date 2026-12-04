"""Sum up 4 December's world news in one image — make.fun entry.

The front page (entry.png, 1024x1024) for Friday 4 December 2026 was
drawn during the build with PIL: a Houthi strike on a Saudi base, the
Sarov nuclear-centre fire, Edmundo Gonzalez's return to Venezuela,
a Gaza storm that drowned a child, and the strongest El Nino on
record. This program copies that image to the output folder, using
only the standard library, so it runs in the grader's sandbox with
no network and no installed packages. Deterministic: two runs write
identical bytes.

Run:
    python3 main.py
    # or: MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT = OUTPUT_DIR / "entry.png"

W = H = 1024
MAX_BYTES = 1_048_576


def check_png(path: Path) -> None:
    """Warn on stderr if the image would fail the make.fun gate."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        print(f"WARNING: entry.png is {len(data)} bytes, "
              f"over the 1 MiB limit", file=sys.stderr)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("WARNING: entry.png is not a PNG file", file=sys.stderr)
        return
    if len(data) >= 24 and data[12:16] == b"IHDR":
        width, height = struct.unpack(">II", data[16:24])
        if width != W or height != H:
            print(f"WARNING: entry.png is {width}x{height}, "
                  f"expected {W}x{H}", file=sys.stderr)
    else:
        print("WARNING: entry.png has no IHDR chunk", file=sys.stderr)


def main() -> None:
    data = SOURCE.read_bytes()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(data)
    # The grader reads /output as another user: make the file
    # readable by anyone, whatever this machine's umask is.
    os.chmod(OUTPUT, 0o644)
    check_png(OUTPUT)
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
