"""The World in One Day -- Saturday, 28 November 2026.

One newspaper front page for the day's world news, painted pixel by
pixel with nothing but the Python standard library. The program reads
no files, reaches no network, and always writes the same bytes: run
it twice and the two PNGs match exactly.

Thirty-five stories from eight regions fill the page: the lead on the
Gaza clinic strike, six big stories with a picture each, twenty-four
short items grouped by region, and four more along the foot. Every
column carries its own drawing, so no story stands without a picture.

The result lands in $MAKEFUN_OUTPUT_DIR as entry.png (or /output).
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024


def C(r, g, b):
    return (r, g, b)


PAPER = C(247, 240, 222)
CARD = C(255, 252, 244)
INK = C(26, 26, 26)
NAVY = C(16, 32, 56)
CRIMSON = C(176, 32, 32)
AZURE = C(28, 78, 128)
TEAL = C(14, 118, 108)
AMBER = C(196, 146, 26)
LEAF = C(44, 128, 64)
EMBER = C(212, 102, 32)
SKYBLUE = C(138, 188, 222)
OCEAN = C(22, 98, 158)
SAND = C(222, 198, 144)
ASH = C(118, 114, 104)
PALE = C(232, 224, 204)
WHITE = C(255, 255, 255)
WINE = C(118, 18, 18)
NIGHT = C(30, 28, 44)
DUST = C(214, 200, 170)
RUBBLE = C(120, 104, 84)

# A 5x7 pixel font. Each glyph is seven row values; in a row value the
# leftmost column is bit 4 and the rightmost is bit 0.
GLYPHS = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (15, 16, 16, 16, 16, 16, 15),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (15, 16, 16, 23, 17, 17, 14),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31),
    "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (14, 16, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 2, 4, 4, 4),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 1, 14),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 0, 4, 8),
    "'": (0, 4, 4, 0, 0, 0, 0),
    "$": (4, 15, 20, 14, 5, 30, 4),
    "%": (25, 26, 2, 4, 8, 23, 19),
    "-": (0, 0, 0, 14, 0, 0, 0),
    ":": (0, 12, 12, 0, 12, 12, 0),
    "/": (1, 1, 2, 2, 4, 4, 8),
    "(": (7, 4, 8, 8, 8, 4, 7),
    ")": (24, 4, 2, 2, 2, 4, 24),
    "&": (12, 18, 20, 8, 21, 18, 13),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 2, 4, 0, 4),
    "+": (0, 4, 4, 31, 4, 4, 0),
    "=": (0, 0, 31, 0, 31, 0, 0),
    ";": (0, 12, 12, 0, 12, 12, 8),
    "*": (0, 21, 14, 31, 14, 21, 0),
    "#": (21, 21, 31, 21, 31, 21, 21),
}


class Canvas:
    """A 1024x1024 RGB canvas with the verbs this page needs."""

    def __init__(self):
        self.px = bytearray(bytes(PAPER) * (W * H))

    def _off(self, x, y):
        return (y * W + x) * 3

    def put(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            at = self._off(x, y)
            self.px[at:at + 3] = bytes(col)

    def fill(self, x, y, w, h, col):
        lo_x = max(x, 0)
        lo_y = max(y, 0)
        hi_x = min(x + w, W)
        hi_y = min(y + h, H)
        if hi_x <= lo_x or hi_y <= lo_y:
            return
        run = bytes(col) * (hi_x - lo_x)
        for yy in range(lo_y, hi_y):
            at = self._off(lo_x, yy)
            self.px[at:at + len(run)] = run

    def hline(self, x, y, w, col):
        self.fill(x, y, w, 1, col)

    def vline(self, x, y, h, col):
        self.fill(x, y, 1, h, col)

    def seg(self, x0, y0, x1, y1, col):
        """Bresenham line: step the long axis, err the short one."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, col, ring=False):
        """Filled disc: for each row, half-width from Pythagoras."""
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            half = int((r * r - dy * dy) ** 0.5)
            if ring:
                self.put(cx - half, yy, col)
                self.put(cx + half, yy, col)
            else:
                self.fill(cx - half, yy, half * 2 + 1, 1, col)

    def poly(self, ax, ay, bx, by, cx, cy, col):
        """Filled triangle by barycentric edge tests."""
        min_x = min(ax, bx, cx)
        max_x = max(ax, bx, cx)
        min_y = min(ay, by, cy)
        max_y = max(ay, by, cy)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if den == 0:
            return
        for yy in range(min_y, max_y + 1):
            for xx in range(min_x, max_x + 1):
                w0 = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / den
                w1 = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / den
                w2 = 1.0 - w0 - w1
                if w0 >= 0 and w1 >= 0 and w2 >= 0:
                    self.put(xx, yy, col)

    def char(self, x, y, ch, scale, col):
        rows = GLYPHS.get(ch, GLYPHS[" "])
        for r in range(7):
            bits = rows[r]
            for c in range(5):
                if bits & (1 << (4 - c)):
                    self.fill(x + c * scale, y + r * scale,
                              scale, scale, col)

    def text(self, x, y, s, scale, col):
        cur = x
        for ch in s.upper():
            self.char(cur, y, ch, scale, col)
            cur += 6 * scale
        return cur

    def textw(self, s, scale):
        return len(s) * 6 * scale

    def flow(self, s, scale, max_w):
        """Greedy wrap: keep adding words while the line still fits."""
        out = []
        rest = s.split(" ")
        line = ""
        while rest:
            word = rest.pop(0)
            cand = word if line == "" else line + " " + word
            if self.textw(cand, scale) <= max_w:
                line = cand
            else:
                if line != "":
                    out.append(line)
                line = word
        if line != "":
            out.append(line)
        return out

    def block(self, x, y, s, scale, col, max_w, limit=None, gap=2):
        lines = self.flow(s, scale, max_w)
        if limit is not None:
            lines = lines[:limit]
        step = 7 * scale + gap
        for i, ln in enumerate(lines):
            self.text(x, y + i * step, ln, scale, col)
        return y + len(lines) * step


