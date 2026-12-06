#!/usr/bin/env python3
"""news-image-20261206: draw a one-page newspaper summary of the world news
of Sunday 6 December 2026 and write it to /output/entry.png.

Standard library only, no network, deterministic: the same run always
produces the same bytes. The picture is drawn with a small built-in 5x7
bitmap font, so it needs no font files and no image libraries.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (22, 19, 14)
NAVY = (29, 43, 79)
RED = (179, 38, 30)
BLUE = (32, 91, 138)
OCHRE = (192, 122, 23)
GREEN = (46, 107, 52)
PURPLE = (91, 58, 138)
GREY = (107, 100, 85)
BODY = (51, 51, 51)
WHITE = (255, 255, 255)
SKY = (191, 217, 232)
SEA = (32, 91, 138)


# ---------------------------------------------------------------- PNG output
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, w, h, px):
    raw = b"".join(b"\x00" + bytes(px[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = sorted(pts, key=lambda p: p[1])

        def edge(y, xa, ya, xb, yb):
            if yb == ya:
                return float(xa)
            return xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(y0, y2 + 1):
            if y < y1:
                xa = edge(y, x0, y0, x1, y1)
                xb = edge(y, x0, y0, x2, y2)
            else:
                xa = edge(y, x1, y1, x2, y2)
                xb = edge(y, x0, y0, x2, y2)
            lo, hi = sorted((int(xa), int(xb)))
            self.rect(lo, y, hi - lo + 1, 1, c)

    def starburst(self, cx, cy, r1, r2, n, c):
        pts = []
        for i in range(2 * n):
            a = math.pi * i / n
            r = r1 if i % 2 == 0 else r2
            pts.append((cx + int(r * math.cos(a)),
                        cy + int(r * math.sin(a))))
        for i in range(2 * n):
            self.triangle([(cx, cy), pts[i],
                           pts[(i + 1) % (2 * n)]], c)


# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 cells; '#' is on, '.' is off.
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
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
}

FONT.update({
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "#####", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#...#", "#...#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "#####", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", "..#.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
})


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap(text, scale, max_w):
    lines = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_w or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_text(cv, x, y, s, color, scale=2):
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is not None:
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "#":
                        cv.rect(cx + col * scale, y + r * scale,
                                scale, scale, color)
        cx += 6 * scale
    return cx


def center_text(cv, y, s, color, scale=2):
    draw_text(cv, (W - text_width(s, scale)) // 2, y, s, color, scale)


# ---------------------------------------------------------------- pictures
def draw_icon(cv, kind, cx, cy):
    if kind == "target":  # firing-squad target: Fort Hood execution
        cv.disc(cx, cy, 26, RED)
        cv.disc(cx, cy, 18, WHITE)
        cv.disc(cx, cy, 10, RED)
        cv.disc(cx, cy, 4, INK)
        cv.vline(cx, cy - 34, 8, INK, 3)
        cv.vline(cx, cy + 26, 8, INK, 3)
        cv.hline(cx - 34, cy, 8, INK, 3)
        cv.hline(cx + 26, cy, 8, INK, 3)
    elif kind == "rocket":  # missile with flame: Saudi-Houthi strikes
        cv.triangle([(cx - 8, cy - 26), (cx + 8, cy - 26), (cx, cy - 42)],
                    RED)
        cv.rect(cx - 8, cy - 26, 16, 42, NAVY)
        cv.triangle([(cx - 8, cy + 4), (cx - 20, cy + 18), (cx - 8, cy + 16)],
                    NAVY)
        cv.triangle([(cx + 8, cy + 4), (cx + 20, cy + 18), (cx + 8, cy + 16)],
                    NAVY)
        cv.disc(cx, cy - 10, 4, WHITE)
        cv.triangle([(cx - 5, cy + 16), (cx + 5, cy + 16), (cx, cy + 36)],
                    (232, 160, 19))
    elif kind == "podium":  # speaker at a podium: MI6 chief in Doha
        cv.vline(cx, cy - 22, 18, INK, 3)
        cv.disc(cx, cy - 26, 5, INK)
        cv.triangle([(cx - 26, cy + 30), (cx + 26, cy + 30),
                     (cx + 18, cy - 4)], NAVY)
        cv.triangle([(cx - 26, cy + 30), (cx + 18, cy - 4),
                     (cx - 18, cy - 4)], NAVY)
        cv.rect(cx - 26, cy + 30, 52, 5, INK)
        cv.disc(cx - 12, cy + 12, 3, WHITE)
        cv.disc(cx + 12, cy + 12, 3, WHITE)
    elif kind == "tree":  # Christmas tree: Zaporizhzhia drone strike
        cv.triangle([(cx, cy - 36), (cx - 16, cy - 12), (cx + 16, cy - 12)],
                    GREEN)
        cv.triangle([(cx, cy - 22), (cx - 22, cy + 6), (cx + 22, cy + 6)],
                    GREEN)
        cv.triangle([(cx, cy - 8), (cx - 28, cy + 22), (cx + 28, cy + 22)],
                    GREEN)
        cv.rect(cx - 4, cy + 22, 8, 12, (120, 84, 50))
        cv.starburst(cx, cy - 40, 7, 3, 5, (232, 185, 60))
        cv.disc(cx - 10, cy - 2, 3, RED)
        cv.disc(cx + 12, cy + 10, 3, RED)
        cv.disc(cx, cy - 14, 3, WHITE)
    elif kind == "satellite":  # satellite: space-weapons warning
        cv.rect(cx - 38, cy - 5, 18, 10, BLUE)
        cv.rect(cx + 20, cy - 5, 18, 10, BLUE)
        cv.rect(cx - 20, cy - 10, 40, 20, NAVY)
        cv.disc(cx - 8, cy, 4, WHITE)
        cv.line(cx + 14, cy - 10, cx + 26, cy - 24, INK, 2)
        cv.disc(cx + 26, cy - 24, 3, RED)
        cv.line(cx - 14, cy + 10, cx - 26, cy + 24, INK, 2)
        cv.disc(cx - 26, cy + 24, 3, (232, 160, 19))
    elif kind == "flag":  # chequered flag: Hadjar's first F1 pole
        cv.vline(cx - 26, cy - 34, 68, INK, 4)
        cv.disc(cx - 26, cy - 36, 4, (232, 185, 60))
        for r in range(3):
            for c in range(4):
                if (r + c) % 2 == 0:
                    cv.rect(cx - 22 + c * 12, cy - 32 + r * 10, 12, 10,
                            INK)
        cv.frame(cx - 22, cy - 32, 48, 30, INK, 2)


def draw_lead_illustration(cv, x, y, w, h):
    # Desert sky, mine headframe and hoist house at Reko Diq.
    cv.rect(x, y, w, 132, SKY)
    cv.disc(x + w - 52, y + 44, 22, (232, 185, 60))
    cv.rect(x + 24, y + 60, 90, 10, WHITE)
    cv.rect(x + 48, y + 76, 70, 10, WHITE)
    cv.rect(x, y + 132, w, h - 132, (206, 164, 104))
    cv.rect(x, y + 132, w, 8, (190, 148, 92))
    # Mine headframe: two legs, cross braces, top beam, wheel.
    cv.line(x + 70, y + 205, x + 95, y + 65, INK, 4)
    cv.line(x + 150, y + 205, x + 125, y + 65, INK, 4)
    cv.line(x + 78, y + 165, x + 142, y + 165, INK, 3)
    cv.line(x + 84, y + 120, x + 136, y + 120, INK, 3)
    cv.rect(x + 88, y + 58, 44, 10, INK)
    cv.disc(x + 110, y + 52, 10, NAVY)
    cv.disc(x + 110, y + 52, 4, WHITE)
    # Hoist house beside the headframe.
    cv.rect(x + 168, y + 172, 64, 34, (120, 90, 60))
    cv.rect(x + 168, y + 172, 64, 6, INK)
    cv.rect(x + 192, y + 188, 16, 18, (43, 43, 43))
    cv.rect(x + 176, y + 180, 10, 10, WHITE)
    # A rescue helicopter in the sky.
    hx, hy = x + 190, y + 88
    cv.rect(hx, hy, 56, 16, RED)
    cv.triangle([(hx + 56, hy), (hx + 56, hy + 16), (hx + 76, hy + 8)], RED)
    cv.rect(hx + 8, hy - 8, 40, 4, INK)
    cv.rect(hx + 24, hy + 16, 8, 10, INK)
    cv.rect(hx + 12, hy + 26, 32, 4, INK)
    draw_text(cv, x + (w - text_width("REKO DIQ, PAKISTAN", 2)) // 2,
              y + h - 18, "REKO DIQ, PAKISTAN", INK, 2)


# ---------------------------------------------------------------- layout
CARD_W, CARD_H = 496, 152

STORIES = [
    {"tag": "UNITED STATES", "color": NAVY, "panel": (231, 237, 243),
     "icon": "target",
     "headline": ["FIRING SQUAD", "EXECUTES HASAN"],
     "summary": "First US military execution since 1961: Fort Hood "
                "gunman shot by a 14-man firing squad."},
    {"tag": "MIDDLE EAST", "color": RED, "panel": (246, 227, 223),
     "icon": "rocket",
     "headline": ["SAUDIS HIT BACK", "AT THE HOUTHIS"],
     "summary": "Houthi missile at Riyadh shot down; Saudi-led "
                "coalition strikes back in Sanaa."},
    {"tag": "UNITED KINGDOM", "color": PURPLE, "panel": (236, 230, 243),
     "icon": "podium",
     "headline": ["MI6: 600,000", "RUSSIANS KILLED"],
     "summary": "MI6 chief: Russian dead in Ukraine pass 600,000; "
                "total casualties over 1.6 million."},
    {"tag": "UKRAINE", "color": BLUE, "panel": (231, 237, 243),
     "icon": "tree",
     "headline": ["DRONE HITS", "CHRISTMAS TREE"],
     "summary": "Drone hits a Christmas tree crowd in Zaporizhzhia; "
                "5 hurt, including a toddler."},
    {"tag": "SPACE", "color": OCHRE, "panel": (247, 236, 212),
     "icon": "satellite",
     "headline": ["CHINA TESTED", "SPACE WEAPONS"],
     "summary": "US commander warns of 'space warfare' after China "
                "tried an orbital missile intercept."},
    {"tag": "SPORT", "color": GREEN, "panel": (230, 239, 230),
     "icon": "flag",
     "headline": ["HADJAR TAKES", "FIRST F1 POLE"],
     "summary": "Isack Hadjar claimed his first Formula 1 pole "
                "position in Abu Dhabi qualifying."},
]


def draw_masthead(cv):
    cv.rect(0, 0, W, 10, RED)
    center_text(cv, 20, "THE WORLD IN ONE DAY", INK, 2)
    center_text(cv, 40, "WORLD NEWS", INK, 10)
    cv.hline(16, 116, 992, INK, 2)
    center_text(cv, 126, "SUNDAY, 6 DECEMBER 2026", RED, 4)
    center_text(cv, 158, "ONE DAY. EVERY CONTINENT. WHAT HAPPENED, AS REPORTED.",
                GREY, 2)


def draw_lead(cv):
    x, y, w, h = 16, 180, 992, 256
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, INK, 2)
    draw_text(cv, 36, 196, "LEAD STORY - PAKISTAN", RED, 2)
    draw_text(cv, 36, 224, "SIEGE ENDS AT", INK, 6)
    draw_text(cv, 36, 272, "REKO DIQ MINE", INK, 6)
    draw_text(cv, 36, 322, "8 HOSTAGES KILLED, 7 GUNMEN DEAD", NAVY, 3)
    sy = 356
    lead = ("Gunmen stormed the Barrick copper-gold mine in "
            "Balochistan and seized about 30 people. On Saturday, "
            "troops killed all 7 attackers. But 8 hostages were "
            "already dead; 950 more were rescued.")
    for ln in wrap(lead, 2, 600):
        draw_text(cv, 36, sy, ln, BODY, 2)
        sy += 19
    draw_lead_illustration(cv, 660, 196, 328, 224)


def draw_card(cv, x, y, st):
    cv.rect(x, y, CARD_W, CARD_H, WHITE)
    cv.frame(x, y, CARD_W, CARD_H, INK, 2)
    cv.rect(x, y, CARD_W, 26, st["color"])
    draw_text(cv, x + 12, y + 6, st["tag"], WHITE, 2)
    ix, iy = x + 12, y + 38
    cv.rect(ix, iy, 92, 92, st["panel"])
    cv.frame(ix, iy, 92, 92, INK, 1)
    draw_icon(cv, st["icon"], ix + 46, iy + 46)
    tx = x + 116
    ly = y + 38
    for ln in st["headline"]:
        draw_text(cv, tx, ly, ln, INK, 3)
        ly += 27
    sy = y + 96
    for ln in wrap(st["summary"], 2, 368):
        draw_text(cv, tx, sy, ln, BODY, 2)
        sy += 19


def draw_footer(cv):
    cv.hline(16, 940, 992, INK, 2)
    lines = [
        "ALSO TODAY: WBBL FINAL - SIXERS WIN BY ONE RUN - MODI VISITS MADURAI",
        "PAPARO WARNS OF SPACE WARFARE - F1: HADJAR ON POLE IN ABU DHABI",
        "ALL STORIES AS REPORTED ON SUNDAY, 6 DECEMBER 2026",
    ]
    y = 948
    for ln in lines:
        draw_text(cv, 16, y, ln, INK, 2)
        y += 22


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    positions = [(16, 448), (512, 448), (16, 612),
                 (512, 612), (16, 776), (512, 776)]
    for (x, y), st in zip(positions, STORIES):
        draw_card(cv, x, y, st)
    draw_footer(cv)
    cv.frame(8, 8, 1008, 1008, INK, 3)
    write_png(os.path.join(out, "entry.png"), W, H, cv.px)


if __name__ == "__main__":
    main()
