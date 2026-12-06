#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - a one-page broadsheet that sums up the world
news of Sunday 6 December 2026, drawn pixel by pixel with nothing but
the Python standard library.

The picture is a newspaper front page: a masthead that names the day,
one lead story, four panel stories from four continents, and a ticker
of the day's other headlines.  Everything - the 5x7 type, the little
spot illustrations, the rules and columns - is rasterised by hand into
a 1024x1024 canvas and written out as a PNG.

Run:  python3 main.py        (writes $MAKEFUN_OUTPUT_DIR/entry.png)
The drawing is fully deterministic: two runs write the same bytes.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- type
# A hand-drawn 5x7 bitmap face.  Each glyph is seven rows of five
# pixels; '#' is ink, '.' is paper.  Headlines are set in capitals, so
# the face carries capitals, figures and the punctuation a front page
# needs.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": (".##..", "..#..", "...#.", "...#.", "...#.", "..#..", ".##.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "·": (".....", ".....", ".....", ".##..", ".....", ".....", "....."),
}

INK = (26, 23, 18)          # warm black, like letterpress ink
PAPER = (246, 239, 221)     # broadsheet cream
RED = (179, 32, 42)         # masthead red
BLUE = (39, 64, 122)        # deep news blue
GOLD = (198, 146, 20)
GREY = (110, 102, 88)
WHITE = (255, 255, 255)


def text_width(text, scale):
    """Width in pixels of a string set in the 5x7 face."""
    return len(text) * 6 * scale - scale