def _piece(kind, payload):
    size = struct.pack(">I", len(payload))
    crc = struct.pack(">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)
    return size + kind + payload + crc


def write_png(cv, path):
    raw = b"".join(
        b"\x00" + bytes(cv.px[yy * W * 3:(yy + 1) * W * 3])
        for yy in range(H))
    blob = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _piece(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += _piece(b"IDAT", blob)
    png += _piece(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)

# ---- pictures: one drawing per column ----

def pic_clinic(cv, x, y, w, h):
    """A Gaza clinic at night: white walls, red cross, smoke, sirens."""
    cv.fill(x, y, w, h, NIGHT)
    for sx, sy in ((12, 10), (w - 22, 8), (48, 24), (w - 58, 28)):
        cv.text(x + sx, y + sy, "*", 1, AMBER)
    cv.disc(x + w - 32, y + 22, 11, PALE)
    cv.disc(x + w - 28, y + 18, 9, NIGHT)
    # clinic block with a red cross sign
    cv.fill(x + 36, y + h - 98, w - 72, 92, WHITE)
    cv.fill(x + 36, y + h - 98, w - 72, 4, CRIMSON)
    cx = x + w // 2
    cv.fill(cx - 14, y + h - 86, 28, 28, CRIMSON)
    cv.fill(cx - 5, y + h - 82, 10, 20, WHITE)
    cv.fill(cx - 10, y + h - 77, 20, 10, WHITE)
    for wx in (x + 56, cx - 32, x + w - 116):
        cv.fill(wx, y + h - 50, 26, 20, (190, 205, 220))
        cv.hline(wx, y + h - 40, 26, NAVY)
        cv.vline(wx + 13, y + h - 50, 20, NAVY)
    # smoke curling from the roof corner
    for dx, dy, r in ((w - 74, -120, 9), (w - 62, -134, 11),
                      (w - 88, -106, 7)):
        cv.disc(x + dx, y + h + dy, r, (96, 92, 106))
    # blast flash behind the roofline
    bx, by = x + w - 48, y + h - 106
    for r, shade in ((13, EMBER), (8, AMBER), (4, WHITE)):
        cv.disc(bx, by, r, shade)
    cv.fill(x, y + h - 6, w, 6, INK)
    cv.text(x + 10, y + 8, "MSF CLINIC - GAZA CITY", 1, WHITE)


def pic_school(cv, x, y, w, h):
    """A schoolhouse beside a depot blast in Kunar at dawn."""
    cv.fill(x, y, w, h, (240, 214, 170))
    cv.disc(x + 24, y + 8, 5, AMBER)
    bx, by = x + w - 56, y + 14
    for r, shade in ((11, EMBER), (7, AMBER), (4, WHITE)):
        cv.disc(bx, by, r, shade)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        ex = bx + int(15 * math.cos(rad))
        ey = by + int(15 * math.sin(rad))
        cv.seg(bx, by, ex, ey, AMBER)
    for dx, dy, r in ((-30, -8, 5), (-24, -14, 6), (26, -10, 5)):
        cv.disc(bx + dx, by + dy, r, (120, 110, 96))
    # schoolhouse, left
    cv.fill(x + 12, y + 18, 92, 16, WHITE)
    cv.poly(x + 8, y + 18, x + 108, y + 18, x + 58, y + 8, CRIMSON)
    cv.fill(x + 50, y + 24, 14, 10, NAVY)
    for wx in (x + 20, x + 82):
        cv.fill(wx, y + 22, 12, 8, SKYBLUE)
    cv.fill(x, y + h - 6, w, 6, SAND)


def pic_drone(cv, x, y, w, h):
    """A drone over a radar dish in the desert dusk."""
    cv.fill(x, y, w, h, (232, 214, 180))
    cv.disc(x + 26, y + 12, 8, AMBER)
    dx, dy = x + 60, y + 12
    cv.fill(dx - 14, dy, 28, 6, INK)
    cv.fill(dx - 4, dy + 6, 8, 5, INK)
    for rx in (dx - 22, dx + 12):
        cv.hline(rx, dy - 2, 12, INK)
        cv.disc(rx + 6, dy - 2, 2, INK)
    cv.seg(dx - 10, dy + 11, dx - 17, dy + 21, INK)
    cv.seg(dx + 10, dy + 11, dx + 17, dy + 21, INK)
    # radar dish, bottom right
    cv.seg(x + w - 24, y + h - 6, x + w - 38, y + h - 26, INK)
    cv.poly(x + w - 38, y + h - 26, x + w - 56, y + h - 30,
            x + w - 44, y + h - 12, OCEAN)
    cv.fill(x, y + h - 6, w, 6, SAND)
    cv.text(x + w - 66, y + 4, "1,246 DOWN", 1, CRIMSON)


def pic_missile(cv, x, y, w, h):
    """An interceptor streaks up to meet a missile over Riyadh."""
    cv.fill(x, y, w, h, (24, 30, 58))
    for sx, sy in ((16, 8), (w - 20, 12), (60, 30), (w - 70, 34)):
        cv.text(x + sx, y + sy, "*", 1, WHITE)
    cv.disc(x + w - 34, y + 16, 9, PALE)
    # city skyline
    for n, bh in enumerate((16, 26, 20, 30, 18)):
        rx = x + 8 + n * 60
        cv.fill(rx, y + h - 8 - bh, 34, bh, (52, 58, 84))
        cv.fill(rx + 14, y + h - 8 - bh - 8, 6, 8, (52, 58, 84))
    # incoming missile, top right, diving down
    mx, my = x + w - 60, y + 6
    cv.poly(mx, my, mx - 14, my + 6, mx - 14, my - 6, EMBER)
    cv.fill(mx - 34, my - 3, 20, 6, INK)
    cv.seg(mx - 34, my, mx - 52, my + 4, AMBER)
    # interceptor rising from the left
    ix, iy = x + 40, y + h - 20
    cv.poly(ix, iy - 14, ix - 6, iy, ix + 6, iy, WHITE)
    cv.fill(ix - 3, iy, 6, 12, WHITE)
    cv.seg(ix, iy + 12, ix - 4, iy + 18, AMBER)
    cv.seg(ix, iy, ix + 30, iy - 26, WHITE)
    # burst where they meet
    bx, by = x + w // 2 + 10, y + h // 2 - 6
    for r, shade in ((12, EMBER), (7, AMBER), (3, WHITE)):
        cv.disc(bx, by, r, shade)
    cv.fill(x, y + h - 6, w, 6, INK)


def pic_ballot(cv, x, y, w, h):
    """A ballot box with a voting slip and a rising sun behind it."""
    cv.fill(x, y, w, h, (226, 234, 240))
    cv.disc(x + 40, y + 10, 6, AMBER)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        cv.seg(x + 40, y + 10,
               x + 40 + int(10 * math.cos(rad)),
               y + 10 + int(10 * math.sin(rad)), AMBER)
    # ballot box
    cv.fill(x + w // 2 - 52, y + h - 16, 104, 10, NAVY)
    cv.fill(x + w // 2 - 52, y + h - 16, 104, 2, WHITE)
    # slip going in, with a tick
    cv.fill(x + w // 2 - 16, y + 2, 32, 18, WHITE)
    cv.fill(x + w // 2 - 16, y + 2, 32, 18, INK)
    cv.fill(x + w // 2 - 14, y + 4, 28, 14, WHITE)
    cv.seg(x + w // 2 - 10, y + 12, x + w // 2 - 4, y + 16, CRIMSON)
    cv.seg(x + w // 2 - 4, y + 16, x + w // 2 + 10, y + 6, CRIMSON)
    cv.fill(x, y + h - 6, w, 6, SAND)


def pic_parliament(cv, x, y, w, h):
    """A parliament house with columns and a flag."""
    cv.fill(x, y, w, h, PALE)
    cx = x + w // 2
    cv.poly(cx - 44, y + 4, cx + 44, y + 4, cx, y + 12, NAVY)
    cv.fill(x + 40, y + 12, w - 80, 2, NAVY)
    for n in range(4):
        px = x + 52 + n * 52
        cv.fill(px, y + 14, 9, h - 20, NAVY)
    cv.fill(x + 40, y + h - 6, w - 80, 2, NAVY)
    # flag pole with a waving flag, right side
    fx = x + w - 30
    cv.vline(fx, y + 2, 16, INK)
    for n in range(3):
        shade = AZURE if n % 2 == 0 else WHITE
        cv.fill(fx + 2, y + 2 + n * 4, 22, 3, shade)
    cv.fill(x, y + h - 6, w, 6, SAND)


def pic_budget(cv, x, y, w, h):
    """A rising bar chart of the budget, with a coin on top."""
    cv.fill(x, y, w, h, (226, 232, 240))
    base = y + h - 8
    for n, bh in enumerate((6, 10, 9, 15, 20)):
        bx = x + 24 + n * 54
        shade = AZURE if n < 4 else AMBER
        cv.fill(bx, base - bh, 34, bh, shade)
    cv.seg(x + 16, base - 22, x + w - 20, base - 26, CRIMSON)
    # coin on the tallest bar
    cv.disc(x + 24 + 4 * 54 + 17, base - 26, 6, AMBER)
    cv.text(x + 24 + 4 * 54 + 14, base - 29, "$", 1, NAVY)
    cv.fill(x, y + h - 6, w, 6, SAND)


def mark_globe(cv, x, y):
    cv.disc(x + 8, y + 8, 8, AZURE, ring=True)
    cv.hline(x, y + 8, 16, AZURE)
    cv.vline(x + 8, y, 16, AZURE)
    cv.disc(x + 5, y + 5, 2, LEAF)
    cv.disc(x + 11, y + 11, 2, LEAF)


def mark_pillars(cv, x, y):
    for n in range(3):
        cv.fill(x + 1 + n * 5, y + 4, 3, 9, NAVY)
    cv.fill(x, y + 2, 16, 2, NAVY)
    cv.fill(x, y + 13, 16, 2, NAVY)


def mark_sun(cv, x, y):
    cv.disc(x + 8, y + 8, 5, AMBER)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        cv.seg(x + 8, y + 8,
               x + 8 + int(9 * math.cos(rad)),
               y + 8 + int(9 * math.sin(rad)), AMBER)


def mark_star(cv, x, y):
    cv.text(x + 2, y + 2, "*", 2, CRIMSON)


def mark_flask(cv, x, y):
    cv.fill(x + 7, y + 1, 2, 5, TEAL)
    cv.poly(x + 8, y + 5, x + 2, y + 15, x + 14, y + 15, TEAL)
    cv.fill(x + 5, y + 11, 6, 3, WHITE)


def mark_coin(cv, x, y):
    cv.disc(x + 8, y + 8, 7, AMBER)
    cv.text(x + 5, y + 5, "$", 1, NAVY)

# ---- page content: Saturday 28 November 2026 ----

FEATURES = [
    ("AFGHANISTAN", "SCHOOL BLAST KILLS SEVEN",
     "A depot blast beside a middle school in Kunar kills seven "
     "students and injures nearly 100, officials say.",
     pic_school, CRIMSON),
    ("UKRAINE", "DRONE RECORD OVER MOSCOW",
     "Russia says it downed 1,246 Ukrainian drones overnight, a "
     "record claim; Kyiv offers a Black Sea ceasefire.",
     pic_drone, AZURE),
    ("SAUDI ARABIA", "MISSILE AT RIYADH STOPPED",
     "Saudi defences down a Houthi cruise missile aimed at Riyadh, "
     "the third weapon type fired in 72 hours.",
     pic_missile, EMBER),
    ("TAIWAN", "TAIWAN VOTES NUCLEAR BACK",
     "Voters back a return to nuclear power; the KMT takes 11 of 22 "
     "local posts, the DPP 10, as China circles the island.",
     pic_ballot, NAVY),
    ("AUSTRALIA", "LABOR LOSES VICTORIA",
     "The Liberals win a landslide in Victoria, ending 12 years of "
     "Labor rule; Jess Wilson becomes premier.",
     pic_parliament, TEAL),
    ("GERMANY", "RECORD BUDGET PASSES",
     "The Bundestag passes a record 556bn euro budget for 2027, "
     "with 12bn euros in aid for Ukraine.",
     pic_budget, WINE),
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


def masthead(cv):
    cv.fill(0, 0, W, 92, NAVY)
    title = "THE WORLD IN ONE DAY"
    cv.text((W - cv.textw(title, 4)) // 2, 12, title, 4, WHITE)
    cv.fill(16, 52, W - 32, 2, AMBER)
    date = "SATURDAY, 28 NOVEMBER 2026"
    cv.text((W - cv.textw(date, 2)) // 2, 60, date, 2, AMBER)
    sub = "THE DAY'S WORLD NEWS IN ONE IMAGE"
    cv.text((W - cv.textw(sub, 1)) // 2, 80, sub, 1, (200, 205, 215))


def lead(cv):
    ly, lh = 100, 196
    pic_clinic(cv, 16, ly, 360, lh)
    tx = 392
    cv.text(tx, ly + 6, "LEAD - GAZA", 2, CRIMSON)
    cv.text(tx, ly + 30, "MSF STRIKE KILLS TWO", 3, INK)
    cv.text(tx, ly + 58, "CLINIC HIT IN GAZA CITY", 2, NAVY)
    cv.block(tx, ly + 88,
             "An Israeli strike killed two Doctors Without Borders "
             "watchmen outside a Gaza City clinic, the charity says, "
             "taking its staff killed in Gaza to 17. Hamas says Israel "
             "also tried to kill its chief's son; he survived.",
             1, INK, 600, limit=6)
    cv.text(tx, ly + 168, "REUTERS / CNN - SATURDAY, 28 NOVEMBER", 1, ASH)


def features(cv):
    cv.text(16, 306, "THE BIG STORIES", 2, INK)
    cv.hline(16, 326, W - 32, INK)
    for n, (kick, head, body, art, col) in enumerate(FEATURES):
        fx = 16 + (n % 3) * 335
        fy = 334 + (n // 3) * 128
        cv.fill(fx, fy, 322, 120, CARD)
        cv.fill(fx, fy, 322, 3, col)
        art(cv, fx + 4, fy + 8, 314, 40)
        cv.text(fx + 8, fy + 52, kick, 1, col)
        cv.text(fx + 8, fy + 64, head, 2, INK)
        cv.block(fx + 8, fy + 88, body, 1, INK, 306, limit=2)


def briefs(cv):
    by = 604
    cv.text(16, by, "THE DAY IN BRIEF", 2, INK)
    tag = "35 STORIES - 8 REGIONS"
    cv.text(W - 16 - cv.textw(tag, 1), by + 4, tag, 1, ASH)
    cv.hline(16, by + 22, W - 32, INK)
    for n, (region, icon, col, items) in enumerate(BRIEFS):
        gx = 16 + (n % 3) * 335
        gy = by + 30 + (n // 3) * 160
        cv.fill(gx, gy, 322, 152, CARD)
        cv.fill(gx, gy, 322, 3, col)
        icon(cv, gx + 8, gy + 10)
        cv.text(gx + 28, gy + 12, region, 2, col)
        iy = gy + 34
        for item in items:
            iy = cv.block(gx + 10, iy, "- " + item, 1, INK, 302,
                          limit=2, gap=1)
            iy += 5


def footer(cv):
    fy = 948
    cv.hline(16, fy, W - 32, INK)
    for n, line in enumerate(FOOTER):
        fx = 16 + n * 255
        cv.block(fx, fy + 8, line, 1, INK, 236, limit=3, gap=1)
    cv.text(16, 1002, "SOURCES: REUTERS - AP - BBC - NYT - CNN - AFP",
            1, ASH)


def compose():
    cv = Canvas()
    masthead(cv)
    lead(cv)
    features(cv)
    briefs(cv)
    footer(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(compose(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
