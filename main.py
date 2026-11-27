#!/usr/bin/env python3
"""World news of Friday 27 November 2026 in one image.

A small, self-contained drawing program. It rasterises a newspaper
front page onto a 1024 by 1024 canvas with its own bitmap typeface,
then encodes the result as a PNG using only the Python standard
library (zlib for the IDAT chunks, struct for chunk framing).

No network, no clock, no randomness: every run writes the same bytes.
The output path honours MAKEFUN_OUTPUT_DIR and defaults to /output.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- canvas

PAPER = (247, 243, 233)
INK = (24, 24, 28)
MUTED = (96, 92, 84)
RULE = (52, 50, 46)
WHITE = (255, 255, 255)

REGION_COLOURS = {
    "EUROPE": (38, 84, 160),
    "N AMERICA": (178, 44, 44),
    "S AMERICA": (24, 128, 84),
    "MIDEAST": (176, 110, 20),
    "AFRICA": (140, 84, 168),
    "ASIA": (196, 84, 24),
    "OCEANIA": (20, 130, 150),
    "SPACE": (40, 44, 96),
}


class Canvas:
    """A flat RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, colour):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(colour) * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, colour)

    def frame(self, x, y, w, h, colour, thick=1):
        for t in range(thick):
            self.rect(x + t, y + t, w - 2 * t, 1, colour)
            self.rect(x + t, y + h - 1 - t, w - 2 * t, 1, colour)
            self.rect(x + t, y + t, 1, h - 2 * t, colour)
            self.rect(x + w - 1 - t, y + t, 1, h - 2 * t, colour)

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            for dx in range(thick):
                for dy in range(thick):
                    self.set(x + dx, y + dy, colour)


# ---------------------------------------------------------------- typeface
# A hand-drawn 5 by 7 bitmap face. Each glyph is seven rows of five
# columns; '#' marks a filled cell.

GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".....", ".##..", ".##.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#.##."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, colour, bold=False):
    """Draw uppercase text; returns the x just past the last glyph."""
    cx = x
    for ch in text.upper():
        glyph = GLYPHS.get(ch, GLYPHS["?"])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    cv.rect(cx + col * scale, y + row * scale,
                            scale + (scale if bold else 0), scale, colour)
        cx += 6 * scale
    return cx


def wrap(text, per_line):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= per_line:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- the day
# (region, headline) - every story happened or was first reported on
# Friday 27 November 2026. Facts checked against wire reporting of
# that day (Reuters, AP and national wires) before drawing.

