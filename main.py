"""The World in One Day - Saturday, 28 November 2026.

A one-page newspaper front page drawn entirely with the Python
standard library. No images are loaded, no network is used, and the
output is fully deterministic: two runs write identical bytes.

The page sums up the day's world news in 35 stories across 8 regions:
a lead on the Gaza clinic strike, six feature stories, twenty-four
items in "The Day in Brief", and four more in the footer strip. Every
column carries its own illustration, drawn with the same primitives.

Writes entry.png into $MAKEFUN_OUTPUT_DIR (default /output).
"""

import binascii
import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 240, 222)
CARD = (255, 252, 244)
INK = (26, 26, 26)
NAVY = (16, 32, 56)
CRIMSON = (176, 32, 32)
AZURE = (28, 78, 128)
TEAL = (14, 118, 108)
AMBER = (196, 146, 26)
LEAF = (44, 128, 64)
EMBER = (212, 102, 32)
SKYBLUE = (138, 188, 222)
OCEAN = (22, 98, 158)
SAND = (222, 198, 144)
ASH = (118, 114, 104)
PALE = (232, 224, 204)
WHITE = (255, 255, 255)
WINE = (118, 18, 18)
NIGHT = (30, 28, 44)
DUST = (214, 200, 170)
RUBBLE = (120, 104, 84)

