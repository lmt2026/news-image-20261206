#!/usr/bin/env python3
"""One-day world news front page: Sunday 6 December 2026.

Draws a 1024x1024 newspaper front page as a PNG using only the Python
standard library. No network, no randomness, no clock reads: two runs
produce byte-identical output.
"""

import os
import struct
import zlib

W = H = 1024

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------
PAPER = (248, 244, 232)
INK = (22, 21, 19)
RED = (167, 31, 36)
BLUE = (46, 74, 107)
SAND = (214, 186, 138)
SAND_DARK = (190, 158, 104)
SKY = (207, 227, 238)
SKY_DARK = (168, 198, 220)
GREY = (107, 101, 92)
WHITE = (255, 255, 255)
CARD_BG = (238, 232, 216)

# --------------------------------------------------------------------------
# 5x7 dot-matrix font (own design). Each glyph is 7 rows of 5 cells.
# '#' is ink, '.' is blank.
# --------------------------------------------------------------------------
FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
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
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", "..#..", ".....", ".....", "..#..", ".....", "....."),
    ";": (".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "~": (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    "^": ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "\\": ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "`": (".#...", "..#..", "...#.", ".....", ".....", ".....", "....."),
    "{": ("..##.", "..#..", "..#..", ".##..", "..#..", "..#..", "..##."),
    "}": (".##..", "..#..", "..#..", "..##.", "..#..", "..#..", ".##.."),
}

_CLEAN = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2022": "*", "\u00b7": ".",
    "\u00e9": "E", "\u00fc": "U",
}


def clean(text):
    out = []
    for ch in text.upper():
        ch = _CLEAN.get(ch, ch)
        out.append(ch if ch in FONT else " ")
    return "".join(out)


# --------------------------------------------------------------------------
# Canvas
# --------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bg * (w * h))

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.pix[i:(x1 - x0) * 3 + i] = bytes(color) * (x1 - x0)

    def hline(self, x, y, w, t, color):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, t, color):
        self.rect(x, y, t, h, color)

    def outline(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def triangle(self, p1, p2, p3, color):
        # Filled triangle by scanline interpolation.
        xs = sorted([p1, p2, p3], key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = xs
        if y1 == y3:
            return
        def interp(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(max(0, y1), min(self.h, y3 + 1)):
            if y < y2:
                xa = interp(x1, y1, x2, y2, y)
                xb = interp(x1, y1, x3, y3, y)
            else:
                xa = interp(x2, y2, x3, y3, y)
                xb = interp(x1, y1, x3, y3, y)
            lo, hi = sorted((int(round(xa)), int(round(xb))))
            self.rect(lo, y, hi - lo + 1, 1, color)

    def line(self, x1, y1, x2, y2, color, t=1):
        # Bresenham line with square thickness.
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x2 and y == y2:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    # -- text ---------------------------------------------------------------
    def text_width(self, text, scale):
        text = clean(text)
        if not text:
            return 0
        return len(text) * 6 * scale - scale

    def text(self, x, y, text, scale, color):
        text = clean(text)
        cx = x
        for ch in text:
            glyph = FONT[ch]
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale

    def text_centered(self, y, text, scale, color, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        w = self.text_width(text, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, text, scale, color)

    def wrap(self, text, scale, max_w):
        text = clean(text)
        lines = []
        for raw in text.split("\n"):
            words = raw.split(" ")
            line = ""
            for word in words:
                trial = word if not line else line + " " + word
                if self.text_width(trial, scale) <= max_w or not line:
                    line = trial
                else:
                    lines.append(line)
                    line = word
            if line:
                lines.append(line)
        return lines

    def para(self, x, y, text, scale, max_w, color, leading):
        for line in self.wrap(text, scale, max_w):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# --------------------------------------------------------------------------
# PNG encoder (hand-written, stdlib only)
# --------------------------------------------------------------------------
def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png(canvas):
    raw = bytearray()
    row_bytes = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.pix[y * row_bytes:(y + 1) * row_bytes]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))


# --------------------------------------------------------------------------
# Illustrations (simple geometric scenes)
# --------------------------------------------------------------------------
def draw_lead_scene(c, x, y, w, h):
    """Desert mine at Reko Diq: sky, sun, dunes, derrick, sheds."""
    c.rect(x, y, w, h, SKY)
    c.disc(x + w - 70, y + 42, 26, (232, 190, 90))
    # distant dune
    c.triangle((x, y + h), (x + w // 2, y + h - 78), (x + w, y + h), SAND_DARK)
    # near dune
    c.triangle((x, y + h), (x + w // 3, y + h - 46), (x + w, y + h), SAND)
    # derrick (A-frame) on the right of centre
    bx, by = x + 150, y + h - 8
    c.line(bx - 52, by, bx + 6, by - 118, INK, 5)
    c.line(bx + 52, by, bx - 6, by - 118, INK, 5)
    c.line(bx - 40, by - 34, bx + 40, by - 34, INK, 3)
    c.line(bx - 28, by - 70, bx + 28, by - 70, INK, 3)
    c.line(bx - 14, by - 100, bx + 14, by - 100, INK, 3)
    c.rect(bx - 4, by - 136, 8, 18, RED)
    # mine sheds
    c.rect(x + w - 150, by - 34, 96, 34, (122, 96, 66))
    c.triangle((x + w - 158, by - 34), (x + w - 102, by - 62),
               (x + w - 46, by - 34), (90, 70, 50))
    c.rect(x + w - 128, by - 20, 14, 20, INK)
    # workers' truck
    c.rect(x + 22, by - 22, 64, 18, BLUE)
    c.rect(x + 30, by - 36, 30, 14, BLUE)
    c.disc(x + 38, by - 2, 7, INK)
    c.disc(x + 72, by - 2, 7, INK)
    c.outline(x, y, w, h, INK, 2)


def draw_courthouse(c, x, y, w, h):
    c.rect(x, y, w, h, CARD_BG)
    # pediment
    c.triangle((x + 12, y + 34), (x + w // 2, y + 10), (x + w - 12, y + 34), BLUE)
    c.rect(x + 12, y + 34, w - 24, 8, BLUE)
    for i in range(3):
        cx = x + 26 + i * 34
        c.rect(cx, y + 46, 10, 52, INK)
    c.rect(x + 12, y + 100, w - 24, 8, INK)
    c.outline(x, y, w, h, INK, 2)


def draw_rocket(c, x, y, w, h):
    c.rect(x, y, w, h, CARD_BG)
    cx = x + w // 2
    c.triangle((cx - 14, y + 52), (cx, y + 14), (cx + 14, y + 52), RED)
    c.rect(cx - 14, y + 52, 28, 40, INK)
    c.rect(cx - 6, y + 66, 12, 12, SKY_DARK)
    c.triangle((cx - 26, y + 92), (cx - 14, y + 62), (cx - 14, y + 92), RED)
    c.triangle((cx + 26, y + 92), (cx + 14, y + 62), (cx + 14, y + 92), RED)
    c.triangle((cx - 8, y + 92), (cx, y + 112), (cx + 8, y + 92), (232, 150, 40))
    c.outline(x, y, w, h, INK, 2)


def draw_podium(c, x, y, w, h):
    c.rect(x, y, w, h, CARD_BG)
    cx = x + w // 2
    # microphone
    c.disc(cx, y + 26, 9, INK)
    c.line(cx, y + 35, cx, y + 58, INK, 3)
    # podium
    c.triangle((cx - 34, y + 62), (cx + 34, y + 62), (cx + 22, y + 106), BLUE)
    c.triangle((cx - 34, y + 62), (cx - 22, y + 106), (cx + 34, y + 62), BLUE)
    c.rect(cx - 40, y + 58, 80, 6, INK)
    c.rect(cx - 44, y + 106, 88, 6, INK)
    c.outline(x, y, w, h, INK, 2)


def draw_drone(c, x, y, w, h):
    c.rect(x, y, w, h, CARD_BG)
    cx, cy = x + w // 2, y + h // 2 + 6
    c.rect(cx - 22, cy - 10, 44, 20, INK)
    c.disc(cx, cy, 6, RED)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax, ay = cx + sx * 34, cy + sy * 22
            c.line(cx, cy, ax, ay, INK, 3)
            c.rect(ax - 16, ay - 3, 32, 6, INK)
            c.disc(ax, ay, 5, INK)
    c.outline(x, y, w, h, INK, 2)


def draw_satellite(c, x, y, w, h):
    c.rect(x, y, w, h, CARD_BG)
    cx, cy = x + w // 2, y + h // 2
    c.rect(x + 12, cy - 8, 26, 16, BLUE)
    c.rect(cx + 6, cy - 12, 26, 24, INK)
    c.rect(x + w - 38, cy - 8, 26, 16, BLUE)
    c.line(cx + 6, cy - 12, cx + 22, cy - 34, INK, 3)
    c.disc(cx + 22, cy - 36, 5, RED)
    # signal arcs
    for r in (12, 22):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            c._set(cx + 22 + dx, cy - 36 + dy, RED)
    c.outline(x, y, w, h, INK, 2)


def draw_racecar(c, x, y, w, h):
    c.rect(x, y, w, h, CARD_BG)
    # checkered flag
    c.line(x + 92, y + 12, x + 92, y + 52, INK, 3)
    for r in range(3):
        for col in range(4):
            if (r + col) % 2 == 0:
                c.rect(x + 92 + col * 6, y + 12 + r * 6, 6, 6, INK)
    # car body
    c.rect(x + 10, y + 74, 78, 16, RED)
    c.triangle((x + 30, y + 74), (x + 40, y + 58), (x + 58, y + 74), RED)
    c.rect(x + 10, y + 66, 10, 10, RED)
    c.disc(x + 28, y + 92, 9, INK)
    c.disc(x + 70, y + 92, 9, INK)
    c.disc(x + 28, y + 92, 4, WHITE)
    c.disc(x + 70, y + 92, 4, WHITE)
    c.rect(x + 8, y + 100, 84, 3, INK)
    c.outline(x, y, w, h, INK, 2)


# --------------------------------------------------------------------------
# Page layout
# --------------------------------------------------------------------------
M = 28          # outer margin
CW = W - 2 * M  # content width


def build():
    c = Canvas(W, H, PAPER)
    c.outline(14, 14, W - 28, H - 28, INK, 2)

    # ---- masthead ---------------------------------------------------------
    c.text_centered(34, "THE WORLD TODAY", 6, INK)
    c.hline(M, 88, CW, 2, INK)
    c.text_centered(98, "SUNDAY 6 DECEMBER 2026", 2, RED)
    c.text_centered(98, "WORLD NEWS IN ONE PAGE", 2, INK,
                    x0=M, x1=M + 300)
    c.text_centered(98, "ONE DAY, SIX STORIES", 2, INK,
                    x0=W - M - 300, x1=W - M)
    c.rect(M, 122, CW, 5, RED)
    c.hline(M, 132, CW, 1, INK)

    # ---- lead story -------------------------------------------------------
    y = 148
    c.text(M, y, "LEAD STORY", 2, RED)
    y += 22
    c.text(M, y, "REKO DIQ SIEGE ENDS", 4, INK)
    y += 34
    c.text(M, y, "8 HOSTAGES KILLED", 4, INK)
    y += 40
    scene_h = 208
    draw_lead_scene(c, M, y, 470, scene_h)
    c.text(M, y + scene_h + 8, "THE REKO DIQ MINE, BALOCHISTAN", 1, GREY)
    lead = ("GUNMEN STORMED THE BARRICK COPPER-GOLD MINE IN BALOCHISTAN "
            "ON THURSDAY NIGHT, SEIZING ABOUT 30 PEOPLE. BY SATURDAY ALL "
            "SEVEN ATTACKERS WERE DEAD. EIGHT HOSTAGES WERE EXECUTED - ONE "
            "AUSTRALIAN, TWO SOUTH AFRICANS AND FIVE PAKISTANIS - AND MORE "
            "THAN 950 PEOPLE WERE FREED.")
    c.para(M + 492, y, lead, 2, CW - 492, INK, 20)
    y = y + scene_h + 26
    c.hline(M, y, CW, 2, INK)

    # ---- six story cards --------------------------------------------------
    cards = [
        ("FORT HOOD, TEXAS", "EXECUTION BY FIRING SQUAD",
         "NIDAL HASAN, WHO KILLED 13 PEOPLE IN 2009, WAS EXECUTED AT FORT "
         "HOOD. THE FIRST U.S. MILITARY EXECUTION SINCE 1961, AND THE FIRST "
         "BY FIRING SQUAD SINCE 1945.", draw_courthouse),
        ("RIYADH / SANAA", "SAUDIS STRIKE BACK",
         "A HOUTHI MISSILE AIMED AT RIYADH WAS SHOT DOWN. THE SAUDI-LED "
         "COALITION HIT SANAA AND WARNED AIRLINES THAT SAUDI AIRSPACE IS "
         "UNSAFE.", draw_rocket),
        ("DOHA FORUM", "600,000 RUSSIAN DEAD",
         "MI6 CHIEF BLAISE METREWELI TOLD THE DOHA FORUM THAT RUSSIAN WAR "
         "DEAD IN UKRAINE PASS 600,000, WITH TOTAL LOSSES OVER 1.6 "
         "MILLION.", draw_podium),
        ("ZAPORIZHZHIA", "DRONE BY THE TREE",
         "A RUSSIAN DRONE STRUCK CROWDS BY A CHRISTMAS TREE IN THE CITY "
         "CENTRE, WOUNDING FIVE PEOPLE, INCLUDING A TODDLER AND HER BABY "
         "BROTHER.", draw_drone),
        ("SPACE", "A WARNING FROM ORBIT",
         "U.S. COMMANDER PAPARO SAID CHINA TRIED AN ORBITAL MISSILE "
         "INTERCEPT IN OCTOBER WITH ITS SHIYAN-33 SATELLITE, LIFTING THE "
         "VEIL ON SPACE WAR.", draw_satellite),
        ("ABU DHABI", "HADJAR TAKES POLE",
         "ISACK HADJAR CLAIMED HIS FIRST FORMULA 1 POLE POSITION IN ABU "
         "DHABI QUALIFYING ON SATURDAY.", draw_racecar),
    ]
    card_w = (CW - 16) // 2
    card_h = 142
    gap = 12
    cy = y + 14
    for i, (kicker, head, body, draw) in enumerate(cards):
        cx = M + (i % 2) * (card_w + 16)
        row = i // 2
        top = cy + row * (card_h + gap)
        draw(c, cx, top, 120, 120)
        tx = cx + 132
        tw = card_w - 132
        c.text(tx, top + 2, kicker, 1, RED)
        hy = c.para(tx, top + 16, head, 2, tw, INK, 18)
        c.para(tx, hy + 4, body, 1, tw, INK, 11)

    # ---- footer -----------------------------------------------------------
    fy = cy + 3 * card_h + 2 * gap + 12
    c.hline(M, fy, CW, 2, INK)
    c.para(M, fy + 10,
           "ALSO TODAY: SYDNEY SIXERS WIN THE WBBL FINAL BY ONE RUN - THEIR "
           "THIRD TITLE. MODI VISITS THE MADURAI TEMPLE AFTER A POLICE "
           "CHIEFS' MEET IN TIRUPATI.",
           1, CW, GREY, 12)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
