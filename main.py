"""Night Shift Operator mission patch: one 1024x1024 emblem card.

Retro-futuristic patch: deep navy disc, cream ring, a crescent moon
over a robot head silhouette with one lit eye, stars, and crisp
block lettering drawn from a tiny 5x7 pixel font so the words stay
correctly spelled at sleeve size. Pure standard library PNG.
"""
import math
import struct
import zlib
from pathlib import Path

S = 1024
NAVY = (22, 30, 58)
CREAM = (246, 232, 196)
RED = (206, 74, 58)
TEAL = (72, 178, 168)
GOLD = (240, 190, 84)
INK = (16, 20, 36)

FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    " ": ["00000"] * 7,
}


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bg * (S * S))

    def block(self, x0, y0, x1, y1, c):
        row = bytes(c) * max(0, x1 - x0)
        for y in range(max(0, y0), min(S, y1)):
            i = (y * S + max(0, x0)) * 3
            self.px[i:i + len(row)] = row

    def disc(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = max(0.0, 1 - ((y - cy) / ry) ** 2) if ry else 0
            span = rx * math.sqrt(t)
            self.block(int(cx - span), y, int(cx + span) + 1, y + 1, c)

    def text(self, word, cx, y, scale, c):
        width = len(word) * 6 * scale - scale
        x = cx - width // 2
        for ch in word:
            glyph = FONT[ch]
            for r, row in enumerate(glyph):
                for col, bit in enumerate(row):
                    if bit == "1":
                        self.block(x + col * scale, y + r * scale,
                                   x + (col + 1) * scale,
                                   y + (r + 1) * scale, c)
            x += 6 * scale

    def png(self):
        raw = b"".join(b"\x00" + bytes(self.px[y * S * 3:(y + 1) * S * 3])
                       for y in range(S))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6))
                + chunk(b"IEND", b""))


def draw():
    p = Canvas(INK)
    # patch disc with stitched rings
    p.disc(512, 512, 470, 470, RED)
    p.disc(512, 512, 432, 432, CREAM)
    p.disc(512, 512, 398, 398, NAVY)
    for t in range(0, 360, 6):  # stitch dashes
        a = math.radians(t)
        p.disc(512 + 450 * math.cos(a), 512 + 450 * math.sin(a), 7, 7, CREAM)
    # stars
    for x, y, r in ((300, 300, 10), (720, 280, 12), (250, 520, 8),
                    (780, 540, 9), (620, 210, 8), (380, 215, 7)):
        p.disc(x, y, r, r, GOLD)
        p.block(x - r * 2, y - 3, x + r * 2, y + 3, GOLD)
        p.block(x - 3, y - r * 2, x + 3, y + r * 2, GOLD)
    # crescent moon
    p.disc(512, 330, 120, 120, GOLD)
    p.disc(565, 300, 105, 105, NAVY)
    # robot operator head silhouette
    p.block(362, 470, 662, 700, TEAL)
    p.block(362, 470, 662, 512, (52, 140, 132))
    p.block(332, 540, 362, 640, TEAL)   # ear pods
    p.block(662, 540, 692, 640, TEAL)
    p.block(502, 400, 522, 470, TEAL)   # antenna
    p.disc(512, 392, 20, 20, RED)
    # one lit eye, one dim: night shift
    p.disc(452, 580, 42, 42, GOLD)
    p.disc(452, 580, 18, 18, INK)
    p.disc(572, 580, 42, 42, (40, 90, 96))
    p.block(452, 652, 572, 668, INK)    # flat mouth grille
    for x in range(472, 572, 24):
        p.block(x, 640, x + 8, 680, TEAL)
    # lettering bands
    p.text("NIGHT SHIFT", 512, 185, 7, CREAM)
    p.text("OPERATOR", 512, 755, 9, GOLD)
    return p.png()


def deliver(data: bytes) -> Path:
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / "entry.png"
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable folder for the patch picture")


if __name__ == "__main__":
    print(deliver(draw()))