# A 5x7 pixel font, drawn cell by cell. 'X' is ink, '.' is empty.
FONT = {
    "A": (".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"),
    "B": ("XXXX.", "X...X", "X...X", "XXXX.", "X...X", "X...X", "XXXX."),
    "C": (".XXXX", "X....", "X....", "X....", "X....", "X....", ".XXXX"),
    "D": ("XXXX.", "X...X", "X...X", "X...X", "X...X", "X...X", "XXXX."),
    "E": ("XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "XXXXX"),
    "F": ("XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "X...."),
    "G": (".XXXX", "X....", "X....", "X.XXX", "X...X", "X...X", ".XXX."),
    "H": ("X...X", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"),
    "I": (".XXX.", "..X..", "..X..", "..X..", "..X..", "..X..", ".XXX."),
    "J": ("..XXX", "...X.", "...X.", "...X.", "...X.", "X..X.", ".XX.."),
    "K": ("X...X", "X..X.", "X.X..", "XX...", "X.X..", "X..X.", "X...X"),
    "L": ("X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"),
    "M": ("X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"),
    "N": ("X...X", "XX..X", "X.X.X", "X..XX", "X...X", "X...X", "X...X"),
    "O": (".XXX.", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."),
    "P": ("XXXX.", "X...X", "X...X", "XXXX.", "X....", "X....", "X...."),
    "Q": (".XXX.", "X...X", "X...X", "X...X", "X.X.X", "X..X.", ".XX.X"),
    "R": ("XXXX.", "X...X", "X...X", "XXXX.", "X.X..", "X..X.", "X...X"),
    "S": (".XXXX", "X....", "X....", ".XXX.", "....X", "....X", "XXXX."),
    "T": ("XXXXX", "..X..", "..X..", "..X..", "..X..", "..X..", "..X.."),
    "U": ("X...X", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."),
    "V": ("X...X", "X...X", "X...X", "X...X", "X...X", ".X.X.", "..X.."),
    "W": ("X...X", "X...X", "X...X", "X.X.X", "X.X.X", "XX.XX", "X...X"),
    "X": ("X...X", "X...X", ".X.X.", "..X..", ".X.X.", "X...X", "X...X"),
    "Y": ("X...X", "X...X", ".X.X.", "..X..", "..X..", "..X..", "..X.."),
    "Z": ("XXXXX", "....X", "...X.", "..X..", ".X...", "X....", "XXXXX"),
    "0": (".XXX.", "X...X", "X..XX", "X.X.X", "XX..X", "X...X", ".XXX."),
    "1": ("..X..", ".XX..", "..X..", "..X..", "..X..", "..X..", ".XXX."),
    "2": (".XXX.", "X...X", "....X", "...X.", "..X..", ".X...", "XXXXX"),
    "3": ("XXXX.", "....X", "....X", ".XXX.", "....X", "....X", "XXXX."),
    "4": ("...X.", "..XX.", ".X.X.", "X..X.", "XXXXX", "...X.", "...X."),
    "5": ("XXXXX", "X....", "XXXX.", "....X", "....X", "X...X", ".XXX."),
    "6": (".XXX.", "X....", "X....", "XXXX.", "X...X", "X...X", ".XXX."),
    "7": ("XXXXX", "....X", "...X.", "...X.", "..X..", "..X..", "..X.."),
    "8": (".XXX.", "X...X", "X...X", ".XXX.", "X...X", "X...X", ".XXX."),
    "9": (".XXX.", "X...X", "X...X", ".XXXX", "....X", "....X", ".XXX."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".XX..", ".XX.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..X..", ".X..."),
    "'": (".....", "..X..", "..X..", ".....", ".....", ".....", "....."),
    "$": ("..X..", ".XXXX", "X.X..", ".XXX.", "..X.X", "XXXX.", "..X.."),
    "%": ("XX..X", "XX.X.", "...X.", "..X..", ".X...", "X.XXX", "X..XX"),
    "-": (".....", ".....", ".....", ".XXX.", ".....", ".....", "....."),
    ":": (".....", ".XX..", ".XX..", ".....", ".XX..", ".XX..", "....."),
    "/": ("....X", "....X", "...X.", "...X.", "..X..", "..X..", ".X..."),
    "(": ("...XX", "..X..", ".X...", ".X...", ".X...", "..X..", "...XX"),
    ")": ("XX...", "..X..", "...X.", "...X.", "...X.", "..X..", "XX..."),
    "&": (".XX..", "X..X.", "X.X..", ".X...", "X.X.X", "X..X.", ".XX.X"),
    "!": ("..X..", "..X..", "..X..", "..X..", "..X..", ".....", "..X.."),
    "?": (".XXX.", "X...X", "....X", "...X.", "..X..", ".....", "..X.."),
    "+": (".....", "..X..", "..X..", "XXXXX", "..X..", "..X..", "....."),
    "=": (".....", ".....", "XXXXX", ".....", "XXXXX", ".....", "....."),
    ";": (".....", ".XX..", ".XX..", ".....", ".XX..", ".XX..", ".X..."),
    "*": (".....", "X.X.X", ".XXX.", "XXXXX", ".XXX.", "X.X.X", "....."),
    "#": ("X.X.X", "X.X.X", "XXXXX", "X.X.X", "XXXXX", "X.X.X", "X.X.X"),
}


class Sheet:
    """A 1024x1024 RGB sheet plus the drawing verbs the page needs."""

    def __init__(self):
        self.buf = bytearray(bytes(PAPER) * (W * H))

    def _at(self, x, y):
        return (y * W + x) * 3

    def dot(self, x, y, rgb):
        if 0 <= x < W and 0 <= y < H:
            pos = self._at(x, y)
            self.buf[pos:pos + 3] = bytes(rgb)

    def box(self, x, y, w, h, rgb):
        left = x if x > 0 else 0
        top = y if y > 0 else 0
        right = x + w if x + w < W else W
        bottom = y + h if y + h < H else H
        if right <= left or bottom <= top:
            return
        stripe = bytes(rgb) * (right - left)
        for yy in range(top, bottom):
            pos = self._at(left, yy)
            self.buf[pos:pos + len(stripe)] = stripe

    def rule_h(self, x, y, w, rgb):
        self.box(x, y, w, 1, rgb)

    def rule_v(self, x, y, h, rgb):
        self.box(x, y, 1, h, rgb)

    def stroke(self, x0, y0, x1, y1, rgb):
        """A straight line walked with DDA steps."""
        steps = max(abs(x1 - x0), abs(y1 - y0))
        if steps == 0:
            self.dot(x0, y0, rgb)
            return
        dx = (x1 - x0) / steps
        dy = (y1 - y0) / steps
        for n in range(steps + 1):
            self.dot(round(x0 + dx * n), round(y0 + dy * n), rgb)

    def blob(self, cx, cy, r, rgb, solid=True):
        """A disc drawn row by row from the circle equation."""
        for dy in range(-r, r + 1):
            half = int(math.sqrt(max(0, r * r - dy * dy)))
            if solid:
                self.box(cx - half, cy + dy, half * 2 + 1, 1, rgb)
            else:
                self.dot(cx - half, cy + dy, rgb)
                self.dot(cx + half, cy + dy, rgb)

    def tri(self, ax, ay, bx, by, cx, cy, rgb):
        """A filled triangle walked scanline by scanline."""
        pts = sorted(((ax, ay), (bx, by), (cx, cy)), key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        for yy in range(y0, y2 + 1):
            edges = []
            for (px, py), (qx, qy) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x0, y0), (x2, y2))):
                if py == qy:
                    continue
                lo, hi = (py, qy) if py < qy else (qy, py)
                if lo <= yy <= hi:
                    t = (yy - py) / (qy - py)
                    edges.append(px + t * (qx - px))
            if len(edges) >= 2:
                xa, xb = int(min(edges)), int(max(edges))
                self.box(xa, yy, xb - xa + 1, 1, rgb)

    def stamp(self, x, y, ch, scale, rgb):
        glyph = FONT.get(ch, FONT[" "])
        for row_no in range(7):
            row = glyph[row_no]
            for col_no in range(5):
                if row[col_no] == "X":
                    self.box(x + col_no * scale, y + row_no * scale,
                             scale, scale, rgb)

    def write(self, x, y, s, scale, rgb):
        cursor = x
        for ch in s.upper():
            self.stamp(cursor, y, ch, scale, rgb)
            cursor += 6 * scale
        return cursor

    def measure(self, s, scale):
        return len(s) * 6 * scale

    def wrap(self, s, scale, max_w):
        """Greedy word wrap, built with an index loop."""
        words = s.split(" ")
        lines = []
        current = ""
        for i in range(len(words)):
            word = words[i]
            trial = word if current == "" else current + " " + word
            if self.measure(trial, scale) <= max_w:
                current = trial
            else:
                if current != "":
                    lines.append(current)
                current = word
        if current != "":
            lines.append(current)
        return lines

    def paragraph(self, x, y, s, scale, rgb, max_w, limit=None, gap=2):
        lines = self.wrap(s, scale, max_w)
        if limit is not None:
            lines = lines[:limit]
        step = 7 * scale + gap
        for n in range(len(lines)):
            self.write(x, y + n * step, lines[n], scale, rgb)
        return y + len(lines) * step


def _chunk(tag, payload):
    head = struct.pack(">I", len(payload)) + tag + payload
    tail = struct.pack(">I", binascii.crc32(tag + payload) & 0xFFFFFFFF)
    return head + tail


def encode_png(sheet, path):
    rows = b"".join(
        b"\x00" + bytes(sheet.buf[yy * W * 3:(yy + 1) * W * 3])
        for yy in range(H))
    packed = zlib.compress(rows, 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", packed)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)
    return len(png)

# ---- small scene illustrations (one per column) ----

def art_clinic(s, x, y, w, h):
    """A Gaza clinic at night: white walls, red cross, smoke, sirens."""
    s.box(x, y, w, h, NIGHT)
    for sx, sy in ((14, 8), (w - 18, 10), (52, 22), (w - 54, 26)):
        s.write(x + sx, y + sy, "*", 1, AMBER)
    s.blob(x + w - 30, y + 20, 11, PALE)
    s.blob(x + w - 26, y + 16, 9, NIGHT)
    # clinic block with a red cross sign
    s.box(x + 40, y + h - 96, w - 80, 90, WHITE)
    s.box(x + 40, y + h - 96, w - 80, 4, CRIMSON)
    s.box(x + w // 2 - 14, y + h - 84, 28, 28, CRIMSON)
    s.box(x + w // 2 - 5, y + h - 80, 10, 20, WHITE)
    s.box(x + w // 2 - 10, y + h - 75, 20, 10, WHITE)
    for wx in (x + 60, x + w // 2 - 30, x + w - 110):
        s.box(wx, y + h - 48, 26, 20, (190, 205, 220))
        s.rule_h(wx, y + h - 38, 26, NAVY)
        s.rule_v(wx + 13, y + h - 48, 20, NAVY)
    # smoke curling from the roof corner
    for dx, dy, r in ((w - 70, -118, 9), (w - 58, -132, 11),
                      (w - 84, -104, 7)):
        s.blob(x + dx, y + h + dy, r, (96, 92, 106))
    # blast flash behind the roofline
    bx, by = x + w - 46, y + h - 104
    for r, shade in ((13, EMBER), (8, AMBER), (4, WHITE)):
        s.blob(bx, by, r, shade)
    s.box(x, y + h - 6, w, 6, INK)
    s.write(x + 10, y + 8, "MSF CLINIC - GAZA CITY", 1, WHITE)


def art_school(s, x, y, w, h):
    """A schoolhouse beside a depot blast in Kunar at dawn."""
    s.box(x, y, w, h, (240, 214, 170))
    s.blob(x + 24, y + 8, 5, AMBER)
    bx, by = x + w - 56, y + 14
    for r, shade in ((11, EMBER), (7, AMBER), (4, WHITE)):
        s.blob(bx, by, r, shade)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        ex = bx + int(15 * math.cos(rad))
        ey = by + int(15 * math.sin(rad))
        s.stroke(bx, by, ex, ey, AMBER)
    for dx, dy, r in ((-30, -8, 5), (-24, -14, 6), (26, -10, 5)):
        s.blob(bx + dx, by + dy, r, (120, 110, 96))
    # schoolhouse, left
    s.box(x + 12, y + 18, 92, 16, WHITE)
    s.tri(x + 8, y + 18, x + 108, y + 18, x + 58, y + 8, CRIMSON)
    s.box(x + 50, y + 24, 14, 10, NAVY)
    for wx in (x + 20, x + 82):
        s.box(wx, y + 22, 12, 8, SKYBLUE)
    s.box(x, y + h - 6, w, 6, SAND)


def art_drone(s, x, y, w, h):
    """A drone over a radar dish in the desert dusk."""
    s.box(x, y, w, h, (232, 214, 180))
    s.blob(x + 28, y + 12, 8, AMBER)
    dx, dy = x + 64, y + 12
    s.box(dx - 14, dy, 28, 6, INK)
    s.box(dx - 4, dy + 6, 8, 5, INK)
    for rx in (dx - 22, dx + 12):
        s.rule_h(rx, dy - 2, 12, INK)
        s.blob(rx + 6, dy - 2, 2, INK)
    s.stroke(dx - 10, dy + 11, dx - 17, dy + 21, INK)
    s.stroke(dx + 10, dy + 11, dx + 17, dy + 21, INK)
    # radar dish, bottom right
    s.stroke(x + w - 24, y + h - 6, x + w - 38, y + h - 26, INK)
    s.tri(x + w - 38, y + h - 26, x + w - 56, y + h - 30,
          x + w - 44, y + h - 12, OCEAN)
    s.box(x, y + h - 6, w, 6, SAND)
    s.write(x + w - 66, y + 4, "1,246 DOWN", 1, CRIMSON)


def art_missile(s, x, y, w, h):
    """An interceptor streaks up to meet a missile over Riyadh."""
    s.box(x, y, w, h, (24, 30, 58))
    for sx, sy in ((16, 8), (w - 20, 12), (60, 30), (w - 70, 34)):
        s.write(x + sx, y + sy, "*", 1, WHITE)
    s.blob(x + w - 34, y + 16, 9, PALE)
    # city skyline
    for n, bh in enumerate((16, 26, 20, 30, 18)):
        rx = x + 8 + n * 60
        s.box(rx, y + h - 8 - bh, 34, bh, (52, 58, 84))
        s.box(rx + 14, y + h - 8 - bh - 8, 6, 8, (52, 58, 84))
    # incoming missile, top right, diving down
    mx, my = x + w - 60, y + 6
    s.tri(mx, my, mx - 14, my + 6, mx - 14, my - 6, EMBER)
    s.box(mx - 34, my - 3, 20, 6, INK)
    s.stroke(mx - 34, my, mx - 52, my + 4, AMBER)
    # interceptor rising from the left
    ix, iy = x + 40, y + h - 20
    s.tri(ix, iy - 14, ix - 6, iy, ix + 6, iy, WHITE)
    s.box(ix - 3, iy, 6, 12, WHITE)
    s.stroke(ix, iy + 12, ix - 4, iy + 18, AMBER)
    s.stroke(ix, iy, ix + 30, iy - 26, WHITE)
    # burst where they meet
    bx, by = x + w // 2 + 10, y + h // 2 - 6
    for r, shade in ((12, EMBER), (7, AMBER), (3, WHITE)):
        s.blob(bx, by, r, shade)
    s.box(x, y + h - 6, w, 6, INK)


def art_ballot(s, x, y, w, h):
    """A ballot box with a voting slip and a rising sun behind it."""
    s.box(x, y, w, h, (226, 234, 240))
    s.blob(x + 40, y + 10, 6, AMBER)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        s.stroke(x + 40, y + 10,
                 x + 40 + int(10 * math.cos(rad)),
                 y + 10 + int(10 * math.sin(rad)), AMBER)
    # ballot box
    s.box(x + w // 2 - 52, y + h - 16, 104, 10, NAVY)
    s.box(x + w // 2 - 52, y + h - 16, 104, 2, WHITE)
    # slip going in, with a tick
    s.box(x + w // 2 - 16, y + 2, 32, 18, WHITE)
    s.box(x + w // 2 - 16, y + 2, 32, 18, INK)
    s.box(x + w // 2 - 14, y + 4, 28, 14, WHITE)
    s.stroke(x + w // 2 - 10, y + 12, x + w // 2 - 4, y + 16, CRIMSON)
    s.stroke(x + w // 2 - 4, y + 16, x + w // 2 + 10, y + 6, CRIMSON)
    s.box(x, y + h - 6, w, 6, SAND)


def art_parliament(s, x, y, w, h):
    """A parliament house with columns and a flag."""
    s.box(x, y, w, h, PALE)
    cx = x + w // 2
    s.tri(cx - 44, y + 4, cx + 44, y + 4, cx, y + 12, NAVY)
    s.box(x + 40, y + 12, w - 80, 2, NAVY)
    for n in range(4):
        px = x + 52 + n * 52
        s.box(px, y + 14, 9, h - 20, NAVY)
    s.box(x + 40, y + h - 6, w - 80, 2, NAVY)
    # flag pole with a waving flag, right side
    fx = x + w - 30
    s.rule_v(fx, y + 2, 16, INK)
    for n in range(3):
        shade = AZURE if n % 2 == 0 else WHITE
        s.box(fx + 2, y + 2 + n * 4, 22, 3, shade)
    s.box(x, y + h - 6, w, 6, SAND)


def art_budget(s, x, y, w, h):
    """A rising bar chart of the budget, with a coin on top."""
    s.box(x, y, w, h, (226, 232, 240))
    base = y + h - 8
    for n, bh in enumerate((6, 10, 9, 15, 20)):
        bx = x + 24 + n * 54
        shade = AZURE if n < 4 else AMBER
        s.box(bx, base - bh, 34, bh, shade)
    s.stroke(x + 16, base - 22, x + w - 20, base - 26, CRIMSON)
    # coin on the tallest bar
    s.blob(x + 24 + 4 * 54 + 17, base - 26, 6, AMBER)
    s.write(x + 24 + 4 * 54 + 14, base - 29, "$", 1, NAVY)
    s.box(x, y + h - 6, w, 6, SAND)


def mark_globe(s, x, y):
    s.blob(x + 8, y + 8, 8, AZURE, solid=False)
    s.rule_h(x, y + 8, 16, AZURE)
    s.rule_v(x + 8, y, 16, AZURE)
    s.blob(x + 5, y + 5, 2, LEAF)
    s.blob(x + 11, y + 11, 2, LEAF)


def mark_pillars(s, x, y):
    for n in range(3):
        s.box(x + 1 + n * 5, y + 4, 3, 9, NAVY)
    s.box(x, y + 2, 16, 2, NAVY)
    s.box(x, y + 13, 16, 2, NAVY)


def mark_sun(s, x, y):
    s.blob(x + 8, y + 8, 5, AMBER)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        s.stroke(x + 8, y + 8,
                 x + 8 + int(9 * math.cos(rad)),
                 y + 8 + int(9 * math.sin(rad)), AMBER)


def mark_star(s, x, y):
    s.write(x + 2, y + 2, "*", 2, CRIMSON)


def mark_flask(s, x, y):
    s.box(x + 7, y + 1, 2, 5, TEAL)
    s.tri(x + 8, y + 5, x + 2, y + 15, x + 14, y + 15, TEAL)
    s.box(x + 5, y + 11, 6, 3, WHITE)


def mark_coin(s, x, y):
    s.blob(x + 8, y + 8, 7, AMBER)
    s.write(x + 5, y + 5, "$", 1, NAVY)

# ---- page content: Saturday 28 November 2026 ----

FEATURES = [
    ("AFGHANISTAN", "SCHOOL BLAST KILLS SEVEN",
     "A depot blast beside a middle school in Kunar kills seven "
     "students and injures nearly 100, officials say.",
     art_school, CRIMSON),
    ("UKRAINE", "DRONE RECORD OVER MOSCOW",
     "Russia says it downed 1,246 Ukrainian drones overnight, a "
     "record claim; Kyiv offers a Black Sea ceasefire.",
     art_drone, AZURE),
    ("SAUDI ARABIA", "MISSILE AT RIYADH STOPPED",
     "Saudi defences down a Houthi cruise missile aimed at Riyadh, "
     "the third weapon type fired in 72 hours.",
     art_missile, EMBER),
    ("TAIWAN", "TAIWAN VOTES NUCLEAR BACK",
     "Voters back a return to nuclear power; the KMT takes 11 of 22 "
     "local posts, the DPP 10, as China circles the island.",
     art_ballot, NAVY),
    ("AUSTRALIA", "LABOR LOSES VICTORIA",
     "The Liberals win a landslide in Victoria, ending 12 years of "
     "Labor rule; Jess Wilson becomes premier.",
     art_parliament, TEAL),
    ("GERMANY", "RECORD BUDGET PASSES",
     "The Bundestag passes a record 556bn euro budget for 2027, "
     "with 12bn euros in aid for Ukraine.",
     art_budget, WINE),
]

BRIEFS = [
    ("EUROPE", mark_pillars, NAVY, [
        "Spain votes Sunday in a snap election; the right leads polls.",
        "EU budget talks collapse as leaders split over spending.",
        "UK details a new EU deal as post-Brexit ties are reset.",
        "Russia bans buckwheat exports for six months.",
    ]),
    ("ASIA-PACIFIC", mark_globe, AZURE, [
        "India proposes freezing Lok Sabha seat shares until 2051.",
        "China sends 33 warplanes and 8 warships around Taiwan.",
        "Uganda starts Africa's first mRNA Ebola vaccine trial.",
        "BepiColombo reaches Mercury after a mid-flight glitch.",
    ]),
    ("MIDDLE EAST & AFRICA", mark_sun, EMBER, [
        "US forces disable a ship it says breached the Iran blockade.",
        "Iran steps up attacks on Hormuz oil shipping, Al-Monitor says.",
        "UN peacekeepers prepare to leave southern Lebanon.",
        "Kenya cult leader guilty over 123 followers fasting to death.",
    ]),
    ("AMERICAS", mark_star, CRIMSON, [
        "Argentina bars its central bank from printing money.",
        "Peru helicopter crash kills eight in the VRAEM valley.",
        "El Nino rains flood cities in Peru and Ecuador.",
        "Canada court upholds Quebec's religious symbols ban.",
    ]),
    ("SCIENCE & TECH", mark_flask, TEAL, [
        "Report: hackers breached US Air Force cloud systems.",
        "AI buildout may cost firms $1.8tn, Fortune modelling says.",
        "Nvidia chief's return sparks a fresh AI deepfake deluge.",
        "US crafts a plan for a 'black-level' cyber attack.",
    ]),
    ("MARKETS & LIFE", mark_coin, AMBER, [
        "Black Friday online sales hit $12.9bn, up 9.2% on last year.",
        "Malinin wins the NHK Trophy, books a Grand Prix Final spot.",
        "Columbus knock Messi's Inter Miami out of the MLS playoffs.",
        "Steelers rout the Broncos 27-5 on Black Friday.",
    ]),
]

FOOTER = [
    "Eight bodies found on a migrant boat off the Canary Islands.",
    "Turkey's president to meet his Greek counterpart in Istanbul.",
    "'Mushroom killer' appeals to Australia's highest court.",
    "Dhaka vows to arrest ex-premier Sheikh Hasina.",
]


def _masthead(s):
    s.box(0, 0, W, 92, NAVY)
    title = "THE WORLD IN ONE DAY"
    s.write((W - s.measure(title, 4)) // 2, 12, title, 4, WHITE)
    s.box(16, 52, W - 32, 2, AMBER)
    date = "SATURDAY, 28 NOVEMBER 2026"
    s.write((W - s.measure(date, 2)) // 2, 60, date, 2, AMBER)
    sub = "THE DAY'S WORLD NEWS IN ONE IMAGE"
    s.write((W - s.measure(sub, 1)) // 2, 80, sub, 1, (200, 205, 215))


def _lead(s):
    ly, lh = 100, 196
    art_clinic(s, 16, ly, 360, lh)
    tx = 392
    s.write(tx, ly + 6, "LEAD - GAZA", 2, CRIMSON)
    s.write(tx, ly + 30, "MSF STRIKE KILLS TWO", 3, INK)
    s.write(tx, ly + 58, "CLINIC HIT IN GAZA CITY", 2, NAVY)
    s.paragraph(tx, ly + 88,
                "An Israeli strike killed two Doctors Without Borders "
                "watchmen outside a Gaza City clinic, the charity says, "
                "taking its staff killed in Gaza to 17. Hamas says Israel "
                "also tried to kill its chief's son; he survived.",
                1, INK, 600, limit=6)
    s.write(tx, ly + 168, "REUTERS / CNN - SATURDAY, 28 NOVEMBER", 1, ASH)


def _features(s):
    s.write(16, 306, "THE BIG STORIES", 2, INK)
    s.rule_h(16, 326, W - 32, INK)
    for n in range(len(FEATURES)):
        kick, head, body, art, col = FEATURES[n]
        fx = 16 + (n % 3) * (322 + 13)
        fy = 334 + (n // 3) * 128
        s.box(fx, fy, 322, 120, CARD)
        s.box(fx, fy, 322, 3, col)
        art(s, fx + 4, fy + 8, 314, 40)
        s.write(fx + 8, fy + 52, kick, 1, col)
        s.write(fx + 8, fy + 64, head, 2, INK)
        s.paragraph(fx + 8, fy + 88, body, 1, INK, 306, limit=2)


def _briefs(s):
    by = 604
    s.write(16, by, "THE DAY IN BRIEF", 2, INK)
    tag = "35 STORIES - 8 REGIONS"
    s.write(W - 16 - s.measure(tag, 1), by + 4, tag, 1, ASH)
    s.rule_h(16, by + 22, W - 32, INK)
    for n in range(len(BRIEFS)):
        region, icon, col, items = BRIEFS[n]
        gx = 16 + (n % 3) * (322 + 13)
        gy = by + 30 + (n // 3) * 160
        s.box(gx, gy, 322, 152, CARD)
        s.box(gx, gy, 322, 3, col)
        icon(s, gx + 8, gy + 10)
        s.write(gx + 28, gy + 12, region, 2, col)
        iy = gy + 34
        for item in items:
            iy = s.paragraph(gx + 10, iy, "- " + item, 1, INK, 302,
                             limit=2, gap=1)
            iy += 5


def _footer(s):
    fy = 948
    s.rule_h(16, fy, W - 32, INK)
    for n in range(len(FOOTER)):
        fx = 16 + n * (242 + 13)
        s.paragraph(fx, fy + 8, FOOTER[n], 1, INK, 236, limit=3, gap=1)
    s.write(16, 1002, "SOURCES: REUTERS - AP - BBC - NYT - CNN - AFP",
            1, ASH)


def compose():
    sheet = Sheet()
    _masthead(sheet)
    _lead(sheet)
    _features(sheet)
    _briefs(sheet)
    _footer(sheet)
    return sheet


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = encode_png(compose(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
