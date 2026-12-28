"""The Cat Who Definitely Didn't Touch the Sofa - make.fun entry.

Draws a flat-colour 1024x1024 PNG with only the standard library:
a scratched, dented sofa, a toppled cushion, and a very innocent cat.
"""
import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
pixels = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            pixels[i:i + 3] = bytes(color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        rect(int(cx - half), y, int(cx + half) + 1, y + 1, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = width / 2
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s / steps
        y = y0 + (y1 - y0) * s / steps
        ellipse(x, y, r, r, color)


def triangle(p1, p2, p3, color):
    min_y = int(min(p1[1], p2[1], p3[1]))
    max_y = int(max(p1[1], p2[1], p3[1]))
    for y in range(min_y, max_y + 1):
        xs = []
        for (ax, ay), (bx, by) in ((p1, p2), (p2, p3), (p3, p1)):
            if ay == by:
                continue
            if min(ay, by) <= y <= max(ay, by):
                xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
        if len(xs) >= 2:
            rect(int(min(xs)), y, int(max(xs)) + 1, y + 1, color)


# Palette
WALL = (246, 231, 203)
WALL_DARK = (238, 217, 182)
FLOOR = (196, 141, 96)
FLOOR_DARK = (176, 122, 80)
RUG = (168, 74, 74)
RUG_EDGE = (128, 52, 58)
SOFA = (74, 128, 140)
SOFA_LIGHT = (96, 152, 164)
SOFA_DARK = (52, 98, 110)
CUSHION = (110, 168, 178)
CUSHION_DARK = (82, 136, 148)
WOOD = (110, 72, 44)
SCRATCH = (226, 232, 222)
CAT = (240, 158, 74)
CAT_DARK = (214, 122, 48)
CAT_CREAM = (252, 230, 198)
PINK = (244, 150, 160)
INK = (42, 38, 44)
WHITE = (255, 252, 246)
GLASS = (178, 218, 232)
SUN = (252, 205, 92)


def draw_scene():
    # Wall and floor
    rect(0, 0, W, 700, WALL)
    rect(0, 700, W, H, FLOOR)
    rect(0, 688, W, 706, WALL_DARK)
    for x in range(0, W, 128):
        rect(x, 706, x + 4, H, FLOOR_DARK)

    # Window with sun, for depth
    rounded_rect(72, 84, 356, 400, 18, WOOD)
    rect(92, 104, 336, 380, GLASS)
    ellipse(268, 176, 44, 44, SUN)
    ellipse(168, 300, 86, 34, WHITE)
    ellipse(238, 282, 70, 30, WHITE)
    rect(206, 104, 222, 380, WOOD)
    rect(92, 232, 336, 248, WOOD)

    # Picture frame on the right wall
    rounded_rect(806, 96, 952, 272, 10, WOOD)
    rect(824, 114, 934, 254, (250, 240, 218))
    ellipse(879, 168, 34, 34, SUN)
    triangle((824, 254), (884, 176), (934, 254), (120, 160, 120))

    # Rug
    ellipse(512, 884, 470, 118, RUG_EDGE)
    ellipse(512, 884, 438, 102, RUG)
    ellipse(512, 884, 360, 76, (188, 96, 92))

    # Sofa legs
    for x in (168, 612):
        rect(x, 742, x + 30, 820, WOOD)

    # Sofa back and arms
    rounded_rect(128, 330, 688, 640, 56, SOFA_DARK)
    rounded_rect(148, 350, 668, 620, 48, SOFA)
    # Back cushions
    rounded_rect(176, 372, 400, 580, 36, SOFA_LIGHT)
    rounded_rect(416, 372, 640, 580, 36, SOFA_LIGHT)
    # Seat base
    rounded_rect(128, 580, 688, 762, 40, SOFA_DARK)
    # Seat cushions
    rounded_rect(176, 572, 400, 692, 32, CUSHION)
    rounded_rect(416, 572, 640, 692, 32, CUSHION)
    # Arms on top of everything sofa-side
    rounded_rect(104, 470, 196, 740, 42, SOFA)
    rounded_rect(620, 470, 712, 740, 42, SOFA)
    ellipse(150, 486, 46, 30, SOFA_LIGHT)
    ellipse(666, 486, 46, 30, SOFA_LIGHT)

    # Cat-shaped dent on the right seat cushion
    ellipse(528, 634, 92, 40, CUSHION_DARK)
    ellipse(528, 628, 78, 32, (70, 118, 130))
    ellipse(462, 610, 30, 24, (70, 118, 130))   # where the head was
    thick_line(596, 646, 636, 612, 16, (70, 118, 130))  # tail groove

    # Claw scratches: pale triple slashes on arm and back cushion
    for i in range(3):
        thick_line(126 + i * 22, 540, 104 + i * 22, 660, 7, SCRATCH)
        thick_line(250 + i * 26, 408, 226 + i * 26, 520, 7, SCRATCH)
        thick_line(640 + i * 20, 560, 622 + i * 20, 668, 6, SCRATCH)

    # Fur tufts on the dented cushion and floor
    for cx, cy in ((486, 622), (540, 646), (574, 618), (512, 658),
                   (700, 842), (330, 868)):
        for dx, dy in ((-14, -8), (0, -16), (14, -8), (-8, 4), (10, 4)):
            thick_line(cx, cy, cx + dx, cy + dy, 5, CAT)

    # Toppled cushion on the floor, leaning in front of the sofa
    ellipse(356, 846, 128, 52, CUSHION_DARK)
    ellipse(356, 836, 122, 48, CUSHION)
    ellipse(356, 830, 88, 30, (130, 186, 194))
    for i in range(3):
        thick_line(300 + i * 24, 812, 286 + i * 24, 858, 6, SCRATCH)

    # The innocent cat, sitting beside the sofa on the right
    # Tail curling around the side
    thick_line(884, 884, 958, 860, 34, CAT)
    thick_line(958, 860, 962, 792, 30, CAT)
    thick_line(962, 792, 938, 756, 26, CAT_DARK)
    # Body: layered ellipses, sitting upright
    ellipse(828, 800, 104, 118, CAT)
    ellipse(828, 836, 66, 82, CAT_CREAM)
    # Haunches
    ellipse(740, 876, 52, 44, CAT)
    ellipse(916, 876, 52, 44, CAT)
    # Front legs together, paws side by side
    rounded_rect(788, 800, 824, 914, 16, CAT)
    rounded_rect(832, 800, 868, 914, 16, CAT)
    ellipse(806, 916, 28, 16, CAT_CREAM)
    ellipse(850, 916, 28, 16, CAT_CREAM)
    # Body stripes
    for y in (742, 782, 822):
        thick_line(738, y, 776, y + 10, 10, CAT_DARK)
        thick_line(918, y, 880, y + 10, 10, CAT_DARK)
    # Ears
    triangle((756, 596), (736, 486), (816, 548), CAT)
    triangle((900, 596), (920, 486), (840, 548), CAT)
    triangle((764, 578), (752, 512), (800, 550), PINK)
    triangle((892, 578), (904, 512), (856, 550), PINK)
    # Head
    ellipse(828, 628, 108, 96, CAT)
    ellipse(828, 668, 62, 48, CAT_CREAM)
    # Forehead stripes
    for x in (796, 828, 860):
        thick_line(x, 540, x, 574, 9, CAT_DARK)
    # Big round innocent eyes, pupils looking up and away to the left
    ellipse(782, 626, 27, 31, WHITE)
    ellipse(874, 626, 27, 31, WHITE)
    ellipse(770, 614, 13, 16, INK)
    ellipse(862, 614, 13, 16, INK)
    ellipse(765, 606, 5, 6, WHITE)
    ellipse(857, 606, 5, 6, WHITE)
    # Raised innocent brows
    thick_line(752, 584, 806, 574, 7, CAT_DARK)
    thick_line(850, 574, 904, 584, 7, CAT_DARK)
    # Nose and tiny mouth
    triangle((816, 664), (840, 664), (828, 678), PINK)
    thick_line(828, 678, 828, 690, 5, INK)
    thick_line(828, 690, 812, 700, 5, INK)
    thick_line(828, 690, 844, 700, 5, INK)
    # Whiskers
    for dy in (-12, 2, 16):
        thick_line(760, 668 + dy, 676, 656 + dy * 2, 4, WHITE)
        thick_line(896, 668 + dy, 980, 656 + dy * 2, 4, WHITE)
    # Blush of innocence
    ellipse(742, 676, 20, 12, PINK)
    ellipse(914, 676, 20, 12, PINK)
    # A small halo: this cat has definitely done nothing wrong.
    ellipse(828, 468, 58, 16, SUN)
    ellipse(828, 468, 44, 9, WALL)
    # Button and piping so the toppled cushion reads as a cushion.
    ellipse(356, 832, 14, 8, CUSHION_DARK)
    ellipse(356, 836, 104, 38, (130, 186, 194))
    ellipse(356, 834, 92, 30, CUSHION)
    ellipse(356, 832, 12, 7, CUSHION_DARK)
    for i in range(3):
        thick_line(300 + i * 24, 812, 286 + i * 24, 858, 6, SCRATCH)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(pixels[y * W * 3:(y + 1) * W * 3])
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


def main():
    draw_scene()
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    write_png(out_dir / "entry.png")


if __name__ == "__main__":
    main()
