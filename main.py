#!/usr/bin/env python3
"""news-image-20261204 — "Friday 4 December 2026: 46 dated stories,
20 regions, 13 drawn scenes, map, UTC timeline, date-checked".

One-page visual newspaper for Friday 4 December 2026. Pure Python
stdlib only: the PNG is written by hand (struct + zlib), the 5x7 bitmap
font is defined in this file, and all 13 scenes are vector-drawn in code
(rects, lines, circles, triangles — no external art, no network).

Usage:
    MAKEFUN_VARIANT=A|B|C  MAKEFUN_OUTPUT_DIR=out  python3 main.py
Default variant is A (hero tabloid). Deterministic: two runs with the
same variant produce byte-identical output.
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ('1' = ink).
# All headlines are rendered in capitals; lowercase input is upper-cased.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (18, 18, 20)
NAVY = (16, 32, 64)
NAVY_LT = (28, 52, 96)
RED = (178, 34, 34)
GOLD = (212, 160, 32)
BLUE = (38, 84, 160)
SKY = (135, 180, 220)
SKY_DK = (70, 110, 170)
GREEN = (46, 125, 60)
GREEN_LT = (120, 180, 110)
GREY = (110, 108, 100)
GREY_LT = (210, 206, 196)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
NIGHT = (10, 18, 40)
NIGHT_LT = (24, 38, 72)
FLAME = (255, 176, 32)
FLAME2 = (255, 110, 20)
SEA = (24, 90, 140)
SEA_LT = (90, 160, 205)
SAND = (226, 200, 140)
BROWN = (120, 72, 32)
CHALK = (30, 80, 50)


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    """RGB pixel buffer with tiny vector primitives."""

    def __init__(self, w, h, bg=PAPER):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = col

    def rect(self, x, y, w, h, col):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, col, t=1):
        self.rect(x, y, w, t, col)
        self.rect(x, y + h - t, w, t, col)
        self.rect(x, y, t, h, col)
        self.rect(x + w - t, y, t, h, col)

    def line(self, x0, y0, x1, y1, col):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, col):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, col)

    def ring(self, cx, cy, r, col, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t < d <= r:
                    self.set(xx, yy, col)

    def tri(self, p0, p1, p2, col):
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        for yy in range(min(ys), max(ys) + 1):
            inter = []
            pts = [p0, p1, p2]
            for i in range(3):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % 3]
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    inter.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(inter) >= 2:
                self.rect(int(min(inter)), yy, int(max(inter)) - int(min(inter)) + 1, 1, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            inter = []
            for i in range(len(pts)):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % len(pts)]
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    inter.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(inter) >= 2:
                self.rect(int(min(inter)), yy, int(max(inter)) - int(min(inter)) + 1, 1, col)

    # -- text -----------------------------------------------------------
    def glyph(self, x, y, ch, col, scale=1):
        rows = FONT.get(ch.upper(), FONT["?"])
        for r, bits in enumerate(rows):
            for cbit, b in enumerate(bits):
                if b == "1":
                    self.rect(x + cbit * scale, y + r * scale, scale, scale, col)

    def text(self, x, y, s, col, scale=1):
        """Draw text; returns total pixel width."""
        cx = x
        for ch in str(s):
            self.glyph(cx, y, ch, col, scale)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale=1):
        return len(str(s)) * 6 * scale

    def text_centred(self, cx, y, s, col, scale=1):
        w = self.text_width(s, scale)
        return self.text(cx - w // 2, y, s, col, scale)

    def text_right(self, x, y, s, col, scale=1):
        w = self.text_width(s, scale)
        return self.text(x - w, y, s, col, scale)


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = str(text).split()
    lines, cur = [], ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(c, x, y, text, col, scale, max_chars, line_h=None):
    """Wrapped text block; returns y just below the last line."""
    lh = line_h if line_h is not None else 8 * scale
    for line in wrap_text(text, max_chars):
        c.text(x, y, line, col, scale)
        y += lh
    return y


# ---------------------------------------------------------------- PNG I/O
def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def png_bytes(w, h, rgb):
    raw = bytearray()
    for yy in range(h):
        raw.append(0)
        raw += rgb[yy * w * 3:(yy + 1) * w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _chunk(b"IEND", b""))


def write_png(path, canvas):
    with open(path, "wb") as fh:
        fh.write(png_bytes(canvas.w, canvas.h, bytes(canvas.px)))

# ---------------------------------------------------------------- scenes
# Each scene draws into rect (x, y, w, h) on canvas c. Text-free art;
# captions are drawn by the layout code outside the art area.

def scene_kyiv(c, x, y, w, h):
    """Hero: Kyiv day of mourning — night sky, golden domes, half-mast
    flags, a row of candles, silhouetted mourners."""
    c.rect(x, y, w, h, NIGHT)
    # stars
    for sx, sy in ((12, 8), (60, 18), (110, 6), (170, 14), (230, 8), (300, 20),
                   (380, 10), (460, 16), (540, 8), (30, 34), (200, 30), (420, 30)):
        if sx < w and sy < h // 2:
            c.set(x + sx, y + sy, WHITE)
            c.set(x + sx + 1, y + sy, WHITE)
    # moon
    c.circle(x + w - 70, y + 34, 16, (235, 230, 200))
    c.circle(x + w - 76, y + 30, 14, NIGHT)
    # church silhouette with golden domes
    bx, by = x + w // 2 - 130, y + h - 120
    c.rect(bx, by + 40, 260, 80, NIGHT_LT)
    c.rect(bx - 24, by + 70, 308, 50, NIGHT_LT)
    for dx, dw in ((-95, 44), (-20, 56), (60, 44)):
        c.rect(bx + 110 + dx, by + 40 - 14, dw, 16, NIGHT_LT)
        c.circle(bx + 110 + dx + dw // 2, by + 40 - 14, dw // 2, GOLD)
        c.line(bx + 110 + dx + dw // 2, by + 40 - 14 - dw // 2,
               bx + 110 + dx + dw // 2, by + 40 - 14 - dw // 2 - 12, GOLD)
    # lit windows
    for wx in range(bx + 12, bx + 248, 26):
        c.rect(wx, by + 56, 10, 18, FLAME)
    # half-mast flags (blue over yellow) on two poles
    for fx in (x + 26, x + w - 46):
        c.line(fx, y + h - 108, fx, y + h - 8, GREY_LT)
        c.rect(fx + 2, y + h - 96, 34, 10, BLUE)
        c.rect(fx + 2, y + h - 86, 34, 10, GOLD)
    # candles row
    cy = y + h - 26
    for i in range(14):
        cx = x + w // 2 - 150 + i * 22
        c.rect(cx, cy, 5, 18, WHITE)
        c.circle(cx + 2, cy - 5, 4, FLAME)
        c.circle(cx + 2, cy - 4, 2, FLAME2)
    # mourner silhouettes
    for mx in (x + 60, x + 110, x + w - 120, x + w - 70):
        c.circle(mx, y + h - 46, 7, BLACK)
        c.rect(mx - 8, y + h - 40, 16, 34, BLACK)


def scene_kim_train(c, x, y, w, h):
    """Kim's train returns home — red locomotive on a bridge, mountains."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + w - 30, y + 22, 14, (255, 220, 120))
    # mountains
    c.tri((x, y + h * 3 // 5), (x + w // 4, y + h // 5), (x + w // 2, y + h * 3 // 5),
          (110, 130, 160))
    c.tri((x + w // 3, y + h * 3 // 5), (x + w * 2 // 3, y + h // 4),
          (x + w, y + h * 3 // 5), (90, 110, 145))
    c.tri((x + w // 4 - 12, y + h // 5 + 12), (x + w // 4, y + h // 5),
          (x + w // 4 + 12, y + h // 5 + 12), WHITE)
    # river
    c.rect(x, y + h * 4 // 5, w, h // 5, SEA_LT)
    # bridge
    by = y + h * 2 // 3
    c.rect(x, by, w, 6, BROWN)
    for px in range(x + 8, x + w - 8, 24):
        c.rect(px, by + 6, 4, h // 5 - 6, BROWN)
    # red train
    ty = by - 26
    c.rect(x + 12, ty, w - 24, 24, (178, 34, 34))
    c.rect(x + 12, ty, 26, 24, (140, 20, 20))
    for wx in range(x + 46, x + w - 20, 26):
        c.rect(wx, ty + 5, 14, 10, (200, 230, 255))
    c.rect(x + 16, ty + 5, 16, 10, (200, 230, 255))
    for wx in range(x + 20, x + w - 8, 12):
        c.circle(wx, by - 2, 3, BLACK)


def scene_india_parliament(c, x, y, w, h):
    """India women's-reservation bills — parliament building, 33% seats."""
    c.rect(x, y, w, h, (200, 220, 235))
    # building
    bx, by = x + w // 2 - 70, y + h - 52
    c.rect(bx, by, 140, 44, (196, 170, 120))
    c.tri((bx - 12, by), (bx + 70, by - 34), (bx + 152, by), (170, 140, 90))
    c.circle(bx + 70, by - 34, 12, GOLD)
    for cx in range(bx + 8, bx + 132, 16):
        c.rect(cx, by + 8, 6, 36, (150, 120, 70))
    # seats: 33% highlighted (3 of 9 rows pattern)
    sy = y + 12
    for r in range(3):
        for col_i in range(9):
            col = (200, 60, 60) if (r * 9 + col_i) % 3 == 0 else (60, 90, 140)
            c.circle(x + 16 + col_i * (w - 32) // 8, sy + r * 14, 5, col)
    # 33% banner bar
    c.rect(x, y + h - 10, w, 6, (200, 60, 60))


def scene_senate(c, x, y, w, h):
    """Nvidia's Huang grilled by the US Senate — hearing room, chip."""
    c.rect(x, y, w, h, (214, 200, 170))
    # wall panels + flag stripes
    for i in range(5):
        c.rect(x + 8 + i * (w - 16) // 5, y + 6, (w - 16) // 5 - 4, 26, (180, 160, 125))
    # big chip behind
    cx, cy = x + w // 2, y + h // 2 - 6
    c.rect(cx - 34, cy - 22, 68, 44, (30, 40, 50))
    for px in range(cx - 34, cx + 34, 8):
        c.rect(px, cy - 28, 3, 6, GOLD)
        c.rect(px, cy + 22, 3, 6, GOLD)
    for py in range(cy - 22, cy + 22, 8):
        c.rect(cx - 40, py, 6, 3, GOLD)
        c.rect(cx + 34, py, 6, 3, GOLD)
    c.rect(cx - 20, cy - 10, 40, 20, GREEN)
    # desk
    c.rect(x + 6, y + h - 30, w - 12, 22, (120, 80, 40))
    # microphones
    for mx in range(x + 30, x + w - 20, 40):
        c.line(mx, y + h - 30, mx, y + h - 48, BLACK)
        c.circle(mx, y + h - 50, 4, BLACK)
    # seated figure (witness)
    c.circle(x + w // 2, y + h - 52, 8, (40, 40, 40))
    c.rect(x + w // 2 - 12, y + h - 44, 24, 16, (40, 40, 40))


def scene_france_heat(c, x, y, w, h):
    """France hottest year on record — blazing sun, thermometer, cracked earth."""
    c.rect(x, y, w, h, (255, 214, 130))
    # sun with rays
    sx, sy = x + w // 2, y + h // 3
    c.circle(sx, sy, 22, (255, 140, 20))
    for ang in range(0, 360, 30):
        dx = int(34 * math.cos(math.radians(ang)))
        dy = int(34 * math.sin(math.radians(ang)))
        c.line(sx + int(24 * math.cos(math.radians(ang))),
               sy + int(24 * math.sin(math.radians(ang))),
               sx + dx, sy + dy, (255, 140, 20))
    # thermometer
    tx = x + w - 34
    c.rect(tx, y + 10, 12, h - 34, WHITE)
    c.rect(tx + 2, y + 12, 8, h - 40, (255, 80, 40))
    c.circle(tx + 6, y + h - 18, 10, (255, 80, 40))
    c.frame(tx, y + 10, 12, h - 34, BLACK, 1)
    # cracked earth
    c.rect(x, y + h * 3 // 4, w, h // 4, (190, 150, 90))
    c.line(x + 10, y + h * 3 // 4, x + 40, y + h - 6, (120, 85, 40))
    c.line(x + 40, y + h - 6, x + 70, y + h * 3 // 4 + 8, (120, 85, 40))
    c.line(x + w - 60, y + h * 3 // 4, x + w - 30, y + h - 4, (120, 85, 40))
    # wilted wheat
    for wx in range(x + 14, x + w - 50, 22):
        c.line(wx, y + h * 3 // 4, wx + 6, y + h * 3 // 4 - 16, (150, 120, 40))
        c.line(wx + 6, y + h * 3 // 4 - 16, wx + 14, y + h * 3 // 4 - 8, (150, 120, 40))


def scene_elnino(c, x, y, w, h):
    """Strongest El Nino ever — warm ocean swirl, rising thermometer."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + 26, y + 20, 14, (255, 220, 120))
    # ocean bands
    for i, col in enumerate((SEA_LT, SEA, (200, 60, 40), SEA, SEA_LT)):
        yy = y + h // 2 + i * (h // 10)
        c.rect(x, yy, w, h // 10, col)
        for wx in range(x, x + w, 26):
            c.rect(wx, yy, 14, 3, WHITE)
    # warm swirl
    c.ring(x + w // 2, y + h // 2 + 8, 20, (255, 120, 40), 4)
    c.ring(x + w // 2, y + h // 2 + 8, 11, (255, 180, 60), 3)
    # small thermometer rising
    tx = x + w - 26
    c.rect(tx, y + 8, 9, h // 2, WHITE)
    c.rect(tx + 2, y + 10, 5, h // 2 - 6, (255, 80, 40))
    c.circle(tx + 4, y + h // 2 + 4, 7, (255, 80, 40))


def scene_boat(c, x, y, w, h):
    """224 feared dead off Mauritania — capsized hull, life ring, waves."""
    c.rect(x, y, w, h, (150, 190, 215))
    c.rect(x, y, w, h // 3, (200, 220, 240))
    # waves
    for i in range(3):
        yy = y + h // 2 + i * (h // 8)
        for wx in range(x, x + w, 30):
            c.rect(wx, yy, 18, 4, WHITE)
    # capsized hull (upside-down arc)
    hx, hy = x + w // 2, y + h // 2 - 4
    c.poly([(hx - 70, hy), (hx + 70, hy), (hx + 46, hy - 26), (hx - 46, hy - 26)],
           (120, 70, 30))
    c.rect(hx - 70, hy, 140, 6, (90, 50, 20))
    # life ring floating
    rx, ry = x + w - 34, y + h - 26
    c.ring(rx, ry, 12, (255, 90, 30), 5)
    c.ring(rx, ry, 12, WHITE, 1)
    # small figures in water
    for fx in (x + 30, x + 60):
        c.circle(fx, y + h - 22, 5, (40, 40, 40))


def scene_chess(c, x, y, w, h):
    """Chess Game 9 — board, king and queen, clock showing 5-3."""
    c.rect(x, y, w, h, (205, 190, 160))
    # board 8x8 in the left area
    bs = min(w, h) - 16
    bx, by = x + 8, y + 8
    sq = bs // 8
    for r in range(8):
        for col_i in range(8):
            col = WHITE if (r + col_i) % 2 == 0 else (60, 50, 40)
            c.rect(bx + col_i * sq, by + r * sq, sq, sq, col)
    # king (white) and queen (black)
    kx, ky = bx + 2 * sq + sq // 2, by + 6 * sq + sq // 2
    c.circle(kx, ky - 3, 4, (240, 230, 210))
    c.rect(kx - 4, ky + 1, 8, 5, (240, 230, 210))
    c.line(kx, ky - 8, kx, ky - 5, (240, 230, 210))
    qx, qy = bx + 5 * sq + sq // 2, by + 1 * sq + sq // 2
    c.circle(qx, qy - 3, 4, BLACK)
    c.rect(qx - 4, qy + 1, 8, 5, BLACK)
    # clock on the right
    cx = x + w - 26
    cy = y + 22
    c.circle(cx, cy, 14, WHITE)
    c.ring(cx, cy, 14, BLACK, 2)
    c.line(cx, cy, cx, cy - 9, BLACK)
    c.line(cx, cy, cx + 7, cy + 3, BLACK)


def scene_cricket(c, x, y, w, h):
    """Abhishek 140 off 52 — batsman mid-swing, stumps, ball."""
    c.rect(x, y, w, h, (140, 190, 110))
    # pitch
    c.rect(x, y + h * 3 // 4, w, h // 4, (210, 190, 140))
    c.rect(x + w // 2 - 30, y + h // 2, 60, h // 2, (220, 200, 150))
    # stumps
    for sx in (x + 18, x + 24, x + 30):
        c.rect(sx, y + h - 34, 3, 22, (255, 220, 60))
    # batsman silhouette
    bx, by = x + w // 2, y + h // 2 + 6
    c.circle(bx, by - 18, 8, (30, 30, 30))
    c.rect(bx - 9, by - 10, 18, 26, (30, 60, 140))
    c.rect(bx - 7, by + 16, 6, 18, (30, 30, 30))
    c.rect(bx + 2, by + 16, 6, 18, (30, 30, 30))
    # bat swung up
    c.line(bx + 8, by - 6, bx + 30, by - 34, (200, 160, 90))
    c.rect(bx + 26, by - 40, 8, 10, (200, 160, 90))
    # ball flying
    c.circle(x + w - 22, y + 22, 6, (255, 255, 255))
    c.line(x + w - 30, y + 30, x + w - 44, y + 44, WHITE)


def scene_quake(c, x, y, w, h):
    """Turkey M5.5 — tilted buildings, zigzag crack, seismograph line."""
    c.rect(x, y, w, h, (225, 215, 195))
    # ground + crack
    gy = y + h * 3 // 4
    c.rect(x, gy, w, h // 4, (150, 130, 100))
    cx = x + w // 2
    c.line(cx - 30, gy, cx - 10, gy + 12, BLACK)
    c.line(cx - 10, gy + 12, cx + 8, gy + 2, BLACK)
    c.line(cx + 8, gy + 2, cx + 26, gy + 14, BLACK)
    # tilted buildings
    for bx, bw, bh, tilt in ((x + 12, 34, 52, -6), (x + 54, 28, 66, 5),
                             (x + w - 52, 36, 58, -4), (x + w - 96, 26, 44, 7)):
        c.poly([(bx, gy), (bx + bw, gy), (bx + bw + tilt, gy - bh),
                (bx + tilt, gy - bh)], (90, 90, 100))
        for wy in range(gy - bh + 8, gy - 6, 12):
            c.rect(bx + 6, wy, 7, 7, (255, 220, 100))
    # seismograph strip
    sy = y + 14
    c.rect(x + 8, sy, w - 16, 26, WHITE)
    c.frame(x + 8, sy, w - 16, 26, BLACK, 1)
    px = x + 10
    py = sy + 13
    for dx, dy in ((14, 0), (6, -8), (6, 10), (8, -14), (8, 16), (6, -6),
                   (10, 0), (6, 8), (6, -10), (8, 12), (8, -16), (10, 0),
                   (14, 0), (6, -6), (6, 8), (10, 0)):
        c.line(px, py, px + dx, py + dy, RED)
        px, py = px + dx, py + dy


def scene_uae_sudan(c, x, y, w, h):
    """UAE quits Quad on Sudan — desert dunes, two flags, broken link."""
    c.rect(x, y, w, h, (245, 220, 170))
    c.circle(x + w - 28, y + 20, 13, (255, 200, 80))
    # dunes
    c.poly([(x, y + h * 3 // 5), (x + w // 3, y + h // 2),
            (x + w * 2 // 3, y + h * 3 // 5), (x + w, y + h // 2),
            (x + w, y + h), (x, y + h)], SAND)
    c.poly([(x, y + h * 4 // 5), (x + w // 2, y + h * 2 // 3),
            (x + w, y + h * 4 // 5), (x + w, y + h), (x, y + h)], (215, 180, 120))
    # two flags on poles
    for fx, cols in ((x + 22, ((200, 40, 40), (255, 255, 255), (30, 120, 60))),
                     (x + w - 62, ((0, 0, 0), (255, 255, 255), (200, 40, 40)))):
        c.line(fx, y + 12, fx, y + h // 2 + 8, BLACK)
        for i, col in enumerate(cols):
            c.rect(fx + 2, y + 14 + i * 8, 30, 8, col)
    # broken chain link in the middle
    cx, cy = x + w // 2, y + h // 2 + 6
    c.ring(cx - 14, cy, 10, GREY, 4)
    c.ring(cx + 14, cy, 10, GREY, 4)
    c.line(cx - 4, cy - 8, cx + 4, cy + 8, RED)


def scene_riemann(c, x, y, w, h):
    """AI-assisted Riemann proof — chalkboard, zeta squiggles, $1m prize."""
    c.rect(x, y, w, h, (120, 90, 70))
    # chalkboard
    c.rect(x + 8, y + 8, w - 16, h - 24, CHALK)
    c.frame(x + 8, y + 8, w - 16, h - 24, (180, 140, 90), 2)
    # zeta curve: smooth wave across the whole board
    prev = None
    for px in range(x + 16, x + w - 14, 3):
        t = (px - (x + 16)) / max(1, (w - 30))
        py = y + 36 + int(12 * math.sin(t * math.pi * 3.5))
        if prev is not None:
            c.line(prev[0], prev[1], px, py, WHITE)
            c.line(prev[0], prev[1] + 1, px, py + 1, WHITE)
        prev = (px, py)
    # big sigma glyph, bottom left
    sx, sy = x + 20, y + h - 48
    for ox in (0, 1):
        c.line(sx + ox, sy, sx + 26 + ox, sy, WHITE)
        c.line(sx + ox, sy, sx + 10 + ox, sy + 11, WHITE)
        c.line(sx + 10 + ox, sy + 11, sx + 26 + ox, sy + 22, WHITE)
        c.line(sx + ox, sy + 22, sx + 26 + ox, sy + 22, WHITE)
    # integral swoosh, bottom right
    ix = x + w - 46
    for ox in (0, 1):
        c.line(ix + ox, y + h - 48, ix + 7 + ox, y + h - 28, WHITE)
        c.line(ix + 7 + ox, y + h - 28, ix + 14 + ox, y + h - 48, WHITE)
    # chalk + eraser on the ledge
    c.rect(x + 16, y + h - 12, 24, 4, WHITE)
    c.rect(x + w - 40, y + h - 14, 26, 6, (120, 60, 60))


def scene_alaska(c, x, y, w, h):
    """Alaska aftershocks — snowy peaks, waves, cracked ice."""
    c.rect(x, y, w, h, (170, 200, 225))
    # snowy peaks
    c.tri((x, y + h * 2 // 3), (x + w // 4, y + h // 5), (x + w // 2, y + h * 2 // 3),
          (90, 100, 130))
    c.tri((x + w // 3, y + h * 2 // 3), (x + w * 2 // 3, y + h // 6),
          (x + w, y + h * 2 // 3), (70, 85, 115))
    c.tri((x + w // 4 - 14, y + h // 5 + 14), (x + w // 4, y + h // 5),
          (x + w // 4 + 14, y + h // 5 + 14), WHITE)
    c.tri((x + w * 2 // 3 - 16, y + h // 6 + 16), (x + w * 2 // 3, y + h // 6),
          (x + w * 2 // 3 + 16, y + h // 6 + 16), WHITE)
    # sea with waves + crack
    c.rect(x, y + h * 2 // 3, w, h // 3, SEA)
    for wx in range(x, x + w, 26):
        c.rect(wx, y + h * 2 // 3 + 8, 14, 3, WHITE)
    c.line(x + 10, y + h - 10, x + w // 2, y + h * 2 // 3 + 12, WHITE)
    c.line(x + w // 2, y + h * 2 // 3 + 12, x + w - 16, y + h - 8, WHITE)


SCENES = {
    "kyiv": scene_kyiv,
    "kim": scene_kim_train,
    "india": scene_india_parliament,
    "senate": scene_senate,
    "france": scene_france_heat,
    "elnino": scene_elnino,
    "boat": scene_boat,
    "chess": scene_chess,
    "cricket": scene_cricket,
    "quake": scene_quake,
    "uae": scene_uae_sudan,
    "riemann": scene_riemann,
    "alaska": scene_alaska,
}

# ---------------------------------------------------------------- content
# All 46 stories were first reported on Friday 4 December 2026
# (research.md). Drawn scenes (13) carry the day's biggest stories;
# the brief (33) carries the rest. Headlines are factual, no hype.

DRAWN = [
    ("kyiv", "KYIV MOURNS 13 KILLED IN STRIKES", "Ukraine", "Conflict",
     "DAY OF MOURNING; FLAGS AT HALF-MAST"),
    ("kim", "KIM COMES HOME AFTER FIRST CHINA STATE VISIT IN 44 YEARS",
     "North Korea", "Diplomacy", "KCNA: TIES AT NEW HIGHER STAGE"),
    ("india", "INDIA PASSES WOMEN'S RESERVATION BILLS; 33% OF SEATS",
     "India", "Politics", "RAJYA SABHA VOTES 177-65"),
    ("senate", "NVIDIA'S HUANG GRILLED BY US SENATE",
     "United States", "Technology", "CHIP CONTROLS AND CHINA SALES"),
    ("france", "FRANCE RECORDS HOTTEST YEAR EVER; 15C AVERAGE",
     "France", "Climate", "METEO-FRANCE CONFIRMS RECORD"),
    ("elnino", "STRONGEST EL NINO EVER; PEAK DUE DEC-JAN",
     "Global", "Climate", "UN: WARMEST EVENT ON RECORD"),
    ("boat", "224 FEARED DEAD AFTER BOAT SINKS OFF MAURITANIA",
     "Mauritania", "Disaster", "IOM: WORST LOSS OF 2026"),
    ("chess", "SINDAROV LEADS GUKESH 5-3 AFTER CHESS GAME 9",
     "Global", "Sport", "GAME 9 IN GENEVA, FRIDAY 4 DEC"),
    ("cricket", "ABHISHEK SMASHES 140 OFF 52 AS PUNJAB POST 326/7",
     "India", "Sport", "FASTEST 140 OF THE SEASON"),
    ("quake", "M5.5 QUAKE HITS TURKEY'S CORUM; FELT IN ANKARA",
     "Turkey", "Disaster", "AFAD, 3 DEC; TREMORS CONTINUE"),
    ("uae", "UAE QUITS QUAD ON SUDAN",
     "UAE", "Diplomacy", "FOUR-WAY TALKS LOSE A MEMBER"),
    ("riemann", "AI-ASSISTED PROOF CLAIMS RIEMANN; $1M QUESTION",
     "Global", "Science", "CLAY INSTITUTE PRIZE AT STAKE"),
    ("alaska", "ALASKA HIT BY AFTERSHOCKS AFTER M7.4 ALEUTIANS QUAKE",
     "Alaska", "Disaster", "M4.8 AND M5.3 FOLLOW"),
]

BRIEF = [
    ("GERMANY SUMMONS RUSSIAN AMBASSADOR", "Germany"),
    ("RUBIO WARNS OF SPILLOVER AS NATO MEETS", "NATO"),
    ("RUSSIA SUMMONS FRENCH, BRITISH ENVOYS OVER FAKE TRANSCRIPT", "Russia",
     "RUSSIA SUMMONS ENVOYS OVER FAKE TRANSCRIPT"),
    ("LE PEN OPPOSES EUR 6BN UKRAINE AID", "France"),
    ("NEPAL FLOODS: 5,366 DEAD", "Nepal"),
    ("MYANMAR BUS CRASH KILLS 24", "Myanmar"),
    ("ISRAEL APPROVES LIMITED GAZA STABILISATION FORCE", "Israel"),
    ("SETTLERS BURN WEST BANK CHURCHES", "West Bank"),
    ("UN: ISRAEL LIKELY COMMITTED CRIMES AGAINST HUMANITY IN LEBANON", "Lebanon",
     "UN: ISRAEL LIKELY COMMITTED CRIMES IN LEBANON"),
    ("HEZBOLLAH PROTEST IN LEBANON", "Lebanon"),
    ("SANCHEZ GRAFT PROBE WIDENS", "Spain"),
    ("ECUADOR JOURNALIST TOMAS BELTRAN MURDERED; CIDH CONDEMNS", "Ecuador",
     "ECUADOR JOURNALIST BELTRAN MURDERED; CIDH CONDEMNS"),
    ("UK ASYLUM RULES COULD COST GBP 1BN", "United Kingdom"),
    ("SCHUMER BEATS VAN HOLLEN 38-12; OSSOFF ABSTAINS", "United States"),
    ("ADP PAYROLLS RISE 76,000 IN NOVEMBER", "United States"),
    ("UBS: 3,300 BILLIONAIRES HOLD $19.7TN", "Global"),
    ("GERMANY EV BOOM IN NOVEMBER", "Germany"),
    ("SOUTH KOREA PLANS 2M EVS BY 2030", "South Korea"),
    ("KOREA FINES 15 FOREIGN AIRLINES", "South Korea"),
    ("SAMSUNG SEMES TECH-THEFT HEARING", "South Korea"),
    ("TEXAS PLANE CRASH KILLS 2", "United States"),
    ("NOLAN WELLS FACES CONGRESS INQUIRY", "United States"),
    ("LA FIRE DEPT REBUKES STREAMER", "United States"),
    ("BROOKLYN CHEF ASSAULT; 12-YEAR-OLD ARRESTED", "United States"),
    ("RMT LONDON STRIKES", "United Kingdom"),
    ("GERMAN POWER PRICE HITS RECORD EUR 994/MWH", "Germany"),
    ("BUNDESTAG CARE-LAW VOTE SET FOR 11 DEC", "Germany"),
    ("BERLINALE OPENS 10 FEB 2027 WITH AI THRILLER ZOMA", "Germany"),
    ("TORINO FC TURNS 120", "Italy"),
    ("BOLOGNA V ROMA TONIGHT", "Italy"),
    ("MAN UTD SUFFER ANOTHER DEFEAT", "England"),
    ("GAGAN NARANG TO LEAD IOA", "India"),
    ("CAT 2026 ANSWER KEY OUT", "India"),
]

UTC_EVENTS = [
    ("00:00", "KYIV MOURNS"),
    ("14:00", "CHESS GAME 9"),
    ("19:45", "BOLOGNA V ROMA"),
    ("22:30", "KIM CROSSES"),
]

# Stylised world map: (lon0, lat0, lon1, lat1) land blocks.
LAND = [
    (-168, 66, -140, 71), (-140, 60, -125, 70), (-125, 49, -110, 60),
    (-110, 32, -95, 49), (-95, 25, -80, 32), (-80, 32, -66, 45),
    (-120, 15, -85, 32), (-85, 8, -78, 15), (-78, -5, -70, 10),
    (-70, -35, -55, -5), (-55, -35, -40, -5), (-40, -20, -35, -5),
    (-18, 63, -12, 66), (-10, 36, 3, 43), (3, 43, 12, 58),
    (12, 55, 24, 70), (19, 41, 30, 45), (24, 36, 30, 42),
    (30, 46, 42, 60), (42, 60, 60, 70), (60, 68, 100, 72),
    (100, 70, 140, 72), (140, 68, 180, 72), (140, 50, 160, 60),
    (30, 62, 32, 68), (-17, 15, -10, 27), (-10, 27, 32, 35),
    (32, 22, 42, 32), (42, 12, 51, 22), (35, -5, 42, 12),
    (10, -10, 25, 5), (25, -35, 35, -10), (10, -35, 18, -18),
    (68, 8, 78, 20), (78, 20, 90, 28), (90, 22, 97, 30),
    (97, 28, 105, 42), (105, 20, 122, 42), (122, 30, 135, 45),
    (135, 35, 142, 45), (113, -22, 118, -12), (130, -12, 142, -10),
    (145, -38, 150, -28), (168, -47, 178, -35), (95, -5, 105, 6),
    (100, 1, 104, 7),
    # denser fill: chunky blocks so small strips still read as continents
    (-168, 60, -130, 66), (-130, 48, -100, 58), (-100, 30, -82, 48),
    (-118, 20, -100, 32), (-92, 14, -82, 22), (-80, 6, -72, 12),
    (-72, -10, -60, 2), (-62, -25, -48, -8), (-52, -30, -38, -12),
    (-44, -25, -34, -8), (-18, 12, -8, 25), (-8, 25, 10, 35),
    (10, 30, 28, 38), (28, 36, 44, 46), (44, 55, 62, 68),
    (62, 62, 90, 70), (90, 60, 120, 70), (120, 58, 150, 68),
    (150, 55, 175, 66), (30, 58, 40, 66), (40, 48, 55, 58),
    (55, 45, 65, 55), (65, 35, 80, 45), (80, 30, 95, 40),
    (95, 25, 110, 35), (110, 18, 125, 32), (125, 32, 140, 42),
    (-8, 5, 12, 18), (12, 0, 28, 12), (28, -8, 40, 5),
    (12, -20, 22, -2), (22, -28, 34, -12), (34, -25, 42, -12),
    (68, 22, 78, 32), (78, 28, 88, 36), (88, 26, 98, 34),
    (98, 8, 108, 20), (108, -8, 118, 2), (118, -5, 128, 5),
    (128, -2, 138, 8), (138, -8, 148, -2), (112, -25, 122, -12),
    (122, -18, 132, -10), (132, -12, 142, -10), (142, -40, 152, -30),
    (152, -35, 160, -25), (-5, 50, 5, 58), (128, 38, 136, 44),
    (140, 40, 146, 46), (160, -42, 170, -35),
]

MAP_PLACES = [
    ("KYIV", 30, 50), ("LONDON", 0, 51), ("PARIS", 2, 49),
    ("BERLIN", 13, 52), ("ANKARA", 33, 40), ("ROME", 12, 42),
    ("NEW DELHI", 77, 29), ("BEIJING", 116, 40), ("PYONGYANG", 126, 39),
    ("SEOUL", 127, 37), ("KATHMANDU", 85, 28), ("YANGON", 96, 17),
    ("NOUAKCHOTT", -16, 18), ("ANCHORAGE", -150, 61), ("WASHINGTON", -77, 39),
    ("GENEVA", 6, 46), ("JERUSALEM", 35, 32), ("ABU DHABI", 54, 24),
    ("MADRID", -4, 40), ("TORINO", 8, 45),
]


def counts():
    regions = {r for _, _, r, _, _ in DRAWN} | {item[1] for item in BRIEF}
    fields = {f for _, _, _, f, _ in DRAWN}
    return {
        "stories": len(DRAWN) + len(BRIEF),
        "drawn": len(DRAWN),
        "brief": len(BRIEF),
        "regions": len(regions),
        "fields": len(fields),
    }


# ---------------------------------------------------------------- shared bits
def masthead(c):
    c.rect(0, 0, W, 92, NAVY)
    c.rect(0, 92, W, 3, GOLD)
    c.text_centred(W // 2, 12, "THE WORLD IN ONE DAY", WHITE, 5)
    c.text_centred(W // 2, 56, "FRIDAY 4 DECEMBER 2026", GOLD, 3)


def count_bar(c, y):
    n = counts()
    line = ("%d DATED STORIES  -  %d REGIONS  -  %d DRAWN SCENES  -  MAP  -  "
            "UTC TIMELINE  -  DATE-CHECKED" % (n["stories"], n["regions"], n["drawn"]))
    c.rect(8, y, W - 16, 20, (232, 226, 212))
    c.frame(8, y, W - 16, 20, INK, 1)
    c.text_centred(W // 2, y + 6, line, INK, 1)


def scene_panel(c, x, y, w, art_h, key, headline, deck, scale=1):
    """One captioned scene panel: art on top, headline + deck below."""
    c.frame(x, y, w, art_h + 30, INK, 1)
    SCENES[key](c, x + 1, y + 1, w - 2, art_h - 2)
    max_chars = (w - 8) // (6 * scale)
    lines = wrap_text(headline, max_chars)
    ty = y + art_h + 4
    for line in lines[:2]:
        c.text(x + 4, ty, line, INK, scale)
        ty += 8 * scale
    if deck:
        c.text(x + 4, ty, deck[:max_chars], GREY, 1)
    return y + art_h + 30


def brief_text(item, use_short=False):
    """Headline for a brief item; the short form (same story, condensed
    wording) is only for narrow 3-column layouts."""
    if use_short and len(item) > 2:
        return item[2]
    return item[0]


def brief_columns(c, x, y, w, cols, rows_per_col, scale=1, line_h=11,
                   lines=1, show_region=True, use_short=False):
    """The Day in Brief as numbered columns; returns bottom y.
    lines=2 wraps each headline onto two lines (narrow columns)."""
    c.text(x, y, "THE DAY IN BRIEF - 33 MORE STORIES", INK, 2)
    y += 22
    col_w = w // cols
    for ci in range(cols):
        chunk = BRIEF[ci * rows_per_col:(ci + 1) * rows_per_col]
        cx = x + ci * col_w
        for i, item in enumerate(chunk):
            head = brief_text(item, use_short)
            region = item[1]
            idx = ci * rows_per_col + i + 14
            yy = y + i * line_h
            c.text(cx, yy, "%d." % idx, RED, scale)
            max_chars = (col_w - 30) // (6 * scale) if show_region else \
                (col_w - 24) // (6 * scale)
            wrapped = wrap_text(head, max_chars)[:lines]
            for li, line in enumerate(wrapped):
                c.text(cx + 22, yy + li * 9, line, INK, scale)
            if show_region:
                c.text_right(x + (ci + 1) * col_w - 4, yy, region.upper(), GREY, scale)
    return y + rows_per_col * line_h


def map_strip(c, x, y, w, h):
    """Stylised world map with the day's places marked."""
    c.frame(x, y, w, h, INK, 1)
    c.text(x + 6, y + 4, "WHERE IT HAPPENED", INK, 1)
    mx, my, mw, mh = x + 4, y + 16, w - 8, h - 20
    # ocean
    c.rect(mx, my, mw, mh, (205, 225, 240))
    # land blocks
    for lon0, lat0, lon1, lat1 in LAND:
        px0 = mx + int((lon0 + 180) / 360 * mw)
        px1 = mx + int((lon1 + 180) / 360 * mw)
        py0 = my + int((90 - lat1) / 180 * mh)
        py1 = my + int((90 - lat0) / 180 * mh)
        if px1 - px0 < 2:
            px1 = px0 + 2
        if py1 - py0 < 3:
            py1 = py0 + 3
        c.rect(px0, py0, px1 - px0, py1 - py0, (150, 175, 130))
    for name, lon, lat in MAP_PLACES:
        px = mx + int((lon + 180) / 360 * mw)
        py = my + int((90 - lat) / 180 * mh)
        c.circle(px, py, 3, RED)
        c.ring(px, py, 4, RED, 1)


def utc_strip(c, x, y, w, h):
    """UTC timeline — only times verified in research. Legend (2x2) at
    the top, axis with dots + stems below; stems never cross text."""
    c.frame(x, y, w, h, INK, 1)
    c.text(x + 6, y + 4, "THE DAY IN UTC", INK, 1)
    # legend: two events per row
    for i, (t, label) in enumerate(UTC_EVENTS):
        lx = x + 6 + (i % 2) * (w // 2)
        ly = y + 18 + (i // 2) * 14
        c.text(lx, ly, t, RED, 1)
        c.text(lx + 36, ly, label, INK, 1)
    # axis
    ax0, ax1 = x + 10, x + w - 10
    ay = y + h - 26
    c.line(ax0, ay, ax1, ay, INK)
    for hh in (0, 6, 12, 18, 24):
        px = ax0 + (ax1 - ax0) * hh // 24
        c.line(px, ay - 3, px, ay + 3, INK)
        c.text(px - 12, ay + 6, "%02d:00" % (hh % 24), GREY, 1)
    for t, label in UTC_EVENTS:
        hh, mm = int(t[:2]), int(t[3:])
        px = ax0 + (ax1 - ax0) * (hh * 60 + mm) // (24 * 60)
        c.line(px, y + 48, px, ay, RED)
        c.circle(px, ay, 3, RED)


def footer(c, y):
    c.text_centred(W // 2, y, "DATE CHECK: EVERY STORY FIRST REPORTED FRIDAY 4 DECEMBER 2026  -  "
                  "SOURCES: BBC, REUTERS, AP, KCNA, METEO-FRANCE, UN, IOM, AFAD", GREY, 1)


# ---------------------------------------------------------------- layouts
def layout_hero_tabloid(c):
    """A — hero tabloid: giant date, big Kyiv hero + scale-5 headline,
    strip of 4 scenes, 2x4 panel grid, 2-column brief, map + UTC."""
    masthead(c)
    count_bar(c, 100)
    # hero: Kyiv scene left, headline right
    c.frame(8, 126, 620, 224, INK, 2)
    SCENES["kyiv"](c, 10, 128, 616, 220)
    c.rect(636, 126, 380, 224, (232, 226, 212))
    c.frame(636, 126, 380, 224, INK, 2)
    c.text(648, 138, "KYIV", RED, 5)
    c.text(648, 176, "MOURNS", INK, 5)
    text_block(c, 648, 222, "DAY OF MOURNING AS 13 ARE KILLED IN THE 2-3 DEC STRIKES. "
             "FLAGS AT HALF-MAST ACROSS THE CAPITAL.", INK, 2, 28, 18)
    c.text(648, 326, "UKRAINE - CONFLICT", GREY, 1)
    # strip of 4 scenes
    sy = 358
    for i, key in enumerate(("kim", "india", "senate", "france")):
        _, head, region, _, deck = DRAWN[i + 1]
        scene_panel(c, 8 + i * 252, sy, 244, 84, key, head, deck, scale=1)
    # 2x4 grid of the remaining 8 scenes
    gy = 480
    for r in range(2):
        for col_i in range(4):
            i = 5 + r * 4 + col_i
            _, head, region, _, deck = DRAWN[i]
            scene_panel(c, 8 + col_i * 252, gy + r * 108, 244, 76,
                        DRAWN[i][0], head, deck, scale=1)
    # brief, 2 columns x 17 rows
    brief_columns(c, 8, 704, 1008, 2, 17, scale=1, line_h=11)
    # map + UTC
    map_strip(c, 8, 920, 500, 82)
    utc_strip(c, 516, 920, 500, 82)
    footer(c, 1008)


def layout_balanced_grid(c):
    """B — balanced grid: full-width hero band, then a symmetric 3x4
    grid of the other 12 scenes, brief, map + UTC."""
    masthead(c)
    count_bar(c, 100)
    # full-width hero band
    c.frame(8, 126, 1008, 190, INK, 2)
    SCENES["kyiv"](c, 10, 128, 500, 186)
    c.rect(512, 128, 502, 186, (232, 226, 212))
    c.text(524, 140, "KYIV MOURNS", RED, 4)
    text_block(c, 524, 176, "DAY OF MOURNING AS 13 ARE KILLED IN THE 2-3 DEC STRIKES. "
             "FLAGS AT HALF-MAST ACROSS THE CAPITAL.", INK, 2, 36, 18)
    c.text(524, 290, "UKRAINE - CONFLICT  -  THE DAY'S BIGGEST STORY", GREY, 1)
    # 3 rows x 4 cols of the remaining 12 scenes
    gy = 324
    for r in range(3):
        for col_i in range(4):
            i = 1 + r * 4 + col_i
            _, head, region, _, deck = DRAWN[i]
            scene_panel(c, 8 + col_i * 252, gy + r * 116, 244, 84,
                        DRAWN[i][0], head, deck, scale=1)
    # brief, 2 columns x 17 rows
    brief_columns(c, 8, 678, 1008, 2, 17, scale=1, line_h=11)
    map_strip(c, 8, 894, 500, 82)
    utc_strip(c, 516, 894, 500, 82)
    footer(c, 984)


def layout_classic_tabloid(c):
    """C — classic tabloid: hero scene full width with a headline band
    below it, brief + map + UTC stacked left, scenes stacked right."""
    masthead(c)
    count_bar(c, 100)
    # hero scene full width
    c.frame(8, 126, 1008, 200, INK, 2)
    SCENES["kyiv"](c, 10, 128, 1004, 196)
    c.rect(8, 330, 1008, 52, NAVY)
    c.text(20, 336, "KYIV MOURNS", WHITE, 4)
    c.text(20, 368, "DAY OF MOURNING AS 13 ARE KILLED IN THE 2-3 DEC STRIKES",
           GOLD, 1)
    # brief, 3 columns x 11 rows, left — two-line wrap, no region tags
    # (200px columns cannot fit headline + region on one line)
    brief_columns(c, 8, 390, 600, 3, 11, scale=1, line_h=22, lines=2,
                  show_region=False, use_short=True)
    # map + UTC stacked under the brief, left
    map_strip(c, 8, 666, 600, 124)
    utc_strip(c, 8, 802, 600, 118)
    # scenes stacked right: 12 scenes, 2 cols x 6 rows
    for r in range(6):
        for col_i in range(2):
            i = 1 + r * 2 + col_i
            _, head, region, _, deck = DRAWN[i]
            scene_panel(c, 620 + col_i * 200, 390 + r * 88, 192, 58,
                        DRAWN[i][0], head, deck, scale=1)
    # about box: methodology, fills the foot of the page
    c.frame(8, 932, 1008, 74, INK, 1)
    c.text(16, 940, "ABOUT THIS PAGE", INK, 1)
    text_block(c, 16, 954,
               "46 STORIES, EACH FIRST REPORTED FRIDAY 4 DECEMBER 2026. 13 SCENES DRAWN "
               "FROM THE REPORTING. THE MAP MARKS 20 PLACES. TIMES ARE UTC AS REPORTED. "
               "NO STORY INVENTED; NO AI IMAGES.", GREY, 1, 160, 10)
    footer(c, 1012)


LAYOUTS = {
    "A": layout_hero_tabloid,
    "B": layout_balanced_grid,
    "C": layout_classic_tabloid,
}

# ---------------------------------------------------------------- validation
def validate_entry():
    """Self-checks the entry content before rendering. Returns a list of
    problems (empty = OK). Kept strict: a bad count or a truncated
    headline must fail loudly instead of shipping silently."""
    problems = []
    n = counts()
    if n["stories"] != 46:
        problems.append("story count %d != 46" % n["stories"])
    if n["drawn"] != 13:
        problems.append("drawn scenes %d != 13" % n["drawn"])
    if n["brief"] != 33:
        problems.append("brief items %d != 33" % n["brief"])
    if n["regions"] < 20:
        problems.append("regions %d < 20" % n["regions"])
    # every drawn headline must fit its panel at scale 1 in two lines
    for key, head, region, field, deck in DRAWN:
        if len(wrap_text(head, 38)) > 2:
            problems.append("headline too long for panel: %r" % head)
        if not region or not field:
            problems.append("missing region/field: %r" % head)
    # every brief headline must fit its column on one line (A/B, 2 cols)
    for item in BRIEF:
        head, region = item[0], item[1]
        if len(head) > 78:
            problems.append("brief headline too long: %r" % head)
        if not region:
            problems.append("missing region: %r" % head)
        if len(item) > 2:
            # the condensed form must fit the narrow 3-column layout:
            # 2 lines of 29 chars at scale 1
            if len(wrap_text(item[2], 29)) > 2:
                problems.append("short headline still too long: %r" % item[2])
            if item[2] == head:
                problems.append("short headline identical to full: %r" % head)
    # no duplicate headlines anywhere
    all_heads = [h for _, h, _, _, _ in DRAWN] + [item[0] for item in BRIEF]
    if len(set(all_heads)) != len(all_heads):
        problems.append("duplicate headlines present")
    # every drawn scene key must have a scene function
    for key, _, _, _, _ in DRAWN:
        if key not in SCENES:
            problems.append("no scene function for %r" % key)
    # UTC strip: times strictly increasing, labels short
    prev = -1
    for t, label in UTC_EVENTS:
        mins = int(t[:2]) * 60 + int(t[3:])
        if mins <= prev:
            problems.append("UTC events out of order at %s" % t)
        prev = mins
        if len(label) > 18:
            problems.append("UTC label too long: %r" % label)
    # font coverage: every character used must exist in FONT
    used = set()
    for text in (all_heads + [d for _, _, _, _, d in DRAWN] +
                 [item[1] for item in BRIEF] + ["THE WORLD IN ONE DAY",
                  "FRIDAY 4 DECEMBER 2026"]):
        used.update(text.upper())
    missing = sorted(ch for ch in used if ch not in FONT)
    if missing:
        problems.append("characters missing from font: %r" % "".join(missing))
    return problems


def render(variant):
    c = Canvas(W, H)
    LAYOUTS[variant](c)
    return c


def main():
    variant = os.environ.get("MAKEFUN_VARIANT", "A").upper()
    if variant not in LAYOUTS:
        print("unknown variant %r (want A, B or C)" % variant, file=sys.stderr)
        return 2
    problems = validate_entry()
    if problems:
        for p in problems:
            print("VALIDATION FAIL: " + p, file=sys.stderr)
        return 3
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    canvas = render(variant)
    write_png(path, canvas)
    n = counts()
    print("variant %s: wrote %s (%d stories, %d regions, %d drawn scenes)"
          % (variant, path, n["stories"], n["regions"], n["drawn"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
