#!/usr/bin/env python3
"""The World in One Day - Friday 27 November 2026.

A single-page newspaper front page that sums up Friday 27 November 2026
in 36 verified stories. Pure Python standard library: a small canvas
with its own 5x7 bitmap font, vector scene drawing, and a hand-rolled
PNG writer. No network, no files besides the entry image, deterministic
(two runs produce byte-identical output).

The program writes exactly one file, entry.png, into the directory named
by the MAKEFUN_OUTPUT_DIR environment variable (default /output). It
never writes next to this script, so it runs cleanly on a read-only
filesystem.
"""

import os
import struct
import sys
import zlib
from binascii import crc32

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------

CREAM = (247, 241, 227)      # page paper
PAPER = (255, 253, 246)      # card paper
INK = (26, 26, 46)           # body ink
NAVY = (20, 38, 79)          # masthead
RED = (176, 30, 36)          # accent red
DARKRED = (122, 18, 24)
GOLD = (201, 162, 39)
GREY = (107, 101, 88)        # secondary text
LINE = (180, 170, 148)       # hairlines
SKY = (146, 190, 224)
SKY_DARK = (58, 88, 138)
SEA = (44, 98, 140)
SEA_DARK = (24, 62, 96)
SAND = (226, 205, 158)
GREEN = (46, 110, 64)
ORANGE = (214, 110, 30)
YELLOW = (240, 200, 60)
WHITE = (255, 255, 255)
BLACK = (10, 10, 14)
SMOKE = (120, 118, 112)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is seven rows of five bits, written as
# strings of '#' and '.' so the shapes are readable at a glance.
# ---------------------------------------------------------------------------

_FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    '`': ("01000", "00100", "00000", "00000", "00000", "00000", "00000"),
}

# Degree sign, middle dot and multiplication cross are drawn as extras.
_FONT['\u00b0'] = ("01100", "10010", "10010", "01100", "00000", "00000", "00000")
_FONT['\u00b7'] = ("00000", "00000", "00000", "00000", "01100", "01100", "00000")
_FONT['\u00d7'] = ("00000", "10001", "01010", "00100", "01010", "10001", "00000")
_FONT['\u2013'] = _FONT['-']
_FONT['\u2014'] = ("00000", "00000", "00000", "11111", "00000", "00000", "00000")

# Normalise curly punctuation to the straight glyphs above.
_NORMALISE = {
    '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"',
    '\u2026': '.', '\u2022': '*', '\u00a0': ' ',
}


def _glyph(ch):
    return _FONT.get(_NORMALISE.get(ch, ch), _FONT['?'])


def text_width(text, scale=1):
    """Pixel width of text at the given integer scale."""
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale=1):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    char_w = 6 * scale
    per_line = max(1, max_width // char_w)
    words = text.split(' ')
    lines = []
    cur = ''
    for w in words:
        trial = w if not cur else cur + ' ' + w
        if len(trial) <= per_line:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # A single over-long word is hard-split.
            while len(w) > per_line:
                lines.append(w[:per_line])
                w = w[per_line:]
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.buf = bytearray(width * height * 3)
        self.fill(background)

    def fill(self, colour):
        r, g, b = colour
        self.buf[0::3] = bytes([r]) * (self.w * self.h)
        self.buf[1::3] = bytes([g]) * (self.w * self.h)
        self.buf[2::3] = bytes([b]) * (self.w * self.h)

    def px(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = colour

    def rect(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = colour
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            span = (x1 - x0) * 3
            self.buf[base:base + span] = bytes((r, g, b)) * (x1 - x0)

    def outline(self, x, y, w, h, colour, t=1):
        self.rect(x, y, w, t, colour)
        self.rect(x, y + h - t, w, t, colour)
        self.rect(x, y, t, h, colour)
        self.rect(x + w - t, y, t, h, colour)

    def hline(self, x, y, w, colour):
        self.rect(x, y, w, 1, colour)

    def vline(self, x, y, h, colour):
        self.rect(x, y, 1, h, colour)

    def line(self, x0, y0, x1, y1, colour):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, colour, filled=True):
        if r <= 0:
            return
        if filled:
            for yy in range(-r, r + 1):
                half = int((r * r - yy * yy) ** 0.5)
                self.rect(cx - half, cy + yy, half * 2 + 1, 1, colour)
        else:
            x, y, d = 0, r, 3 - 2 * r
            while x <= y:
                for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                               (x, -y), (y, -x), (-x, -y), (-y, -x)):
                    self.px(cx + sx, cy + sy, colour)
                if d < 0:
                    d += 4 * x + 6
                else:
                    d += 4 * (x - y) + 10
                    y -= 1
                x += 1

    def ellipse(self, cx, cy, rx, ry, colour):
        if rx <= 0 or ry <= 0:
            return
        for yy in range(-ry, ry + 1):
            half = int(rx * (1 - (yy * yy) / (ry * ry)) ** 0.5)
            self.rect(cx - half, cy + yy, half * 2 + 1, 1, colour)

    def triangle(self, pts, colour):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for y in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by) or y == ymax:
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                self.rect(xa, y, xb - xa + 1, 1, colour)

    def polygon(self, pts, colour):
        ymin = min(y for _, y in pts)
        ymax = max(y for _, y in pts)
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa, xb = int(xs[j]), int(xs[j + 1])
                self.rect(xa, y, xb - xa + 1, 1, colour)

    def point_in_polygon(self, x, y, pts):
        inside = False
        n = len(pts)
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay > y) != (by > y):
                xin = ax + (y - ay) * (bx - ax) / (by - ay)
                if x < xin:
                    inside = not inside
        return inside

    def text(self, x, y, text, colour, scale=1):
        """Draw text left-aligned at (x, y); returns the pixel width."""
        cx = x
        for ch in text:
            glyph = _glyph(ch)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, colour)
            cx += 6 * scale
        return cx - x

    def text_centred(self, cx, y, text, colour, scale=1):
        w = text_width(text, scale)
        self.text(cx - w // 2, y, text, colour, scale)
        return w


# ---------------------------------------------------------------------------
# PNG writer (deterministic: fixed filter, fixed compression, no metadata)
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    return (struct.pack('>I', len(data)) + kind + data +
            struct.pack('>I', crc32(kind + data) & 0xFFFFFFFF))


def png_bytes(canvas):
    w, h = canvas.w, canvas.h
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter: none
        start = y * w * 3
        raw += canvas.buf[start:start + w * 3]
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', ihdr) +
            _chunk(b'IDAT', zlib.compress(bytes(raw), 9)) +
            _chunk(b'IEND', b''))


