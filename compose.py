#!/usr/bin/env python3
"""Build-time drawer for The World in One Picture - 3 December 2026.

Run this locally (with Pillow installed) to regenerate entry.png:

    python3 compose.py

It draws the newspaper front page - masthead, four illustrated story
panels and a ticker - and writes entry.png next to this file
(1024x1024 PNG, under 1 MiB). Pure PIL drawing: every illustration
is shapes drawn in code, every word is PIL text, so nothing can
garble and no photo is needed. Deterministic: no clock, no
randomness, no network, no timestamps in the output. Run it twice
and the bytes are identical.

The grade-time entry point is main.py, which only copies the shipped
entry.png to $MAKEFUN_OUTPUT_DIR. That split exists because the
grader's pinned Python image ships no Pillow: a program that draws
with PIL cannot run there, but a program that copies a pre-built
image can. Keep the two roles separate - draw here, copy there.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "entry.png")

PAGE_W, PAGE_H = 1024, 1024
MAST_H = 96
STRIP_H = 30
GRID_Y = MAST_H + STRIP_H
CELL_W, CELL_H = 512, 398
ART_H = 208
TICK_Y = GRID_Y + 2 * CELL_H
TICK_H = PAGE_H - TICK_Y

NAVY = (13, 27, 48)
NAVY2 = (24, 48, 84)
GOLD = (233, 181, 76)
RED = (178, 34, 34)
BRIGHT_RED = (214, 48, 49)
PAPER = (247, 244, 238)
WHITE = (255, 255, 255)
INK = (22, 22, 24)
GREY = (88, 88, 94)
SKY = (38, 58, 96)
ORANGE = (242, 140, 40)
YELLOW = (250, 204, 72)
LIGHT_BLUE = (158, 196, 224)
GREEN = (46, 125, 70)
DARK_GREEN = (28, 92, 54)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
PLAIN = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def load(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, start, width, floor=12):
    """Largest font size at which text fits width."""
    size = start
    while size > floor:
        fnt = load(path, size)
        if draw.textlength(text, font=fnt) <= width:
            return fnt
        size -= 1
    return load(path, floor)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def burst(draw, cx, cy, r_outer, r_inner, points, color):
    """Star-burst polygon: alternating outer/inner radius points."""
    import math

    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=color)


# ------------------------------------------------------------------ art
def art_strikes(draw, x, y, w, h):
    """Night sky over a city skyline, explosions and missile trails."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.rectangle([x, y + h - 26, x + w, y + h], fill=(16, 24, 44))
    # Distant skyline, then nearer blocks with lit windows.
    for bx, bw, bh in ((8, 60, 62), (84, 44, 88), (146, 70, 54),
                       (232, 52, 96), (300, 66, 70), (382, 56, 84),
                       (452, 34, 60)):
        draw.rectangle([x + bx, y + h - 26 - bh, x + bx + bw, y + h - 26],
                       fill=(10, 16, 32))
        for wx in range(bx + 8, bx + bw - 6, 14):
            for wy in range(h - 26 - bh + 10, h - 34, 16):
                if (wx * 7 + wy * 3) % 5 == 0:
                    draw.rectangle([x + wx, y + wy, x + wx + 5, y + wy + 6],
                                   fill=YELLOW)
    # Two explosions above the skyline.
    burst(draw, x + 150, y + 52, 34, 14, 9, ORANGE)
    burst(draw, x + 150, y + 52, 20, 8, 9, YELLOW)
    burst(draw, x + 330, y + 78, 26, 11, 8, ORANGE)
    burst(draw, x + 330, y + 78, 15, 6, 8, YELLOW)
    # Missile trails arcing down to the bursts.
    draw.line([x + 60, y + 8, x + 138, y + 44], fill=WHITE, width=3)
    draw.line([x + 420, y + 18, x + 344, y + 70], fill=WHITE, width=3)
    draw.ellipse([x + 52, y + 2, x + 64, y + 14], fill=WHITE)
    draw.ellipse([x + 414, y + 12, x + 426, y + 24], fill=WHITE)
    # Smoke.
    for sx, sy, sr in ((120, 96, 16), (142, 104, 12), (306, 116, 14)):
        draw.ellipse([x + sx - sr, y + sy - sr, x + sx + sr, y + sy + sr],
                     fill=(120, 120, 128))