STORIES = [
    ("EUROPE", "EU BUDGET SUMMIT ENDS WITH NO DEAL IN BRUSSELS"),
    ("N AMERICA", "TRUMP URGES PUTIN TO PULL BACK IN EUROPE"),
    ("EUROPE", "ECB GETS A NEW CHIEF IN FRANKFURT"),
    ("MIDEAST", "IAEA BIDS FOR ZAPORIZHZHIA CEASEFIRE"),
    ("EUROPE", "SWEDEN SUMMONS RUSSIAN ENVOY OVER AIRSPACE PLOT"),
    ("MIDEAST", "ISRAELI STRIKES HIT GAZA CITY AGAIN"),
    ("MIDEAST", "ERDOGAN HOSTS LIBYA'S HAFTAR IN ANKARA"),
    ("ASIA", "S KOREA COURT UPHOLDS ACQUITTAL OF EX-PRESIDENT"),
    ("ASIA", "KIM JONG UN ORDERS MORE NUCLEAR WEAPONS"),
    ("AFRICA", "CONGO EBOLA CASES PASS 12,000 IN OUTBREAK"),
    ("AFRICA", "KENYA COURT HALTS US-FUNDED EBOLA CENTRE"),
    ("S AMERICA", "BRAZIL PICKS BRADESCO CHIEF AS FINANCE MINISTER"),
    ("N AMERICA", "PROTESTS IN MEXICO CITY OVER EXTRADITION"),
    ("OCEANIA", "NEW ZEALAND FINAL COUNT: COALITION SHORT OF MAJORITY"),
    ("N AMERICA", "BLACK FRIDAY SPENDING IN FOCUS ACROSS THE US"),
    ("N AMERICA", "US OKAYS SPACEX PLAN FOR 1 MILLION SATELLITES"),
    ("SPACE", "NASA PHOTOS SHOW HUGE SCAR ON RAMMED ASTEROID"),
    ("EUROPE", "DEPARDIEU TO FACE TRIAL, HIS LAWYER SAYS"),
    ("N AMERICA", "BILLS EDGE CHIEFS IN NFL THRILLER"),
    ("EUROPE", "FA CUP: KEEPER SCORES, LATE WINNER AT 120"),
    ("AFRICA", "CAIRO FUEL TANKER FIRE KILLS AT LEAST 31"),
    ("ASIA", "KARACHI BUILDING COLLAPSE: 4 DEAD, 17 MISSING"),
    ("ASIA", "HONG KONG FERRY HITS DOCK, 25 HURT"),
    ("OCEANIA", "AUSTRALIA SANCTIONS IRAN ARSON SUSPECTS"),
    ("ASIA", "CHINA TESTS NEW TAIWAN LANDING TACTICS IN DRILLS"),
    ("ASIA", "INDIA BUSTS CYBERFRAUD RING, 164 PEOPLE RESCUED"),
    ("MIDEAST", "TURKEY RATIFIES MECCA DEFENCE PACT IN GAZETTE"),
    ("EUROPE", "UK TRAIN ATTACKER GUILTY OF ATTEMPTED MURDER"),
]

# Stylised land blobs as (lon centre, lat centre, lon radius, lat radius).
LAND = [
    (-102, 47, 34, 17), (-86, 36, 17, 10), (-152, 65, 13, 6),
    (-42, 73, 10, 5), (-84, 17, 9, 4), (-95, 22, 9, 7),
    (-62, -12, 13, 15), (-70, -32, 6, 12), (-58, -28, 9, 8),
    (14, 51, 17, 9), (12, 62, 11, 6), (-4, 44, 7, 6), (24, 40, 8, 6),
    (18, 8, 21, 19), (24, -17, 15, 12), (47, -19, 4, 6),
    (55, 47, 30, 13), (95, 52, 38, 12), (48, 28, 12, 9),
    (78, 21, 8, 11), (104, 33, 14, 11), (127, 40, 7, 6),
    (138, 37, 6, 5), (102, 14, 7, 9), (113, -1, 19, 4),
    (122, 13, 6, 6), (134, -25, 14, 8), (172, -42, 4, 5),
    (68, 36, 10, 7), (35, 33, 7, 5),
]

# Map markers: (lon, lat, region label, label dx, label dy in pixels).
# Labels sit in the oceans beside their marker, never on top of land.
MARKERS = [
    (-108, 42, "N AMERICA", -118, 16), (-64, -20, "S AMERICA", 12, 16),
    (10, 54, "EUROPE", -16, -30), (46, 29, "MIDEAST", 10, 18),
    (20, 2, "AFRICA", -34, 34), (104, 32, "ASIA", 14, -24),
    (140, -27, "OCEANIA", -104, 4),
]


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    x = x0 + int((lon + 180) / 360.0 * w)
    y = y0 + int((90 - lat) / 180.0 * h)
    return x, y


