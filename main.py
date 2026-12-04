"""Sum up 4 December's world news in one image — make.fun entry.

Draws a newspaper front page (entry.png, 1024x1024) for Friday
4 December 2026 with PIL: a Houthi strike on a Saudi base, the
Sarov nuclear-centre fire, Edmundo Gonzalez's return to Venezuela,
a Gaza storm that drowned a child, and the strongest El Nino on
record. Every illustration is drawn from simple shapes; no
copyrighted images, no network. Deterministic: two runs write
identical bytes.

Run:
    python3 main.py
    # or: MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import math
import os
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT = OUTPUT_DIR / "entry.png"

W = H = 1024
MAX_BYTES = 1_048_576

PAPER = (246, 239, 221)
INK = (26, 26, 26)
MUTED = (90, 82, 68)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SANS = str(FONT_DIR / "DejaVuSans.ttf")
SANS_BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Split text into lines that fit max_w pixels."""
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def fit_font(draw, text, path, size, max_w):
    """Largest font size (<= size) that fits text on one line."""
    while size > 10:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return font(path, 10)


def headline_bar(draw, box, text, color, size=34):
    """Coloured bar with a white bold headline, fitted to one line."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=color)
    fnt = fit_font(draw, text, SANS_BOLD, size, x1 - x0 - 24)
    draw.text((x0 + 14, y0 + (y1 - y0 - fnt.size) // 2 - 2),
              text, font=fnt, fill=(255, 255, 255))


def caption(draw, box, text, size=25):
    """Wrapped caption text inside box, left aligned."""
    x0, y0, x1, y1 = box
    fnt = font(SANS, size)
    lh = size + 6
    for i, line in enumerate(wrap(draw, text, fnt, x1 - x0)):
        draw.text((x0, y0 + i * lh), line, font=fnt, fill=INK)


def panel(draw, box, headline, color, art, text, cap_size=25,
          bar_h=52, head_size=34):
    """One story: headline bar, illustration band, caption."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, outline=INK, width=3)
    headline_bar(draw, (x0, y0, x1, y0 + bar_h), headline, color,
                 size=head_size)
    cap_h = cap_size * 2 + 18
    art(draw, (x0 + 3, y0 + bar_h, x1 - 3, y1 - cap_h), text)
    caption(draw, (x0 + 12, y1 - cap_h + 8, x1 - 12, y1 - 6),
            text, size=cap_size)
    return box