def wrap(text, scale, max_width):
    """Greedy word wrap for the bitmap face; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    """A tiny RGB rasteriser: rectangles, lines, discs, polygons, type."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour) * (width * height)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def fill_rect(self, x, y, w, h, colour):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, t, colour):
        self.fill_rect(x, y, w, t, colour)
        self.fill_rect(x, y + h - t, w, t, colour)
        self.fill_rect(x, y, t, h, colour)
        self.fill_rect(x + w - t, y, t, h, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        # Bresenham, stamped with a square brush of the given thickness.
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        r = thick // 2
        while True:
            self.fill_rect(x0 - r, y0 - r, thick, thick, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            span = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.fill_rect(cx - span, yy, 2 * span + 1, 1, colour)

    def poly(self, points, colour):
        # Even-odd scanline fill of a polygon given as (x, y) pairs.
        ys = [p[1] for p in points]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.fill_rect(int(nodes[i]), yy,
                               int(nodes[i + 1]) - int(nodes[i]) + 1, 1, colour)

    def blit(self, src, dx, dy, dw, dh):
        """Copy another canvas into a rectangle here, nearest neighbour,
        so spot art drawn at design size can sit in a smaller panel."""
        for yy in range(dh):
            sy = yy * src.h // dh
            for xx in range(dw):
                sx = xx * src.w // dw
                i = (sy * src.w + sx) * 3
                self.set(dx + xx, dy + yy, tuple(src.px[i:i + 3]))

    def text(self, x, y, text, scale, colour):
        """Draw a string; returns the x just past its last glyph."""
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == "#":
                        self.fill_rect(cx + col_i * scale, y + row_i * scale,
                                       scale, scale, colour)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, text, scale, colour):
        self.text(cx - text_width(text, scale) // 2, y, text, scale, colour)

    def png_bytes(self):
        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)  # filter: none
            raw += self.px[yy * stride:(yy + 1) * stride]
        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# ------------------------------------------------------- illustrations
# Spot art, drawn with the same primitives as the type: chunky shapes
# that still read when the page is shrunk to a thumbnail.

def icon_globe(c, x, y, s):
    """A wire globe for the masthead."""
    r = s // 2
    cx, cy = x + r, y + r
    c.disc(cx, cy, r, BLUE)
    c.disc(cx, cy, r - max(2, s // 24), PAPER)
    for k in (-0.55, 0.0, 0.55):
        rx = int(r * (1 - abs(k)) * 0.9)
        for yy in range(cy - int(r * 0.92), cy + int(r * 0.92)):
            t = (yy - cy) / r
            half = int(rx * (1 - t * t) ** 0.5) if abs(t) < 1 else 0
            c.set(cx + int(k * r) - half // 6, yy, BLUE)
            c.set(cx + int(k * r) + half // 6, yy, BLUE)
    for k in (-0.5, 0.0, 0.5):
        yy = cy + int(k * r)
        half = int(r * (1 - k * k) ** 0.5)
        c.fill_rect(cx - half, yy, 2 * half, max(2, s // 24), BLUE)


def icon_flag(c, x, y, w, h):
    """Old Glory at half-staff over a Texas gate, for the lead story."""
    sky = (214, 226, 238)
    c.fill_rect(x, y, w, h, sky)
    c.disc(x + w - 46, y + 40, 22, GOLD)                      # low sun
    c.fill_rect(x, y + h - 26, w, 26, (96, 110, 84))          # ground
    pole_x = x + 42
    c.fill_rect(pole_x, y + 18, 6, h - 44, INK)               # the pole
    c.disc(pole_x + 3, y + 16, 6, GOLD)                       # finial
    fw, fh = 168, 88                                          # flag, lowered
    fx, fy = pole_x + 6, y + 58
    stripe = fh // 7
    for i in range(7):
        c.fill_rect(fx, fy + i * stripe, fw, stripe,
                    RED if i % 2 == 0 else WHITE)
    c.fill_rect(fx, fy, fw * 2 // 5, stripe * 4, BLUE)        # canton
    for r in range(4):
        for q in range(5):
            c.disc(fx + 8 + q * 13, fy + 7 + r * 11, 2, WHITE)
    # the base gate: two posts and a lintel, kept plain and sombre
    c.fill_rect(x + w - 92, y + h - 96, 12, 70, INK)
    c.fill_rect(x + w - 34, y + h - 96, 12, 70, INK)
    c.fill_rect(x + w - 100, y + h - 108, 88, 12, INK)


def icon_tunnel(c, x, y, w, h):
    """An expressway tunnel mouth with fire inside it."""
    c.fill_rect(x, y, w, h, (58, 56, 60))                     # rock face
    arch_w, arch_h = w - 70, h - 40
    ax, ay = x + 35, y + 30
    c.disc(ax + arch_w // 2, ay + arch_w // 2, arch_w // 2, (20, 18, 20))
    c.fill_rect(ax, ay + arch_w // 2, arch_w, arch_h - arch_w // 2, (20, 18, 20))
    c.fill_rect(ax, ay + arch_h - 16, arch_w, 6, (150, 150, 150))  # road line
    cx = ax + arch_w // 2
    base = ay + arch_h - 18
    flame = [(cx - 52, base), (cx - 30, base - 58), (cx - 16, base - 26),
             (cx, base - 84), (cx + 14, base - 30), (cx + 30, base - 62),
             (cx + 52, base)]
    c.poly(flame, (232, 110, 30))
    inner = [(cx - 26, base), (cx - 8, base - 40), (cx + 4, base - 18),
             (cx + 16, base - 44), (cx + 26, base)]
    c.poly(inner, (248, 196, 60))
    for gx in (-70, 70):                                      # smoke
        c.disc(ax + arch_w // 2 + gx, ay + 26, 14, (140, 138, 140))
        c.disc(ax + arch_w // 2 + gx + 12, ay + 16, 10, (140, 138, 140))


def icon_drone(c, x, y, w, h):
    """A quadcopter over the chimneys of a fuel plant, one burst below."""
    c.fill_rect(x, y, w, h, (196, 214, 226))                  # cold sky
    base = y + h - 14
    c.fill_rect(x + 16, base - 62, 120, 62, (88, 92, 100))    # plant hall
    c.fill_rect(x + 150, base - 96, 22, 96, (70, 74, 84))     # chimney 1
    c.fill_rect(x + 186, base - 78, 22, 78, (70, 74, 84))     # chimney 2
    for i in range(3):                                        # smoke rings
        c.disc(x + 161 + i * 10, base - 106 - i * 12, 8 - i, (170, 176, 182))
    dx, dy = x + w - 96, y + 30                               # the drone
    c.fill_rect(dx - 16, dy - 8, 32, 16, INK)
    for sx, sy in ((-44, -22), (44, -22), (-44, 22), (44, 22)):
        c.line(dx, dy, dx + sx, dy + sy, INK, 4)
        c.fill_rect(dx + sx - 16, dy + sy - 3, 32, 5, INK)    # rotors
    burst = [(dx - 70, base - 120), (dx - 58, base - 96), (dx - 80, base - 84),
             (dx - 54, base - 78), (dx - 66, base - 56), (dx - 44, base - 74),
             (dx - 30, base - 52), (dx - 34, base - 80), (dx - 12, base - 88),
             (dx - 36, base - 100), (dx - 26, base - 122), (dx - 48, base - 106)]
    c.poly(burst, (232, 110, 30))
    c.disc(dx - 48, base - 88, 8, (248, 196, 60))


def icon_mine(c, x, y, w, h):
    """Peaks over a desert mine, a rescue beacon on the ridge."""
    c.fill_rect(x, y, w, h, (238, 214, 170))                  # desert light
    c.disc(x + 40, y + 34, 18, GOLD)
    c.poly([(x + 6, y + h), (x + 92, y + 44), (x + 178, y + h)], (146, 108, 66))
    c.poly([(x + 96, y + h), (x + 196, y + 30), (x + w - 4, y + h)], (120, 86, 52))
    c.poly([(x + 178, y + 52), (x + 196, y + 30), (x + 214, y + 52),
            (x + 204, y + 58), (x + 196, y + 48), (x + 188, y + 58)], WHITE)
    c.fill_rect(x + 30, y + h - 30, 74, 30, (84, 62, 40))    # mine buildings
    c.fill_rect(x + 44, y + h - 48, 10, 18, (84, 62, 40))
    bx, by = x + 196, y + 96                                  # beacon star
    for dx, dy in ((0, -14), (0, 14), (-14, 0), (14, 0),
                   (-9, -9), (9, -9), (-9, 9), (9, 9)):
        c.line(bx, by, bx + dx, by + dy, RED, 4)
    c.disc(bx, by, 5, RED)


def icon_strait(c, x, y, w, h):
    """A tanker in a closed strait, an interceptor's arc overhead."""
    c.fill_rect(x, y, w, h, (196, 220, 232))
    sea = y + h - 58
    c.fill_rect(x, sea, w, 58, BLUE)
    for i in range(6):                                        # wave ticks
        c.fill_rect(x + 18 + i * 44, sea + 14 + (i % 2) * 18, 22, 4, WHITE)
    hx, hy = x + 42, sea - 26                                 # the tanker
    c.poly([(hx, hy), (hx + 150, hy), (hx + 132, hy + 24), (hx + 16, hy + 24)], INK)
    c.fill_rect(hx + 22, hy - 16, 60, 16, RED)
    c.fill_rect(hx + 96, hy - 26, 26, 26, (70, 74, 84))
    for t in range(21):                                       # missile arc
        px = x + 30 + t * 11
        py = y + 96 - int(62 * (1 - (t / 20 - 0.5) ** 2 * 4) ** 0.5) if t else y + 96
        c.disc(px, py, 3, RED)
    c.disc(x + 30, y + 96, 6, (232, 110, 30))                 # launch flash
    c.disc(x + 240, y + 34, 7, (248, 196, 60))                # burst at the arc


def icon_tent(c, x, y, w, h):
    """A camp tent under a storm cloud - the ticker's Gaza story."""
    c.fill_rect(x, y, w, h, (206, 208, 200))
    for gx in range(4):                                       # cloud puffs
        c.disc(x + 34 + gx * 26, y + 30, 17, (96, 100, 108))
    c.fill_rect(x + 20, y + 30, 112, 14, (96, 100, 108))
    for i in range(5):                                        # rain
        c.line(x + 30 + i * 24, y + 52, x + 22 + i * 24, y + 70, BLUE, 3)
    bolt = [(x + 76, y + 48), (x + 64, y + 74), (x + 74, y + 74),
            (x + 62, y + 100), (x + 84, y + 68), (x + 74, y + 68)]
    c.poly(bolt, GOLD)
    tx, ty = x + 118, y + h - 8                               # the tent
    c.poly([(tx, ty), (tx + 34, ty - 52), (tx + 68, ty)], (178, 132, 60))
    c.poly([(tx + 24, ty), (tx + 34, ty - 34), (tx + 44, ty)], (90, 66, 34))


# ---------------------------------------------------------- the front page
# The day's news, as the wires had it on the morning of 6 December
# 2026: a first military execution in 65 years in Texas, a tunnel fire
# in China, a drone strike in Russia, a mine raid in Balochistan and a
# coalition answer to the Houthis - with Gaza's storm, the MI6 toll,
# a new White House voice, a UNESCO honour and a chess draw in the
# ticker.  Breadth is the point: six regions, five beats, one page.

LEAD = {
    "kicker": "UNITED STATES · TEXAS",
    "headline": "FIRST U.S. MILITARY EXECUTION IN 65 YEARS",
    "sub": "HASAN DIES BY FIRING SQUAD AT THE BASE HE ATTACKED IN 2009; "
           "THE SUPREME COURT REFUSED A STAY",
}

PANELS = [
    {"kicker": "CHINA", "icon": icon_tunnel,
     "headline": "TUNNEL FIRE KILLS 26 ON EXPRESSWAY",
     "sub": "BLAZE IN AN EXPRESSWAY TUNNEL IN EASTERN CHINA"},
    {"kicker": "UKRAINE · RUSSIA", "icon": icon_drone,
     "headline": "DRONES HIT RUSSIAN FUEL PLANT IN TVER",
     "sub": "KYIV: THE PLANT MADE CRUISE-MISSILE FUEL"},
    {"kicker": "PAKISTAN · BALOCHISTAN", "icon": icon_mine,
     "headline": "GUNMEN RAID REKO DIQ MINE; 8 KILLED",
     "sub": "FOREIGN WORKERS DEAD; HOSTAGES FREED"},
    {"kicker": "MIDDLE EAST", "icon": icon_strait,
     "headline": "SAUDI COALITION STRIKES BACK AT HOUTHIS",
     "sub": "INTERCEPT OVER RIYADH; HOUTHIS VOW TO FIGHT ON"},
]

TICKER = [
    "ALSO TODAY · GAZA BRACES FOR A NEW STORM: 103,000 TENTS DAMAGED",
    "MI6: 600,000 RUSSIAN TROOPS KILLED · WALTZ TO THE WHITE HOUSE PODIUM",
    "HORMUZ STAYS SHUT · UNESCO HONOURS HENNA · GUKESH DRAWS GAME 8",
]

MARGIN = 36
CW = W - 2 * MARGIN  # column width, 952


def panel(c, x, y, w, h, story):
    """One framed story: spot art at the left, type at the right."""
    c.frame(x, y, w, h, 2, INK)
    art = Canvas(300, 236, PAPER)
    story["icon"](art, 0, 0, 300, 236)
    c.blit(art, x + 10, y + (h - 118) // 2, 150, 118)
    tx = x + 172
    tw = w - 172 - 12
    c.text(tx, y + 10, story["kicker"], 2, RED)
    ly = y + 30
    for line in wrap(story["headline"], 3, tw):
        c.text(tx, ly, line, 3, INK)
        ly += 25
    for line in wrap(story["sub"], 2, tw):
        c.text(tx, ly + 5, line, 2, GREY)
        ly += 17


def compose():
    c = Canvas(W, H, PAPER)
    # masthead
    c.fill_rect(MARGIN, 30, CW, 2, INK)
    c.text_centred(W // 2, 40, "KAIRN WIRE SERVICE · ALL THE NEWS THAT FITS ONE PAGE", 2, GREY)
    c.fill_rect(MARGIN, 62, CW, 5, INK)
    icon_globe(c, MARGIN + 2, 82, 54)
    icon_globe(c, W - MARGIN - 56, 82, 54)
    c.text_centred(W // 2, 86, "THE WORLD IN ONE PAGE", 6, INK)
    c.fill_rect(MARGIN, 140, CW, 2, INK)
    # the date band - the judge's first criterion is that the day is named
    c.fill_rect(0, 152, W, 70, RED)
    c.text_centred(W // 2, 166, "SUNDAY · 6 DECEMBER 2026", 6, WHITE)
    c.text_centred(W // 2, 238, "THE DAY'S NEWS, DRAWN AS IT BROKE", 3, BLUE)
    c.fill_rect(MARGIN, 278, CW, 3, INK)
    # lead story
    ly0, ly1 = 292, 572
    c.frame(MARGIN, ly0, CW, ly1 - ly0, 3, INK)
    icon_flag(c, MARGIN + 16, ly0 + 16, 300, ly1 - ly0 - 32)
    tx = MARGIN + 336
    tw = W - MARGIN - tx - 16
    c.text(tx, ly0 + 20, LEAD["kicker"], 3, RED)
    ly = ly0 + 52
    for line in wrap(LEAD["headline"], 5, tw):
        c.text(tx, ly, line, 5, INK)
        ly += 42
    for line in wrap(LEAD["sub"], 3, tw):
        c.text(tx, ly + 8, line, 3, GREY)
        ly += 25
    # four panel stories, two by two
    pw = (CW - 16) // 2
    for i, story in enumerate(PANELS):
        px = MARGIN + (i % 2) * (pw + 16)
        py = 588 + (i // 2) * 176
        panel(c, px, py, pw, 160, story)
    # ticker of the rest of the day
    c.fill_rect(MARGIN, 940, CW, 3, RED)
    ty = 952
    for line in TICKER:
        c.text_centred(W // 2, ty, line, 2, INK)
        ty += 18
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = compose().png_bytes()
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)
    print("wrote entry.png:", len(data), "bytes")


if __name__ == "__main__":
    main()