def art_beijing(draw, x, y, w, h):
    """Great Hall facade: red wall, golden roof, columns, red carpet,
    and the flags of China and North Korea on poles."""
    draw.rectangle([x, y, x + w, y + h], fill=(196, 30, 30))
    # Golden roof, two tiers so it reads as a roof, not a beam.
    draw.polygon([(x + 20, y + 56), (x + w - 20, y + 56),
                  (x + w - 60, y + 30), (x + 60, y + 30)], fill=GOLD)
    draw.rectangle([x + 60, y + 30, x + w - 60, y + 40], fill=(176, 132, 40))
    draw.polygon([(x + 120, y + 30), (x + w - 120, y + 30),
                  (x + w - 160, y + 12), (x + 160, y + 12)], fill=GOLD)
    # Columns.
    for cx in range(60, w - 40, 74):
        draw.rectangle([x + cx, y + 56, x + cx + 26, y + h - 44],
                       fill=(244, 238, 222))
        draw.rectangle([x + cx - 4, y + 52, x + cx + 30, y + 60],
                       fill=(244, 238, 222))
    # Red carpet.
    draw.polygon([(x + w // 2 - 46, y + h - 44), (x + w // 2 + 46, y + h - 44),
                  (x + w // 2 + 78, y + h), (x + w // 2 - 78, y + h)],
                 fill=(150, 16, 16))
    # Flag poles at the sides.
    for fx in (x + 18, x + w - 30):
        draw.line([fx, y + 26, fx, y + 96], fill=(220, 220, 220), width=3)
    # China flag: red with five small gold stars.
    draw.rectangle([x + 21, y + 26, x + 83, y + 58], fill=(222, 41, 16))
    for sx, sy in ((30, 33), (44, 30), (52, 38), (44, 46), (32, 44)):
        draw.ellipse([x + sx, y + sy, x + sx + 6, y + sy + 6], fill=GOLD)
    # North Korea flag: blue-white-red-white-blue bands, simplified.
    draw.rectangle([x + w - 83, y + 26, x + w - 21, y + 58], fill=(200, 30, 40))
    draw.rectangle([x + w - 83, y + 26, x + w - 21, y + 34], fill=(20, 60, 160))
    draw.rectangle([x + w - 83, y + 50, x + w - 21, y + 58], fill=(20, 60, 160))
    draw.ellipse([x + w - 58, y + 36, x + w - 42, y + 50], fill=WHITE)


def art_capitol(draw, x, y, w, h):
    """US Capitol dome in white over a pale sky, with a stack of
    files and a red seal at the foot of the steps."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    draw.ellipse([x + w - 86, y + 14, x + w - 34, y + 66], fill=(250, 224, 130))
    # Dome.
    draw.pieslice([x + w // 2 - 74, y + 34, x + w // 2 + 74, y + 150],
                  180, 360, fill=WHITE)
    draw.rectangle([x + w // 2 - 8, y + 22, x + w // 2 + 8, y + 40],
                   fill=WHITE)
    draw.ellipse([x + w // 2 - 5, y + 14, x + w // 2 + 5, y + 24],
                 fill=WHITE)
    # Drum and wings.
    draw.rectangle([x + w // 2 - 74, y + 92, x + w // 2 + 74, y + 132],
                   fill=WHITE)
    draw.rectangle([x + 46, y + 108, x + w // 2 - 74, y + 150], fill=WHITE)
    draw.rectangle([x + w // 2 + 74, y + 108, x + w - 46, y + 150],
                   fill=WHITE)
    for cx in range(56, w - 40, 30):
        draw.line([x + cx, y + 112, x + cx, y + 146], fill=GREY, width=2)
    # Steps.
    for i, sw in enumerate((360, 400, 440)):
        draw.rectangle([x + (w - sw) // 2, y + 150 + i * 8,
                        x + (w + sw) // 2, y + 158 + i * 8],
                       fill=(190, 196, 204))
    # Stack of files at the foot of the steps, with a red seal on top.
    for i in range(3):
        draw.rectangle([x + w - 168, y + h - 46 + i * 9,
                        x + w - 48, y + h - 37 + i * 9],
                       fill=WHITE, outline=GREY)
        draw.line([x + w - 160, y + h - 41 + i * 9,
                   x + w - 78, y + h - 41 + i * 9], fill=GREY, width=2)
    draw.ellipse([x + w - 176, y + h - 62, x + w - 140, y + h - 26],
                 outline=RED, width=4)
    draw.ellipse([x + w - 164, y + h - 50, x + w - 152, y + h - 38],
                 fill=RED)


def art_climate(draw, x, y, w, h):
    """A warming Earth under a blazing sun, beside a thermometer
    whose red mercury has blown past the top mark."""
    draw.rectangle([x, y, x + w, y + h], fill=(252, 226, 178))
    # Sun, top left, with rays.
    sun_cx, sun_cy, sun_r = x + 74, y + 58, 30
    for k in range(8):
        import math
        a = math.pi * k / 4
        draw.line([sun_cx + (sun_r + 4) * math.cos(a),
                   sun_cy + (sun_r + 4) * math.sin(a),
                   sun_cx + (sun_r + 16) * math.cos(a),
                   sun_cy + (sun_r + 16) * math.sin(a)],
                  fill=ORANGE, width=4)
    draw.ellipse([sun_cx - sun_r, sun_cy - sun_r,
                  sun_cx + sun_r, sun_cy + sun_r], fill=YELLOW)
    # Earth, centre.
    ex, ey, er = x + w // 2 - 30, y + h // 2 + 8, 74
    draw.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(52, 120, 200))
    draw.ellipse([ex - 52, ey - 44, ex - 2, ey - 6], fill=GREEN)
    draw.ellipse([ex + 6, ey + 2, ex + 52, ey + 46], fill=GREEN)
    draw.ellipse([ex - 30, ey + 26, ex + 10, ey + 58], fill=DARK_GREEN)
    # Heat waves rising off the Earth.
    for wx in (ex - 70, ex - 20, ex + 30, ex + 80):
        draw.arc([wx, ey - er - 34, wx + 26, ey - er - 6], 200, 340,
                 fill=BRIGHT_RED, width=4)
    # Thermometer, right.
    tx = x + w - 92
    draw.rounded_rectangle([tx, y + 22, tx + 34, y + h - 52], radius=17,
                           fill=WHITE, outline=INK, width=2)
    draw.rectangle([tx + 8, y + 40, tx + 26, y + h - 66], fill=(226, 226, 226))
    draw.rectangle([tx + 8, y + 40, tx + 26, y + 62], fill=BRIGHT_RED)
    draw.ellipse([tx - 6, y + h - 72, tx + 40, y + h - 26], fill=BRIGHT_RED)
    draw.ellipse([tx - 6, y + h - 72, tx + 40, y + h - 26],
                 outline=INK, width=2)
    # Tick marks, the top one long and red.
    for i, ty in enumerate(range(y + 40, y + h - 60, 18)):
        ln = 22 if i == 0 else 12
        col = BRIGHT_RED if i == 0 else INK
        draw.line([tx + 34, ty, tx + 34 + ln, ty], fill=col, width=3)


# ------------------------------------------------------------------ page
STORIES = [
    {
        "cell": (0, 0), "art": art_strikes,
        "kicker": "WAR  \u2022  UKRAINE",
        "head": "RUSSIAN STRIKES KILL 24 ACROSS UKRAINE",
        "body": "Missiles hit Kyiv and Kharkiv; the German embassy was "
                "damaged. NATO allies split over shooting down missiles.",
    },
    {
        "cell": (1, 0), "art": art_beijing,
        "kicker": "DIPLOMACY  \u2022  BEIJING",
        "head": "KIM GETS RED CARPET IN BEIJING",
        "body": "Kim Jong Un's first state visit to China: a 21-gun salute, "
                "talks with Xi, and a pact to defend sovereignty together.",
    },
    {
        "cell": (0, 1), "art": art_capitol,
        "kicker": "USA  \u2022  CONGRESS",
        "head": "CONGRESS PASSES EPSTEIN FILES BILL",
        "body": "House 419-4, Senate unanimous: survivors and states can sue "
                "for withheld files. The bill now goes to Trump.",
    },
    {
        "cell": (1, 1), "art": art_climate,
        "kicker": "CLIMATE  \u2022  RECORD HEAT",
        "head": "WORLD PASSES 2\u00b0C FOR FIRST TIME",
        "body": "November ran 2.05\u00b0C above pre-industrial levels \u2014 the "
                "hottest month anomaly on record, Copernicus data show.",
    },
]

TICKER = (
    "ALSO TODAY:  Warren Buffett dies at 96  \u2022  Hong Kong fire toll "
    "reaches 159  \u2022  Nvidia chief grilled over China chips  \u2022  "
    "LNG carrier hit in Hormuz  \u2022  US halts immigration for 19 nations"
)


def draw_panel(page, draw, story):
    col, row = story["cell"]
    x = col * CELL_W
    y = GRID_Y + row * CELL_H
    draw.rectangle([x, y, x + CELL_W - 1, y + CELL_H - 1], fill=WHITE)
    draw.rectangle([x, y, x + CELL_W - 1, y], fill=INK)
    draw.rectangle([x, y, x, y + CELL_H - 1], fill=INK)
    # Illustration.
    ax, ay = x + 12, y + 10
    story["art"](draw, ax, ay, CELL_W - 24, ART_H)
    draw.rectangle([ax, ay, ax + CELL_W - 24, ay + ART_H], outline=INK)
    text_x = x + 16
    text_w = CELL_W - 32
    draw.text((text_x, y + ART_H + 18), story["kicker"],
              font=load(BOLD, 19), fill=RED)
    head_f = fit(draw, story["head"], BOLD, 27, text_w)
    head_y = y + ART_H + 44
    for line in wrap(draw, story["head"], head_f, text_w)[:2]:
        draw.text((text_x, head_y), line, font=head_f, fill=INK)
        head_y += 32
    body_f = load(PLAIN, 18)
    body_y = head_y + 4
    for line in wrap(draw, story["body"], body_f, text_w)[:3]:
        draw.text((text_x, body_y), line, font=body_f, fill=GREY)
        body_y += 23


def build():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    draw.rectangle([0, 0, PAGE_W, MAST_H], fill=NAVY)
    draw.text((PAGE_W // 2, 8), "THE WORLD IN ONE PICTURE",
              font=load(BOLD, 46), fill=WHITE, anchor="ma")
    draw.text((PAGE_W // 2, 60), "THURSDAY 3 DECEMBER 2026",
              font=load(BOLD, 25), fill=GOLD, anchor="ma")

    draw.rectangle([0, MAST_H, PAGE_W, GRID_Y], fill=RED)
    draw.text((PAGE_W // 2, MAST_H + 4),
              "FOUR STORIES THAT DEFINED THE DAY",
              font=load(BOLD, 19), fill=WHITE, anchor="ma")

    for story in STORIES:
        draw_panel(page, draw, story)

    draw.rectangle([0, TICK_Y, PAGE_W, PAGE_H], fill=NAVY)
    tick_f = fit(draw, TICKER, BOLD, 19, PAGE_W - 32)
    lines = wrap(draw, TICKER, tick_f, PAGE_W - 32)
    line_y = TICK_Y + 12
    for line in lines[:3]:
        draw.text((16, line_y), line, font=tick_f, fill=WHITE)
        line_y += 28

    return page


def main():
    build().save(TARGET, "PNG")
    size = os.path.getsize(TARGET)
    digest = hashlib.sha256(open(TARGET, "rb").read()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (TARGET, size, digest))
    assert size < 1024 * 1024, "entry.png over the 1 MiB limit"
    return 0


if __name__ == "__main__":
    sys.exit(main())