def validate_png(data):
    """Check signature, chunk CRCs and IHDR dimensions before writing."""
    if len(data) < 8 or data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('bad PNG signature')
    pos = 8
    seen_ihdr = False
    while pos + 8 <= len(data):
        length = struct.unpack('>I', data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if len(body) != length:
            raise ValueError('truncated chunk %r' % kind)
        crc = struct.unpack('>I', data[pos + 8 + length:pos + 12 + length])[0]
        if crc32(kind + body) & 0xFFFFFFFF != crc:
            raise ValueError('bad CRC in chunk %r' % kind)
        if kind == b'IHDR':
            w, h = struct.unpack('>II', body[:8])
            if w > 1024 or h > 1024 or w == 0 or h == 0:
                raise ValueError('bad IHDR size %dx%d' % (w, h))
            seen_ihdr = True
        pos += 12 + length
        if kind == b'IEND':
            break
    if not seen_ihdr:
        raise ValueError('no IHDR chunk')
    return True


# ---------------------------------------------------------------------------
# Stories: 36 verified for Friday 27 November 2026.
# (number, city, headline, source, region)
# ---------------------------------------------------------------------------

STORIES = [
    (1, "Kuwait City", "2 Italians killed in drone strike in Kuwait", "Reuters", "Middle East"),
    (2, "Gaza", "Hamas weighs answer after Israel kills 10 in Gaza", "Reuters", "Middle East"),
    (3, "Geneva", "Gukesh-Sindarov Game 3: 60-move draw, 1.5-1.5", "Chess.com", "Europe"),
    (4, "London", "UK net migration falls to 77,000, lowest since 1997", "Reuters / ONS", "Europe"),
    (5, "Paris", "Depardieu to stand trial over alleged 2018 rape", "Reuters", "Europe"),
    (6, "Ibiza", "Diesel tanker capsizes near Ibiza; 1 dead, 7,000t at risk", "Reuters", "Europe"),
    (7, "Washington", "Musk: every US child gets two SpaceX shares", "Reuters", "North America"),
    (8, "Kyiv", "Zelenskyy: Russia may hit the power grid again", "AP", "Europe"),
    (9, "Brussels", "EU leaders split on 45bn euro Ukraine loan", "Reuters", "Europe"),
    (10, "Hanoi", "Vietnam races to finish US trade deal as 35% tariffs loom", "Reuters", "South-East Asia"),
    (11, "Atlanta", "BBC appeals in Trump's Florida defamation case", "Guardian", "North America"),
    (12, "New York", "Black Friday: doorbusters open the holiday rush", "AP", "North America"),
    (13, "Pittsburgh", "Steelers release Aaron Rodgers; Rudolph starts", "NBC", "North America"),
    (14, "Batumi", "Europa League halted 30 min as police clash with fans", "theScore", "Europe"),
    (15, "Singapore", "Singapore and CMA CGM trial cleaner ship fuels", "MPA", "South-East Asia"),
    (16, "Paris", "France's mainstream risks presidential-vote debacle", "BBC", "Europe"),
    (17, "Patna", "Politician facing murder charges hosts 400,000-guest wedding", "Guardian", "South Asia"),
    (18, "Jazan", "Houthi attack on Saudi refinery kills Nepali worker", "Saudi Energy Ministry", "Middle East"),
    (19, "Kathmandu", "Nepal to declare 4,000 flood missing dead", "AFP", "South Asia"),
    (20, "Bunia", "Ebola cases pass 12,000 in DR Congo; 5,904 dead", "Reuters", "Sub-Saharan Africa"),
    (21, "Pyongyang", "Kim vows permanent nuclear armament", "KCNA", "East Asia"),
    (22, "Conakry", "Guinea approves $1bn Simandou wealth fund", "Reuters", "Sub-Saharan Africa"),
    (23, "Washington", "Trump seeks probe into 'fake' GDP after 4.3% revision", "AP", "North America"),
    (24, "New Delhi", "Top court: judge must confirm PMLA attachments", "LiveLaw", "South Asia"),
    (25, "Patna", "Top court quashes release of ex-MP Anand Mohan", "Bar & Bench", "South Asia"),
    (26, "Beijing", "China's drones are reshaping Asia's militaries", "Bloomberg", "East Asia"),
    (27, "Washington", "Trump tells Putin to pull back in Europe", "Reuters", "North America"),
    (28, "Vienna", "UN: over 47,000 women killed by relatives in 2025", "UNODC", "Europe"),
    (29, "Cairo", "Petrol tanker blaze on Cairo highway kills 31", "AP", "North Africa"),
    (30, "Washington", "Storm grounds flights to Washington DCA", "FAA", "North America"),
    (31, "Wellington", "New Zealand final election results are in", "Electoral Commission", "Oceania"),
    (32, "London", "Eldridge-led group agrees $10bn Lukoil assets deal", "Reuters", "Europe"),
    (33, "Gaza", "16 schoolchildren killed in Gaza this month", "Guardian", "Middle East"),
    (34, "Dhaka", "Police fire tear gas at garment workers' protest", "Reuters", "South Asia"),
    (35, "Seoul", "Bank of Korea lifts rate to 3.25% on chip boom", "Reuters", "East Asia"),
    (36, "Kyiv", "Russian missiles hit Kyiv; 7 wounded", "Reuters", "Europe"),
]

REGIONS = [
    ("NORTH AMERICA", 7), ("EUROPE", 11), ("MIDDLE EAST", 4),
    ("NORTH AFRICA", 1), ("SUB-SAHARAN AFRICA", 2), ("SOUTH ASIA", 5),
    ("EAST ASIA", 3), ("SOUTH-EAST ASIA", 2), ("OCEANIA", 1),
]

STATS = [
    ("2", "ITALIANS KILLED · KUWAIT"),
    ("10", "KILLED IN GAZA"),
    ("77,000", "UK NET MIGRATION"),
    ("12,021", "EBOLA CASES · DRC"),
    ("400,000", "WEDDING GUESTS · BIHAR"),
    ("31", "KILLED · CAIRO BLAZE"),
]

WEATHER = ("WEATHER · GENEVA 1/5 OVERCAST · CAIRO 16/25 FINE · "
           "WASHINGTON 7/16 RAIN · NEW YORK 8/16 RAIN · "
           "SINGAPORE 23/33 THUNDERSTORMS · PARIS 1/5 FINE")

DATE_CHECK_LINES = [
    "EVERY STORY ABOVE WAS REPORTED ON FRIDAY 27 NOVEMBER 2026.",
    "LEFT OUT: MACY'S PARADE POSTPONEMENT (26 NOV) - COP31 (ENDED 22 NOV)",
    "PERU QUAKE (20 NOV) - SHENZHOU-24 (25 NOV) - UK ENERGY CAP (25 NOV)",
    "MALI: 300+ RUSSIANS KILLED (24 NOV) - BELGIUM SATELLITE FACTORY (24 NOV)",
    "SCHOOL BOMB THREATS (23 NOV) - AHMADI FLOGGING (23 NOV) - VANCE (23 NOV)",
    "INDONESIA FACTORY FIRE (21 NOV) - FRENCH NAVY METH (25 NOV) - TAIWAN CYBER (20 NOV)",
    "US TARIFFS ON EU/CHINA: FOLDED INTO VIETNAM, NO. 10.",
]

# ---------------------------------------------------------------------------
# Illustrated scenes. Each draws inside the box (x, y, w, h) using
# proportional coordinates so the same scene works at lead and card size.
# ---------------------------------------------------------------------------

_STARS = [(0.06, 0.10), (0.18, 0.05), (0.30, 0.14), (0.44, 0.07),
          (0.58, 0.12), (0.72, 0.05), (0.85, 0.11), (0.94, 0.06),
          (0.12, 0.22), (0.38, 0.20), (0.66, 0.18), (0.90, 0.24)]


def _vgrad(cv, x, y, w, h, top, bottom, steps=5):
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        cv.rect(x, y + i * h // steps, w, h // steps + 1, c)


def _drone(cv, cx, cy, s):
    cv.rect(cx - 3 * s, cy - s, 6 * s, 2 * s, (30, 30, 34))
    cv.rect(cx - 5 * s, cy - 2 * s, 10 * s, s, (60, 60, 66))
    cv.circle(cx - 4 * s, cy - 2 * s, s, (200, 200, 205))
    cv.circle(cx + 4 * s, cy - 2 * s, s, (200, 200, 205))
    cv.px(cx, cy + s, RED)


def scene(cv, n, x, y, w, h):
    X = lambda f: int(x + w * f)
    Y = lambda f: int(y + h * f)
    W = lambda f: max(1, int(w * f))
    H = lambda f: max(1, int(h * f))

    if n == 1:  # Kuwait: night drone strike on an air-defence station
        _vgrad(cv, x, y, w, h, (16, 24, 54), (48, 58, 96))
        for fx, fy in _STARS:
            cv.px(X(fx), Y(fy), WHITE)
        cv.rect(x, Y(0.72), w, H(0.28), (52, 44, 34))
        cv.rect(X(0.30), Y(0.48), W(0.40), H(0.24), (96, 92, 84))   # station
        cv.rect(X(0.36), Y(0.38), W(0.28), H(0.10), (70, 68, 62))
        cv.circle(X(0.50), Y(0.34), max(3, W(0.05)), (150, 150, 148))  # radar
        cv.line(X(0.50), Y(0.34), X(0.62), Y(0.22), (180, 180, 178))
        for fx, fy in ((0.16, 0.22), (0.78, 0.18)):
            _drone(cv, X(fx), Y(fy), max(1, w // 90))
            cv.line(X(fx), Y(fy + 0.03), X(fx + 0.10), Y(fy + 0.16), RED)
        cv.circle(X(0.44), Y(0.52), max(4, W(0.06)), ORANGE)
        cv.circle(X(0.44), Y(0.52), max(2, W(0.03)), YELLOW)
        cv.circle(X(0.60), Y(0.66), max(3, W(0.05)), SMOKE)
        cv.circle(X(0.66), Y(0.58), max(2, W(0.04)), SMOKE)

    elif n == 2:  # Gaza: apartment block hit, smoke rising
        _vgrad(cv, x, y, w, h, (214, 206, 188), (238, 228, 205))
        cv.rect(x, Y(0.78), w, H(0.22), (120, 108, 88))
        cv.rect(X(0.14), Y(0.18), W(0.34), H(0.60), (196, 178, 146))
        cv.rect(X(0.52), Y(0.30), W(0.34), H(0.48), (178, 160, 128))
        for r in range(4):
            for c in range(3):
                wx = X(0.18 + c * 0.10)
                wy = Y(0.24 + r * 0.13)
                cv.rect(wx, wy, W(0.05), H(0.06), (60, 52, 44))
        cv.polygon([(X(0.52), Y(0.30)), (X(0.86), Y(0.30)), (X(0.70), Y(0.44))],
                   (120, 104, 84))  # broken roof corner
        for i, (fx, fy, fr) in enumerate(((0.62, 0.24, 0.06), (0.68, 0.28, 0.07),
                                          (0.74, 0.26, 0.06))):
            # smoke stays inside the scene box: highest circle top is
            # y + 0.28*h - 0.07*w, comfortably below the box top edge
            cv.circle(X(fx), Y(fy), max(3, W(fr)), SMOKE)
        cv.polygon([(X(0.10), Y(0.78)), (X(0.30), Y(0.62)), (X(0.52), Y(0.78))],
                   (140, 126, 102))  # rubble
        cv.polygon([(X(0.55), Y(0.78)), (X(0.72), Y(0.66)), (X(0.90), Y(0.78))],
                   (128, 114, 92))

    elif n == 3:  # Geneva: chess board, clocks, flags
        cv.rect(x, y, w, h, (58, 92, 62))  # green felt
        bx, by = X(0.30), Y(0.10)
        sq = max(4, min(W(0.05), H(0.10)))
        for r in range(8):
            for c in range(8):
                col = PAPER if (r + c) % 2 == 0 else (52, 44, 38)
                cv.rect(bx + c * sq, by + r * sq, sq, sq, col)
        cv.outline(bx, by, sq * 8, sq * 8, GOLD, 2)
        pieces = [(0, 4, 'K', BLACK), (1, 3, 'Q', BLACK), (2, 4, 'P', BLACK),
                  (7, 3, 'K', WHITE), (6, 4, 'Q', WHITE), (5, 3, 'P', WHITE)]
        for r, c, letter, col in pieces:
            px, py = bx + c * sq + sq // 2, by + r * sq + sq // 2
            cv.circle(px, py, sq // 2, col)
            cv.text(px - 3, py - 3, letter, WHITE if col == BLACK else BLACK, 1)
        for fx in (0.06, 0.84):  # match clocks
            cv.rect(X(fx), Y(0.12), W(0.12), H(0.16), INK)
            cv.text(X(fx + 0.01), Y(0.15), "1:59", WHITE, 1)
        cv.rect(X(0.06), Y(0.72), W(0.12), H(0.14), RED)   # Swiss cross
        cv.rect(X(0.10), Y(0.75), W(0.04), H(0.08), WHITE)
        cv.rect(X(0.08), Y(0.77), W(0.08), H(0.04), WHITE)
        cv.rect(X(0.84), Y(0.72), W(0.12), H(0.14), (255, 153, 51))  # India
        cv.rect(X(0.84), Y(0.72), W(0.12), H(0.05), (255, 153, 51))
        cv.rect(X(0.84), Y(0.77), W(0.12), H(0.04), WHITE)
        cv.rect(X(0.84), Y(0.81), W(0.12), H(0.05), (19, 136, 8))

    elif n == 4:  # UK migration: falling bar chart + plane
        cv.rect(x, y, w, h, PAPER)
        cv.rect(X(0.08), Y(0.80), W(0.84), H(0.02), INK)
        cv.rect(X(0.18), Y(0.28), W(0.20), H(0.52), NAVY)
        cv.rect(X(0.58), Y(0.58), W(0.20), H(0.22), RED)
        cv.text(X(0.14), Y(0.18), "204,000", INK, 1)
        cv.text(X(0.56), Y(0.50), "77,000", RED, 1)
        cv.text(X(0.20), Y(0.86), "2024", GREY, 1)
        cv.text(X(0.60), Y(0.86), "2026", GREY, 1)
        cv.polygon([(X(0.80), Y(0.16)), (X(0.96), Y(0.20)), (X(0.80), Y(0.24))],
                   INK)  # plane nose
        cv.rect(X(0.66), Y(0.18), W(0.16), H(0.03), INK)

    elif n == 5:  # Depardieu: courthouse + gavel
        _vgrad(cv, x, y, w, h, SKY, (226, 232, 238))
        cv.polygon([(X(0.12), Y(0.34)), (X(0.50), Y(0.10)), (X(0.88), Y(0.34))],
                   (120, 108, 88))
        for fx in (0.20, 0.38, 0.56, 0.74):
            cv.rect(X(fx), Y(0.34), W(0.07), H(0.46), PAPER)
            cv.rect(X(fx - 0.01), Y(0.34), W(0.09), H(0.03), INK)
        cv.rect(x, Y(0.80), w, H(0.20), (150, 138, 116))
        cv.rect(X(0.82), Y(0.58), W(0.12), H(0.06), (96, 64, 40))  # gavel head
        cv.line(X(0.88), Y(0.64), X(0.96), Y(0.78), (96, 64, 40))

    elif n == 6:  # Ibiza: capsized tanker in the sea
        _vgrad(cv, x, y, w, h, (176, 206, 228), (220, 232, 238))
        cv.rect(x, Y(0.55), w, H(0.45), SEA)
        cv.ellipse(X(0.45), Y(0.55), W(0.30), H(0.10), (60, 44, 40))  # hull up
        cv.rect(X(0.15), Y(0.52), W(0.60), H(0.05), (60, 44, 40))
        cv.rect(X(0.38), Y(0.44), W(0.14), H(0.08), (96, 88, 80))  # keel
        for fx in (0.10, 0.30, 0.52, 0.74, 0.92):
            cv.line(X(fx), Y(0.72), X(fx + 0.06), Y(0.70), WHITE)
            cv.line(X(fx + 0.02), Y(0.88), X(fx + 0.08), Y(0.86), WHITE)
        cv.rect(X(0.72), Y(0.62), W(0.18), H(0.06), WHITE)  # rescue boat
        cv.rect(X(0.74), Y(0.62), W(0.14), H(0.02), ORANGE)
        cv.circle(X(0.20), Y(0.18), max(3, W(0.04)), SMOKE)
        cv.circle(X(0.26), Y(0.12), max(2, W(0.03)), SMOKE)

    elif n == 7:  # Musk: rocket and two share coins
        _vgrad(cv, x, y, w, h, (14, 22, 48), (44, 62, 100))
        for fx, fy in _STARS:
            cv.px(X(fx), Y(fy), WHITE)
        cv.polygon([(X(0.42), Y(0.12)), (X(0.50), Y(0.02)), (X(0.58), Y(0.12))],
                   RED)  # nose
        cv.rect(X(0.42), Y(0.12), W(0.16), H(0.44), WHITE)  # body
        cv.rect(X(0.42), Y(0.30), W(0.16), H(0.04), NAVY)
        cv.polygon([(X(0.42), Y(0.56)), (X(0.34), Y(0.72)), (X(0.42), Y(0.64))],
                   RED)
        cv.polygon([(X(0.58), Y(0.56)), (X(0.66), Y(0.72)), (X(0.58), Y(0.64))],
                   RED)
        cv.polygon([(X(0.46), Y(0.56)), (X(0.50), Y(0.76)), (X(0.54), Y(0.56))],
                   ORANGE)  # flame
        for fx, fy in ((0.78, 0.68), (0.90, 0.82)):
            cv.circle(X(fx), Y(fy), max(4, W(0.07)), GOLD)
            cv.text(X(fx) - 3, Y(fy) - 3, "$", INK, 1)
        cv.text(X(0.04), Y(0.86), "2 SHARES", GOLD, 1)

    elif n == 8:  # Zelenskyy: pylon, lightning, dark city
        _vgrad(cv, x, y, w, h, (24, 26, 44), (52, 48, 70))
        for i, fx in enumerate((0.06, 0.20, 0.34, 0.62, 0.78, 0.90)):
            bh = (0.30 + (i % 3) * 0.10)
            cv.rect(X(fx), Y(0.86 - bh), W(0.10), H(bh), (12, 12, 18))
            if i % 2 == 0:
                cv.rect(X(fx + 0.02), Y(0.86 - bh + 0.05), W(0.02), H(0.04), YELLOW)
        cv.line(X(0.50), Y(0.90), X(0.46), Y(0.30), INK)  # pylon legs
        cv.line(X(0.50), Y(0.90), X(0.54), Y(0.30), INK)
        cv.line(X(0.42), Y(0.30), X(0.58), Y(0.30), INK)
        cv.line(X(0.44), Y(0.52), X(0.56), Y(0.52), INK)
        cv.polygon([(X(0.70), Y(0.06)), (X(0.78), Y(0.06)), (X(0.72), Y(0.26)),
                    (X(0.80), Y(0.26)), (X(0.66), Y(0.52)), (X(0.72), Y(0.28)),
                    (X(0.66), Y(0.28))], YELLOW)  # lightning

    elif n == 9:  # EU summit: round table with flags
        cv.rect(x, y, w, h, (226, 218, 200))
        cv.ellipse(X(0.50), Y(0.58), W(0.36), H(0.22), (120, 88, 56))  # table
        cv.ellipse(X(0.50), Y(0.54), W(0.36), H(0.20), (150, 112, 70))
        for fx, fy in ((0.14, 0.30), (0.30, 0.18), (0.50, 0.14), (0.70, 0.18),
                       (0.86, 0.30), (0.14, 0.78), (0.86, 0.78)):
            cv.circle(X(fx), Y(fy), max(3, W(0.045)), NAVY)
            cv.circle(X(fx), Y(fy), max(1, W(0.015)), YELLOW)
        cv.text(X(0.40), Y(0.50), "45bn", WHITE, 2)

    elif n == 10:  # Vietnam: containers, crane, ship
        _vgrad(cv, x, y, w, h, SKY, (226, 232, 238))
        cv.rect(x, Y(0.70), w, H(0.30), SEA)
        cv.rect(X(0.10), Y(0.58), W(0.80), H(0.12), (40, 40, 44))  # ship
        for i, col in enumerate((RED, NAVY, GREEN, GOLD, RED, NAVY)):
            cv.rect(X(0.12 + i * 0.13), Y(0.34 + (i % 2) * 0.10), W(0.12), H(0.10), col)
        cv.line(X(0.78), Y(0.10), X(0.78), Y(0.58), INK)  # crane leg
        cv.line(X(0.78), Y(0.10), X(0.95), Y(0.10), INK)
        cv.line(X(0.78), Y(0.10), X(0.60), Y(0.34), INK)
        cv.rect(X(0.82), Y(0.20), W(0.12), H(0.10), RED)  # 35% tag
        cv.text(X(0.83), Y(0.22), "35%", WHITE, 1)

    elif n == 11:  # BBC appeal: scales of justice
        cv.rect(x, y, w, h, (238, 232, 218))
        cv.rect(X(0.30), Y(0.14), W(0.40), H(0.16), RED)
        cv.text(X(0.38), Y(0.17), "BBC", WHITE, 2)
        cv.line(X(0.50), Y(0.36), X(0.50), Y(0.82), INK)
        cv.line(X(0.30), Y(0.40), X(0.70), Y(0.40), INK)
        cv.polygon([(X(0.22), Y(0.40)), (X(0.38), Y(0.40)), (X(0.30), Y(0.58))],
                   GOLD)
        cv.polygon([(X(0.62), Y(0.40)), (X(0.78), Y(0.40)), (X(0.70), Y(0.58))],
                   GOLD)
        cv.rect(X(0.40), Y(0.82), W(0.20), H(0.04), INK)

    elif n == 12:  # Black Friday: storefront, bags, SALE tag
        cv.rect(x, y, w, h, (250, 244, 232))
        cv.rect(X(0.10), Y(0.20), W(0.80), H(0.30), (120, 60, 60))
        for i in range(6):
            col = WHITE if i % 2 == 0 else RED
            cv.rect(X(0.10 + i * 0.135), Y(0.20), W(0.135), H(0.30), col)
        cv.rect(X(0.10), Y(0.50), W(0.80), H(0.34), (90, 70, 60))
        cv.rect(X(0.16), Y(0.56), W(0.20), H(0.20), SKY)
        cv.rect(X(0.64), Y(0.56), W(0.20), H(0.20), SKY)
        cv.rect(X(0.14), Y(0.62), W(0.14), H(0.22), RED)   # bag
        cv.rect(X(0.34), Y(0.66), W(0.14), H(0.18), GOLD)  # bag
        cv.rect(X(0.68), Y(0.62), W(0.14), H(0.22), NAVY)  # bag
        cv.rect(X(0.40), Y(0.06), W(0.22), H(0.12), YELLOW)
        cv.text(X(0.42), Y(0.08), "SALE", RED, 1)

    elif n == 13:  # Steelers: black helmet + football
        cv.rect(x, y, w, h, (238, 238, 240))
        cv.ellipse(X(0.42), Y(0.46), W(0.26), H(0.30), BLACK)
        cv.rect(X(0.16), Y(0.46), W(0.52), H(0.06), BLACK)
        cv.rect(X(0.38), Y(0.16), W(0.08), H(0.32), YELLOW)  # stripe
        cv.line(X(0.66), Y(0.52), X(0.82), Y(0.52), (120, 120, 126))
        cv.line(X(0.66), Y(0.62), X(0.82), Y(0.62), (120, 120, 126))
        cv.line(X(0.82), Y(0.52), X(0.82), Y(0.62), (120, 120, 126))
        cv.ellipse(X(0.80), Y(0.78), W(0.14), H(0.08), (120, 72, 36))  # ball
        cv.line(X(0.74), Y(0.78), X(0.86), Y(0.78), WHITE)

    else:
        cv.rect(x, y, w, h, PAPER)


# ---------------------------------------------------------------------------
# Dotted world map with numbered pins for stories 1-13.
# ---------------------------------------------------------------------------

_CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 72), (-80, 70), (-60, 62),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-95, 16),
     (-105, 20), (-115, 25), (-125, 40), (-130, 55), (-165, 60)],
    [(-80, 10), (-60, 8), (-50, 5), (-35, -5), (-40, -20), (-50, -30),
     (-60, -40), (-70, -50), (-73, -40), (-70, -20), (-75, -15), (-80, 0)],
    [(-10, 36), (-5, 44), (0, 50), (-5, 58), (5, 60), (15, 58), (20, 55),
     (25, 60), (30, 62), (35, 60), (30, 55), (28, 45), (20, 42), (15, 38),
     (10, 37), (0, 38)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (45, 11), (50, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (9, -2), (9, 4), (-8, 4), (-15, 10)],
    [(35, 60), (50, 70), (70, 72), (90, 75), (110, 75), (130, 72), (150, 70),
     (160, 62), (160, 55), (140, 45), (135, 40), (127, 35), (120, 30),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15),
     (75, 8), (70, 25), (60, 25), (50, 28), (45, 30), (40, 35), (35, 40),
     (30, 45), (25, 50), (30, 55)],
    [(113, -22), (120, -15), (130, -12), (135, -12), (142, -11), (146, -19),
     (150, -22), (153, -27), (150, -37), (140, -38), (135, -35), (130, -32),
     (124, -33), (115, -35), (113, -26)],
]

# City lon/lat plus a nudge (dx, dy) for the numbered badge so clustered
# European and US East Coast pins stay legible.
_PINS = [
    (1, 48.0, 29.0, 8, -8), (2, 34.5, 31.5, -10, 6), (3, 6.0, 46.0, 14, 8),
    (4, 0.0, 51.5, -16, -10), (5, 2.3, 48.8, -6, 12), (6, 1.4, 38.9, 6, 14),
    (7, -77.0, 38.9, 0, -12), (8, 30.5, 50.4, 12, -8), (9, 4.4, 50.8, 16, -4),
    (10, 105.8, 21.0, 0, 0), (11, -84.4, 33.7, -14, 10),
    (12, -74.0, 40.7, 14, -12), (13, -80.0, 40.4, -14, 2),
]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    cv.outline(x, y, w, h, LINE, 1)
    land = (74, 104, 144)
    for gy in range(2, h - 2, 5):
        for gx in range(2, w - 2, 5):
            lon = gx / w * 360 - 180
            lat = 75 - gy / h * 135
            for poly in _CONTINENTS:
                if cv.point_in_polygon(lon, lat, poly):
                    cv.rect(x + gx, y + gy, 2, 2, land)
                    break
    for num, lon, lat, dx, dy in _PINS:
        px = x + int((lon + 180) / 360 * w)
        py = y + int((75 - lat) / 135 * h)
        bx, by = px + dx, py + dy
        cv.line(px, py, bx, by, RED)
        cv.px(px, py, RED)
        r = 7 if num >= 10 else 6
        cv.circle(bx, by, r, RED)
        cv.circle(bx, by, r, RED, filled=False)
        label = str(num)
        cv.text(bx - text_width(label, 1) // 2, by - 3, label, WHITE, 1)


# ---------------------------------------------------------------------------
# Page layout
# ---------------------------------------------------------------------------

W = H = 1024


def build_page():
    cv = Canvas(W, H, CREAM)

    # Masthead
    cv.rect(0, 0, W, 40, NAVY)
    cv.text(16, 10, "THE WORLD IN ONE DAY", WHITE, 3)
    right = "36 STORIES · 9 REGIONS · ALL DATED"
    cv.text(W - 16 - text_width(right, 1), 16, right, (200, 208, 224), 1)

    # Giant date header
    cv.text(16, 48, "Friday 27 November 2026", NAVY, 6)

    # Red subline: the three leads. At scale 2 each glyph is 14 px tall,
    # so the two lines sit 16 px apart, leaving a clear gap between them
    # and keeping the second line clear of the stat strip below.
    cv.text(16, 93, "KUWAIT: 2 ITALIANS KILLED IN DRONE STRIKE  ·  "
                     "GAZA: HAMAS WEIGHS ITS ANSWER", RED, 2)
    cv.text(16, 109, "GENEVA: CHESS LEVEL AT 1.5-1.5 AFTER A 60-MOVE DRAW", RED, 2)

    # Red stat strip
    cv.rect(0, 124, W, 42, RED)
    cell = W // 6
    for i, (num, label) in enumerate(STATS):
        cx = i * cell + cell // 2
        cv.text_centred(cx, 129, num, WHITE, 3)
        cv.text_centred(cx, 153, label, (255, 220, 220), 1)

    # Region count bar (two lines). Same 16 px step as the red subline so
    # the rows breathe; the hairline and weather strip below shift down
    # to match, leaving the lead scenes untouched.
    cv.text_centred(W // 2, 170,
                    "NORTH AMERICA 7 · EUROPE 11 · MIDDLE EAST 4 · "
                    "NORTH AFRICA 1 · SUB-SAHARAN AFRICA 2", NAVY, 2)
    cv.text_centred(W // 2, 186,
                    "SOUTH ASIA 5 · EAST ASIA 3 · SOUTH-EAST ASIA 2 · "
                    "OCEANIA 1", NAVY, 2)
    cv.hline(0, 202, W, LINE)

    # Weather strip
    cv.text_centred(W // 2, 207, WEATHER, INK, 1)
    cv.hline(0, 214, W, LINE)

    # Three lead scenes
    lead_x = [8, 352, 696]
    for i, n in enumerate((1, 2, 3)):
        _, city, headline, source, _ = STORIES[n - 1]
        lx = lead_x[i]
        cv.rect(lx - 2, 214, 324, 172, PAPER)
        cv.outline(lx - 2, 214, 324, 172, LINE, 1)
        scene(cv, n, lx, 216, 320, 118)
        lines = wrap_text(headline, 320, 2)
        yy = 336
        for line in lines[:3]:
            cv.text(lx, yy, line, INK, 2)
            yy += 14
        cv.text(lx, 377, "%d · %s · %s" % (n, city.upper(), source.upper()),
                GREY, 1)

    # Ten illustrated cards, two rows of five
    for row in range(2):
        for col in range(5):
            n = 4 + row * 5 + col
            _, city, headline, source, _ = STORIES[n - 1]
            cx0 = 8 + col * 203
            cy0 = 388 + row * 128
            cv.rect(cx0, cy0, 195, 126, PAPER)
            cv.outline(cx0, cy0, 195, 126, LINE, 1)
            scene(cv, n, cx0 + 2, cy0 + 2, 191, 76)
            lines = wrap_text(headline, 191, 1)
            yy = cy0 + 82
            for line in lines[:3]:
                cv.text(cx0 + 4, yy, line, INK, 1)
                yy += 8
            cv.text(cx0 + 4, cy0 + 112, "%d · %s" % (n, city.upper()), RED, 1)

    # Map (left) and brief list (right)
    cv.text(8, 646, "THE WORLD · PINS 1-13 MARK THE LEAD STORIES AND CARDS",
            NAVY, 1)
    draw_map(cv, 8, 658, 460, 132)
    cv.rect(8, 800, 460, 136, PAPER)
    cv.outline(8, 800, 460, 136, RED, 2)
    cv.text(18, 808, "DATE CHECK - NOT 27 NOVEMBER", RED, 2)
    for i, line in enumerate(DATE_CHECK_LINES):
        cv.text(18, 826 + i * 11, line, INK, 1)

    for col in range(2):
        bx = 476 if col == 0 else 746
        bw = 262 if col == 0 else 270
        nums = range(14, 26) if col == 0 else range(26, 37)
        yy = 646
        for n in nums:
            _, city, headline, source, _ = STORIES[n - 1]
            lines = wrap_text("%d. %s" % (n, headline), bw, 1)
            ly = yy
            for line in lines[:2]:
                cv.text(bx, ly, line, INK, 1)
                ly += 8
            cv.text(bx, yy + 16, "%s · %s" % (city.upper(), source.upper()),
                    GREY, 1)
            yy += 24

    # Footer
    cv.hline(0, 938, W, LINE)
    cv.text_centred(W // 2, 948,
                    "SOURCES: REUTERS · AP · BBC · GUARDIAN · CHESS.COM · MPA · "
                    "UNODC · LIVE LAW · BAR & BENCH · HONG KONG OBSERVATORY",
                    GREY, 1)
    cv.text_centred(W // 2, 962,
                    "WEATHER: HONG KONG OBSERVATORY WORLD WEATHER BULLETIN, "
                    "UPDATED 22:00 HKT 26 NOV 2026. ALL 36 STORIES VERIFIED AS "
                    "27 NOVEMBER 2026 NEWS.", GREY, 1)
    cv.text_centred(W // 2, 976,
                    "BUILT WITH PYTHON STANDARD LIBRARY ONLY · NO NETWORK · "
                    "DETERMINISTIC · ONE IMAGE, ONE DAY.", GREY, 1)
    cv.text_centred(W // 2, 994, "THE WORLD IN ONE DAY - FRIDAY 27 NOVEMBER 2026",
                    NAVY, 2)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    cv = build_page()
    data = png_bytes(cv)
    validate_png(data)
    if len(data) > 1024 * 1024:
        raise SystemExit("entry.png is %d bytes, over the 1 MiB limit"
                         % len(data))
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    import hashlib
    print("WROTE %s %d bytes sha256=%s"
          % (path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
