#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news front page.

Deterministic: fixed layout, fixed strings, no network, no clock, no
randomness. Every text block is measured before it is painted; if a
block does not fit its box the script fails loudly instead of clipping.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1024
CANVAS_H = 1024
MARGIN = 30
INNER = CANVAS_W - 2 * MARGIN  # 964

PAPER = (245, 243, 236)
INK = (26, 36, 51)
RED = (176, 32, 32)
SLATE = (61, 74, 92)
RULE = (26, 36, 51)
TILE_BG = (232, 229, 218)
CARD_LINE = (190, 186, 172)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FONT_PLAIN = os.path.join(FONT_DIR, "DejaVuSans.ttf")
FONT_STRONG = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(size, strong=False):
    return ImageFont.truetype(FONT_STRONG if strong else FONT_PLAIN, size)


def fit_lines(canvas, text, fnt, width, limit):
    """Wrap text to the given pixel width; fail if it needs more lines."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if canvas.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if not current:
                raise AssertionError("single word wider than box: %r" % word)
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > limit:
        raise AssertionError(
            "text needs %d lines, box allows %d: %r" % (len(lines), limit, text)
        )
    return lines


def paint_lines(canvas, x, y, lines, fnt, colour, leading):
    for line in lines:
        canvas.text((x, y), line, font=fnt, fill=colour)
        y += leading
    return y


def paint_block(canvas, x, y, text, fnt, colour, width, limit, leading):
    lines = fit_lines(canvas, text, fnt, width, limit)
    return paint_lines(canvas, x, y, lines, fnt, colour, leading)


def hrule(canvas, x, y, width, thick=2):
    canvas.line([(x, y), (x + width, y)], fill=RULE, width=thick)


# ---------------------------------------------------------------- content

MASTHEAD = "THE WORLD IN ONE DAY"
DATE_LINE = "Saturday, 28 November 2026"
SUBHEAD = "36 Stories  |  10 Regions  |  14 Fields"

HERO_KICKER = "THE DAY'S BIGGEST STORY  —  NEW YORK"
HERO_HEAD = "The 100th Macy's Parade marches at last"
HERO_DECK = (
    "First parade ever held outside Thanksgiving Day, after a storm "
    "forced the first postponement in its 100-year history."
)
HERO_FACTS = (
    "100 balloons  ·  1,000 clowns  ·  LL Cool J and Gloria Gaynor added  ·  "
    "2.5-mile route  ·  Thursday gusts 54 mph in Central Park, 66 mph at "
    "LaGuardia  ·  record rain 2.18 in"
)

REGIONS = [
    ("N. America", 5), ("Europe", 11), ("Middle East", 5),
    ("E. Asia", 4), ("Oceania", 1),
    ("Space", 2), ("Africa", 2), ("S. America", 4),
    ("S.E. Asia", 1), ("S. Asia", 1),
]

# headline, detail — stories 2 to 13
CARDS = [
    ("Afghan mine blast kills 10 pupils",
     "Blast at a mine depot beside a school in Asadabad; about 110 hurt, "
     "mostly children."),
    ("Myanmar air strike hits wedding",
     "About 20 killed; witnesses report dozens dead in days of strikes."),
    ("US seizes ship in Gulf of Oman",
     "Pacific Archer stopped over the Iran blockade; rial hits record low "
     "near 3m per dollar."),
    ("Russia: 1,246 drones downed",
     "Near-record nightly claim; Kyiv reports 9 dead, 7 in Nizhyn. "
     "Claim unverified."),
    ("Taiwan votes in local elections",
     "KMT holds Taipei; DPP nearly doubles its territory; China sends 33 "
     "warplanes."),
    ("Victoria ends 12 years of Labor",
     "Liberal-National coalition wins a majority; Jess Wilson to be first "
     "woman premier."),
    ("Germany passes \u20ac556bn budget",
     "Approved 317\u2013260, with \u20ac210.4bn new debt, second-highest "
     "since WWII."),
    ("Two MSF staff killed in Gaza",
     "Strike outside a Gaza City clinic; 17 MSF staff now dead in Gaza."),
    ("Shakahola cult leader convicted",
     "Mombasa court finds Paul Mackenzie guilty over 123 followers' "
     "deaths."),
    ("Peru army helicopter crashes",
     "Eight dead in a VRAEM valley rescue mission; the pilot is the sole "
     "survivor."),
    ("M5 quake off Los Angeles",
     "Largest in the area in about 12 years; a plane aborts landing; no "
     "major damage."),
    ("Markets rally on Black Friday",
     "S&P 500 +1.6%, Nasdaq +2.31%; Brent $90.84 (\u22123.98%); gold "
     "$3,668.50 (+3.75%)."),
]

# stories 14 to 36, one short line each
ALSO = [
    "Spain votes Sunday; PP leads polls, Vox third.",
    "Netanyahu offers Eisenkot rotating premiership.",
    "Zelensky calls Trump\u2013Putin friendship \u201cstrange\u201d.",
    "Saudi air defence stops Houthi missile to Riyadh.",
    "Sea tribunal rejects Argentina Falklands bid, 18\u20133.",
    "UK household energy bills rise 26% in January.",
    "Norse Atlantic files for bankruptcy.",
    "Uganda starts Africa\u2019s first mRNA Ebola trial.",
    "Tirana student protests turn violent; 30+ hurt.",
    "Canada court upholds Quebec symbols ban.",
    "Denisovan remains found in southern China.",
    "El Ni\u00f1o floods hit Peru, Ecuador; 34 dead.",
    "UK pensions department hit by cyberattack.",
    "North Korea hackers launder $6.3bn crypto.",
    "UK net migration falls to 77,000, down 60%.",
    "S&P cuts France outlook to negative.",
    "Lula names Trabuco finance minister.",
    "Telescope images black-hole jet in detail.",
    "NASA Escapade probes photograph Earth.",
    "OpenAI countersues Apple over trade secrets.",
    "Palmeiras win fourth Copa Libertadores, 1\u20130.",
    "Malinin sets short-program record 114.81.",
    "Russell takes Qatar GP pole; Norris third.",
]

FOOT_DATE = "Every story dated 28 November 2026."
FOOT_NOTE = (
    "Research to 00:30 UTC 29 Nov 2026; late US news after that not covered."
)


# ---------------------------------------------------------------- drawing

def draw_masthead(canvas, y):
    f_title = font(54, strong=True)
    f_date = font(27, strong=True)
    f_sub = font(19)
    w = canvas.textlength(MASTHEAD, font=f_title)
    canvas.text(((CANVAS_W - w) / 2, y), MASTHEAD, font=f_title, fill=INK)
    y += 62
    w = canvas.textlength(DATE_LINE, font=f_date)
    canvas.text(((CANVAS_W - w) / 2, y), DATE_LINE, font=f_date, fill=RED)
    y += 34
    w = canvas.textlength(SUBHEAD, font=f_sub)
    canvas.text(((CANVAS_W - w) / 2, y), SUBHEAD, font=f_sub, fill=SLATE)
    y += 28
    hrule(canvas, MARGIN, y, INNER, 3)
    return y + 8


def draw_parade_art(canvas, x, y, w, h):
    """Line-art parade: three balloons on strings above a marching band."""
    canvas.rectangle([x, y, x + w - 1, y + h - 1], outline=CARD_LINE, width=1)
    cx = x + w // 2
    # balloon row
    for i, (bx, r, by) in enumerate([
            (x + 62, 30, y + 36), (cx, 36, y + 44), (x + w - 62, 30, y + 36)]):
        canvas.ellipse([bx - r, by - r, bx + r, by + r],
                       outline=RED if i == 1 else INK, width=2)
        canvas.line([(bx, by + r), (bx, y + h - 30)], fill=SLATE, width=1)
    # ground line + marching figures
    gy = y + h - 22
    canvas.line([(x + 14, gy), (x + w - 14, gy)], fill=INK, width=2)
    for fx in range(x + 40, x + w - 30, 46):
        canvas.line([(fx, gy), (fx, gy - 26)], fill=INK, width=2)
        canvas.ellipse([fx - 5, gy - 36, fx + 5, gy - 26],
                       outline=INK, width=2)
        canvas.line([(fx - 12, gy - 14), (fx + 12, gy - 14)],
                    fill=INK, width=2)
    # small flags
    for fx in range(x + 60, x + w - 40, 90):
        canvas.line([(fx, gy), (fx, gy - 44)], fill=RED, width=2)
        canvas.polygon([(fx, gy - 44), (fx + 18, gy - 39), (fx, gy - 34)],
                       fill=RED)


def draw_hero(canvas, y):
    top = y
    text_w = 600
    art_x = MARGIN + text_w + 24
    art_w = CANVAS_W - MARGIN - art_x
    f_kick = font(15, strong=True)
    canvas.text((MARGIN, y), HERO_KICKER, font=f_kick, fill=RED)
    y += 22
    y = paint_block(canvas, MARGIN, y, HERO_HEAD, font(30, strong=True),
                    INK, text_w, 2, 36)
    y += 4
    y = paint_block(canvas, MARGIN, y, HERO_DECK, font(16),
                    SLATE, text_w, 3, 21)
    y += 6
    y = paint_block(canvas, MARGIN, y, HERO_FACTS, font(14),
                    INK, text_w, 3, 19)
    draw_parade_art(canvas, art_x, top + 4, art_w, 120)
    return max(y, top + 128) + 6


def draw_regions(canvas, y):
    f_head = font(17, strong=True)
    canvas.text((MARGIN, y), "WHERE IT HAPPENED", font=f_head, fill=INK)
    y += 26
    cols = 5
    gap = 10
    tile_w = (INNER - gap * (cols - 1)) // cols
    tile_h = 40
    f_name = font(14, strong=True)
    f_num = font(20, strong=True)
    for row in range(2):
        for col in range(cols):
            name, count = REGIONS[row * cols + col]
            tx = MARGIN + col * (tile_w + gap)
            ty = y + row * (tile_h + 8)
            canvas.rectangle([tx, ty, tx + tile_w - 1, ty + tile_h - 1],
                           fill=TILE_BG)
            canvas.text((tx + 10, ty + 11), name, font=f_name, fill=INK)
            num = str(count)
            nw = canvas.textlength(num, font=f_num)
            canvas.text((tx + tile_w - 12 - nw, ty + 9), num,
                        font=f_num, fill=RED)
    assert sum(c for _, c in REGIONS) == 36, "region counts must total 36"
    return y + 2 * tile_h + 8 + 8


def draw_cards(canvas, y):
    f_head = font(17, strong=True)
    canvas.text((MARGIN, y), "THE DAY IN TWELVE STORIES", font=f_head,
                fill=INK)
    y += 26
    cols = 3
    gap = 12
    card_w = (INNER - gap * (cols - 1)) // cols
    card_h = 72
    f_title = font(15, strong=True)
    f_body = font(12)
    for idx, (head, body) in enumerate(CARDS):
        row, col = divmod(idx, cols)
        cx = MARGIN + col * (card_w + gap)
        cy = y + row * (card_h + 8)
        canvas.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1],
                         outline=CARD_LINE, width=1)
        canvas.line([(cx, cy), (cx + 4, cy), (cx + 4, cy + card_h - 1)],
                    fill=RED, width=4)
        tx = cx + 14
        ty = paint_block(canvas, tx, cy + 8, head, f_title, INK,
                         card_w - 26, 1, 19)
        paint_block(canvas, tx, ty + 2, body, f_body, SLATE,
                    card_w - 26, 2, 16)
    return y + 4 * card_h + 3 * 8 + 10


def draw_also(canvas, y):
    f_head = font(17, strong=True)
    canvas.text((MARGIN, y), "ALSO TODAY", font=f_head, fill=INK)
    y += 24
    cols = 3
    gap = 14
    col_w = (INNER - gap * (cols - 1)) // cols
    f_item = font(11)
    per_col = 8
    bottom = y
    for col in range(cols):
        items = ALSO[col * per_col:(col + 1) * per_col]
        cx = MARGIN + col * (col_w + gap)
        cy = y
        for item in items:
            cy = paint_block(canvas, cx, cy, item, f_item, INK,
                             col_w, 2, 14)
            cy += 1
        bottom = max(bottom, cy)
    return bottom + 6


def draw_footer(canvas, y):
    hrule(canvas, MARGIN, y, INNER, 2)
    y += 8
    f_a = font(14, strong=True)
    f_b = font(13)
    y = paint_block(canvas, MARGIN, y, FOOT_DATE, f_a, INK, INNER, 1, 18)
    y = paint_block(canvas, MARGIN, y + 2, FOOT_NOTE, f_b, SLATE, INNER, 1, 17)
    return y


def main():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    canvas = ImageDraw.Draw(img)
    y = 26
    y = draw_masthead(canvas, y)
    y = draw_hero(canvas, y)
    y = draw_regions(canvas, y)
    y = draw_cards(canvas, y)
    y = draw_also(canvas, y)
    y = draw_footer(canvas, y)
    assert y <= CANVAS_H - 8, "layout overflows canvas: bottom=%d" % y
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, optimize=True)
    print("wrote %s (%dx%d)" % (out, CANVAS_W, CANVAS_H))


if __name__ == "__main__":
    main()