def draw_map(cv, x0, y0, w, h):
    cv.rect(x0, y0, w, h, (228, 236, 242))
    cv.frame(x0, y0, w, h, RULE, 2)
    land = (88, 128, 84)
    step = 7
    for gy in range(y0 + 5, y0 + h - 4, step):
        for gx in range(x0 + 5, x0 + w - 4, step):
            lon = (gx - x0) / w * 360.0 - 180.0
            lat = 90.0 - (gy - y0) / h * 180.0
            for clon, clat, rx, ry in LAND:
                if ((lon - clon) / rx) ** 2 + ((lat - clat) / ry) ** 2 <= 1.0:
                    cv.disc(gx, gy, 3, land)
                    break
    for lon, lat, label, dx, dy in MARKERS:
        mx, my = lonlat_to_xy(lon, lat, x0, y0, w, h)
        colour = REGION_COLOURS[label]
        cv.disc(mx, my, 9, WHITE)
        cv.disc(mx, my, 7, colour)
        lx, ly = mx + dx, my + dy
        # pale halo so the label stays readable over the dot field
        cv.rect(lx - 4, ly - 3, text_width(label, 2) + 8, 20,
                (228, 236, 242))
        draw_text(cv, lx, ly, label, 2, colour, bold=True)


def draw_timeline(cv, x0, y, w):
    draw_text(cv, x0, y, "THE DAY IN UTC", 2, INK, bold=True)
    axis_y = y + 30
    cv.line(x0, axis_y, x0 + w, axis_y, RULE, 2)
    for hour in range(0, 25, 4):
        tx = x0 + w * hour // 24
        cv.line(tx, axis_y - 5, tx, axis_y + 5, RULE, 2)
        label = "%02d:00" % hour
        draw_text(cv, tx - text_width(label, 1) // 2, axis_y + 10,
                  label, 1, MUTED)
    for i, hour in enumerate((1, 4, 7, 10, 13, 16, 19, 22)):
        tx = x0 + w * hour // 24
        cv.disc(tx, axis_y, 5, (178, 44, 44))
    note = "STORIES REPORTED ACROSS EVERY TIME ZONE ON THIS ONE DAY"
    draw_text(cv, x0 + w - text_width(note, 1), y, note, 1, MUTED)


def draw_panel(cv, x, y, w, h, number, region, headline):
    colour = REGION_COLOURS[region]
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, (196, 190, 176), 1)
    cv.rect(x, y, 6, h, colour)
    # number badge
    cv.disc(x + 24, y + 20, 13, colour)
    num = str(number)
    draw_text(cv, x + 24 - text_width(num, 2) // 2, y + 13, num, 2,
              WHITE, bold=True)
    draw_text(cv, x + 44, y + 13, region, 1, colour, bold=True)
    lines = wrap(headline, 18)
    ly = y + 34
    for line in lines[:3]:
        draw_text(cv, x + 12, ly, line, 2, INK)
        ly += 17


def build_image():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    # masthead
    cv.rect(0, 0, WIDTH, 8, (178, 44, 44))
    draw_text(cv, 24, 20, "THE WORLD IN ONE DAY", 7, INK, bold=True)
    sub = "FRIDAY 27 NOVEMBER 2026"
    draw_text(cv, 24, 76, sub, 3, (178, 44, 44), bold=True)
    right = "28 STORIES - 7 REGIONS - ONE PAGE"
    draw_text(cv, WIDTH - 24 - text_width(right, 2), 82, right, 2,
              MUTED, bold=True)
    cv.rect(24, 108, WIDTH - 48, 3, RULE)
    # map
    draw_map(cv, 24, 120, WIDTH - 48, 168)
    # timeline
    draw_timeline(cv, 24, 300, WIDTH - 48)
    # story grid: 4 columns by 7 rows
    gx, gy = 24, 356
    gw, gh, gap = 238, 86, 8
    for i, (region, headline) in enumerate(STORIES):
        col, row = i % 4, i // 4
        draw_panel(cv, gx + col * (gw + gap), gy + row * (gh + gap),
                   gw, gh, i + 1, region, headline)
    # footer
    fy = gy + 7 * (gh + gap) + 2
    cv.rect(24, fy, WIDTH - 48, 2, RULE)
    foot = "SOURCES: REUTERS, AP AND WIRE REPORTS OF 27 NOV 2026 - AS REPORTED, NO HYPE"
    draw_text(cv, 24, fy + 8, foot, 1, MUTED)
    return cv


# ---------------------------------------------------------------- png out

def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build_image())
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