def masthead(draw):
    draw.text((W // 2, 24), "4 DECEMBER 2026",
              font=font(SERIF_BOLD, 88), fill=INK, anchor="ma")
    draw.text((W // 2, 128), "FRIDAY  ·  THE WORLD IN ONE PAGE",
              font=font(SANS, 26), fill=MUTED, anchor="ma")
    draw.line([(24, 168), (W - 24, 168)], fill=INK, width=3)
    draw.line([(24, 174), (W - 24, 174)], fill=INK, width=1)


def art_lead(draw, box, _text):
    """Desert night, Saudi base, missile streak, explosion."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # Sky bands: dusk orange to deep blue.
    for i, c in enumerate([(232, 148, 74), (214, 120, 62),
                           (120, 80, 90), (52, 62, 96)]):
        draw.rectangle([x0, y0 + i * h // 4, x1, y0 + (i + 1) * h // 4],
                       fill=c)
    # Low sun.
    draw.ellipse([x0 + w * 0.62, y0 + h * 0.18, x0 + w * 0.78,
                  y0 + h * 0.18 + w * 0.16], fill=(245, 214, 130))
    # Sand.
    draw.rectangle([x0, y0 + h * 0.62, x1, y1], fill=(196, 158, 104))
    draw.polygon([(x0, y0 + h * 0.62), (x0 + w * 0.35, y0 + h * 0.5),
                  (x0 + w * 0.7, y0 + h * 0.62)], fill=(176, 138, 88))
    # Base buildings.
    for bx, bw, bh in [(0.06, 0.16, 0.22), (0.26, 0.10, 0.16),
                       (0.78, 0.14, 0.26)]:
        draw.rectangle([x0 + w * bx, y1 - h * bh, x0 + w * (bx + bw),
                        y1 - 4], fill=(84, 78, 70))
    # Watchtower, left of the blast.
    draw.rectangle([x0 + w * 0.30, y0 + h * 0.50, x0 + w * 0.325,
                    y1 - 4], fill=(84, 78, 70))
    draw.rectangle([x0 + w * 0.285, y0 + h * 0.45, x0 + w * 0.34,
                    y0 + h * 0.51], fill=(84, 78, 70))
    # Missile streak: long white trail down to the blast.
    draw.line([(x0 + w * 0.66, y0 + h * 0.06),
               (x0 + w * 0.50, y0 + h * 0.44)], fill=(255, 240, 200),
              width=5)
    draw.line([(x0 + w * 0.63, y0 + h * 0.14),
               (x0 + w * 0.52, y0 + h * 0.38)], fill=(255, 255, 255),
              width=2)
    # Explosion burst: layered 6-point stars.
    cx, cy = x0 + w * 0.47, y0 + h * 0.52
    for r, c in [(58, (214, 48, 24)), (42, (240, 120, 30)),
                 (26, (250, 200, 60))]:
        pts = []
        for k in range(12):
            ang = k * math.pi / 6
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang),
                        cy + rr * math.sin(ang)))
        draw.polygon(pts, fill=c)
    # Smoke puffs.
    for sx, sy, sr in [(0.36, 0.30, 16), (0.40, 0.22, 20),
                       (0.55, 0.26, 14)]:
        draw.ellipse([x0 + w * sx - sr, y0 + h * sy - sr,
                      x0 + w * sx + sr, y0 + h * sy + sr],
                     fill=(96, 92, 88))

def art_sarov(draw, box, _text):
    """Nuclear centre: dome, cooling tower, fire glow, smoke."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=(198, 208, 216))
    draw.rectangle([x0, y0 + h * 0.72, x1, y1], fill=(150, 158, 158))
    # Dome building (top half of an ellipse).
    draw.pieslice([x0 + w * 0.06, y0 + h * 0.30, x0 + w * 0.40,
                   y0 + h * 1.10], 180, 360, fill=(120, 128, 134))
    draw.rectangle([x0 + w * 0.06, y0 + h * 0.68, x0 + w * 0.40, y1],
                   fill=(120, 128, 134))
    # Cooling tower: trapezoid with rim.
    draw.polygon([(x0 + w * 0.55, y1), (x0 + w * 0.59, y0 + h * 0.28),
                  (x0 + w * 0.77, y0 + h * 0.28), (x0 + w * 0.81, y1)],
                 fill=(168, 176, 180))
    draw.ellipse([x0 + w * 0.58, y0 + h * 0.22, x0 + w * 0.78,
                  y0 + h * 0.36], fill=(140, 148, 152))
    # Fire glow and flame at the tower base, fully inside the band.
    fx, fy = x0 + w * 0.68, y1 - 18
    draw.ellipse([fx - 34, fy - 22, fx + 34, fy + 18],
                 fill=(240, 140, 50))
    for r, c in [(24, (214, 48, 24)), (17, (240, 120, 30)),
                 (10, (250, 200, 60))]:
        pts = []
        for k in range(12):
            ang = k * math.pi / 6
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((fx + rr * math.cos(ang),
                        fy + rr * math.sin(ang)))
        draw.polygon(pts, fill=c)
    # Smoke puffs.
    for sx, sy, sr in [(0.62, 0.16, 9), (0.68, 0.08, 11),
                       (0.74, 0.14, 8)]:
        draw.ellipse([x0 + w * sx - sr, y0 + h * sy - sr,
                      x0 + w * sx + sr, y0 + h * sy + sr],
                     fill=(110, 108, 104))
    # Fence.
    draw.line([(x0, y0 + h * 0.86), (x1, y0 + h * 0.86)],
              fill=(90, 94, 96), width=2)


def art_venezuela(draw, box, _text):
    """Airplane landing, runway, crowd, Venezuelan flag."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=(176, 214, 235))
    # Sun and clouds.
    draw.ellipse([x0 + w * 0.82, y0 + h * 0.06, x0 + w * 0.96,
                  y0 + h * 0.06 + w * 0.14], fill=(250, 220, 120))
    for cx in (0.10, 0.55):
        draw.ellipse([x0 + w * cx, y0 + h * 0.12, x0 + w * (cx + 0.16),
                      y0 + h * 0.30], fill=(255, 255, 255))
    # Flag on a pole (yellow, blue, red).
    px = x0 + w * 0.08
    draw.line([(px, y0 + h * 0.30), (px, y0 + h * 0.92)],
              fill=(60, 60, 60), width=3)
    for i, c in enumerate([(252, 210, 0), (0, 56, 147), (207, 20, 43)]):
        draw.rectangle([px + 3, y0 + h * (0.30 + i * 0.09),
                        px + w * 0.24, y0 + h * (0.39 + i * 0.09)],
                       fill=c)
    # Airplane silhouette: thick fuselage, swept wings, tail fin.
    ay = y0 + h * 0.48
    draw.polygon([(x0 + w * 0.30, ay - 3), (x0 + w * 0.88, ay - 7),
                  (x0 + w * 0.94, ay), (x0 + w * 0.88, ay + 7),
                  (x0 + w * 0.30, ay + 9)], fill=(38, 52, 78))
    draw.polygon([(x0 + w * 0.54, ay - 4), (x0 + w * 0.60, ay - 18),
                  (x0 + w * 0.66, ay - 4)], fill=(38, 52, 78))
    draw.polygon([(x0 + w * 0.32, ay - 4), (x0 + w * 0.30, ay - 16),
                  (x0 + w * 0.38, ay - 4)], fill=(38, 52, 78))
    for wx in (0.72, 0.78, 0.84):
        draw.ellipse([x0 + w * wx, ay + 1, x0 + w * wx + 5, ay + 6],
                     fill=(200, 220, 240))
    # Runway with dashes.
    draw.rectangle([x0, y0 + h * 0.82, x1, y1], fill=(74, 78, 84))
    for dx in range(0, 10):
        draw.rectangle([x0 + w * (0.03 + dx * 0.10), y0 + h * 0.90,
                        x0 + w * (0.08 + dx * 0.10), y0 + h * 0.93],
                       fill=(255, 255, 255))
    # Crowd: heads and shoulders along the runway edge.
    for i in range(9):
        cx = x0 + w * (0.30 + i * 0.075)
        draw.ellipse([cx - 5, y0 + h * 0.68, cx + 5, y0 + h * 0.68 + 10],
                     fill=(52, 44, 38))
        draw.rectangle([cx - 7, y0 + h * 0.68 + 10, cx + 7,
                        y0 + h * 0.82], fill=(150, 60, 50)
                       if i % 3 == 0 else (60, 90, 140))


def art_gaza(draw, box, _text):
    """Storm rain over flooded tents."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=(158, 168, 176))
    # Rain: diagonal streaks (fixed positions, deterministic).
    for i in range(28):
        rx = x0 + w * ((i * 0.037 + 0.02) % 1.0)
        ry = y0 + h * ((i * 0.11) % 0.75)
        draw.line([(rx, ry), (rx - 7, ry + 14)], fill=(226, 232, 238),
                  width=2)
    # Flood water.
    draw.rectangle([x0, y0 + h * 0.72, x1, y1], fill=(96, 128, 158))
    for wy in (0.78, 0.88):
        for k in range(6):
            draw.arc([x0 + w * (k * 0.17), y0 + h * wy,
                      x0 + w * (k * 0.17 + 0.16), y0 + h * (wy + 0.10)],
                     180, 360, fill=(220, 232, 240), width=2)
    # Tents: triangles with poles.
    for tx, tw, c in [(0.08, 0.24, (240, 232, 210)),
                      (0.38, 0.24, (52, 96, 168)),
                      (0.68, 0.24, (240, 232, 210))]:
        bx0, bx1 = x0 + w * tx, x0 + w * (tx + tw)
        draw.polygon([(bx0, y0 + h * 0.74), ((bx0 + bx1) / 2, y0 + h * 0.34),
                      (bx1, y0 + h * 0.74)], fill=c)
        draw.line([((bx0 + bx1) / 2, y0 + h * 0.34),
                   ((bx0 + bx1) / 2, y0 + h * 0.74)],
                  fill=(60, 60, 60), width=2)
        draw.polygon([((bx0 + bx1) / 2 - 8, y0 + h * 0.74),
                      ((bx0 + bx1) / 2, y0 + h * 0.58),
                      ((bx0 + bx1) / 2 + 8, y0 + h * 0.74)],
                     fill=(60, 60, 60))


def art_elnino(draw, box, _text):
    """Blazing sun, globe, heat waves, thermometer."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=(250, 232, 190))
    # Sun with rays.
    sx, sy, sr = x0 + w * 0.16, y0 + h * 0.30, 26
    for k in range(12):
        ang = k * math.pi / 6
        draw.line([(sx + (sr + 4) * math.cos(ang),
                    sy + (sr + 4) * math.sin(ang)),
                   (sx + (sr + 16) * math.cos(ang),
                    sy + (sr + 16) * math.sin(ang))],
                  fill=(232, 140, 40), width=3)
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                 fill=(245, 180, 60))
    # Globe: ocean with land blobs.
    gx, gy, gr = x0 + w * 0.58, y0 + h * 0.52, 40
    draw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr],
                 fill=(72, 130, 196))
    for lx, ly, lr in [(-0.45, -0.35, 12), (0.35, -0.15, 10),
                       (-0.1, 0.45, 13), (0.45, 0.4, 8)]:
        draw.ellipse([gx + gr * lx - lr, gy + gr * ly - lr * 0.7,
                      gx + gr * lx + lr, gy + gr * ly + lr * 0.7],
                     fill=(96, 160, 90))
    draw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=INK,
                 width=2)
    # Heat waves above the globe.
    for wx in (0.42, 0.58, 0.74):
        pts = []
        for t in range(21):
            pts.append((x0 + w * wx + t * 1.2,
                        y0 + h * 0.12 + 6 * math.sin(t * 0.6)))
        draw.line(pts, fill=(214, 90, 40), width=2)
    # Thermometer.
    tx = x0 + w * 0.88
    draw.rounded_rectangle([tx - 7, y0 + h * 0.30, tx + 7,
                            y0 + h * 0.82], radius=7,
                           outline=INK, width=2, fill=(255, 255, 255))
    draw.ellipse([tx - 13, y0 + h * 0.80, tx + 13, y0 + h * 0.80 + 26],
                 fill=(214, 48, 24), outline=INK, width=2)
    draw.rectangle([tx - 4, y0 + h * 0.38, tx + 4, y0 + h * 0.84],
                   fill=(214, 48, 24))


def footer(draw):
    draw.line([(24, 962), (W - 24, 962)], fill=INK, width=1)
    draw.text((W // 2, 972), "FIVE STORIES  ·  ONE DAY  ·  4 DECEMBER 2026",
              font=font(SANS, 22), fill=MUTED, anchor="ma")


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    panel(draw, (24, 186, 1000, 516),
          "HOUTHI STRIKE KILLS SYRIA NAVY CHIEF", (122, 31, 31),
          art_lead,
          "Houthi forces strike a Saudi military base, killing "
          "Syria's navy commander and three officers.")
    grid = [
        ((24, 528, 494, 734), "SAROV NUCLEAR FIRE KILLS 5",
         (43, 63, 90), art_sarov,
         "Fire at Russia's Sarov nuclear centre kills five staff; "
         "radiation said to be normal."),
        ((506, 528, 1000, 734), "GONZALEZ RETURNS TO VENEZUELA",
         (31, 92, 61), art_venezuela,
         "Exiled leader Gonzalez lands home after two years in Spain, "
         "crowds cheer."),
        ((24, 746, 494, 952), "GAZA STORM DROWNS CHILD",
         (74, 60, 48), art_gaza,
         "A child drowns as storms flood Gaza's tents and displace "
         "thousands more."),
        ((506, 746, 1000, 952), "STRONGEST EL NIÑO ON RECORD",
         (20, 85, 90), art_elnino,
         "WMO: the strongest El Niño on record will last to March "
         "2027; November tops 2°C."),
    ]
    for box, head, color, art, text in grid:
        panel(draw, box, head, color, art, text, cap_size=20,
              bar_h=44, head_size=26)
    footer(draw)
    return img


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
    img = draw_page()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    img.save(OUTPUT, format="PNG")
    check_png(OUTPUT)
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
