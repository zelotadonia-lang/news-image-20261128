#!/usr/bin/env python3
"""Draw the news-image-20261128 front page: one day of world news,
Saturday 28 November 2026. Pure PIL + DejaVu system fonts, deterministic.

Layout (1024x1024, paper/ink newspaper front page):
  masthead -> hero story -> region cartogram -> 12 card grid -> "Also today" strip -> footer.
Every story below was verified as happening, or first reported, on 28 Nov 2026.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
CONTENT_W = W - 2 * MARGIN

PAPER = (245, 243, 236)
INK = (20, 33, 61)
RED = (166, 30, 30)
SLATE = (61, 68, 81)
TILE = (231, 228, 216)
HAIR = (20, 33, 61)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, max_w, max_lines, where):
    """Wrap and fail loudly if the text does not fit its box."""
    lines = wrap(draw, text, fnt, max_w)
    assert len(lines) <= max_lines, f"OVERFLOW in {where}: {lines!r}"
    for line in lines:
        assert draw.textlength(line, font=fnt) <= max_w, f"TOO WIDE in {where}: {line!r}"
    return lines


HERO = {
    "label": "THE DAY'S BIG STORY",
    "headline": "Macy's 100th parade marches, two days late",
    "body": ("Two days after a storm forced the first postponement in its history, the 100th "
             "Macy's parade stepped off in New York: 100 balloons, 1,000 clowns, LL Cool J and "
             "Gloria Gaynor added. Thursday's gusts hit 66 mph at LaGuardia."),
}

# (region, count) -- must sum to 36, the total story count.
REGIONS = [
    ("N. America", 5), ("Europe", 11), ("Middle East", 5), ("E. Asia", 4),
    ("Oceania", 1), ("Space", 2), ("Africa", 2), ("S. America", 4),
    ("S.E. Asia", 1), ("S. Asia", 1),
]

# 12 cards: (tag, headline, detail). Headline <= 2 lines, detail <= 2 lines.
CARDS = [
    ("KUNAR", "Blast beside Afghan school kills 10",
     "Depot blast in Asadabad wounds about 110, most of them children. Taliban blame negligence."),
    ("MYANMAR", "Airstrike on wedding kills about 20",
     "Military jets hit a wedding venue and a market; dozens dead in days of strikes, witnesses say."),
    ("GULF OF OMAN", "US disables ship in Iran blockade",
     "US says the Pacific Archer lost propulsion after warnings; Iran's rial hits a record low."),
    ("UKRAINE", "Russia claims 1,246 drones downed",
     "Moscow calls it near a record; Kyiv says nine killed, seven in Nizhyn. Claim unverified."),
    ("TAIPEI", "Taiwan votes; KMT holds Taipei",
     "Chiang Wan-an re-elected Taipei mayor; DPP nearly doubles seats. China sends 33 warplanes."),
    ("MELBOURNE", "Labor loses Victoria after 12 years",
     "Coalition wins a majority; Jess Wilson set to be Victoria's first woman premier."),
    ("BERLIN", "Germany passes record 556bn euro budget",
     "Bundestag votes 317-260; 210.4bn euro new borrowing, second-highest since World War Two."),
    ("GAZA CITY", "Strike kills two MSF staff in Gaza",
     "Guards killed outside a clinic late Friday; MSF says 17 of its staff now dead in Gaza."),
    ("MOMBASA", "Cult leader guilty over 123 deaths",
     "Court convicts Paul Mackenzie of manslaughter in the Shakahola starvation deaths."),
    ("PERU", "Army helicopter crash kills eight",
     "Aircraft went down in the VRAEM valley on a rescue mission; the pilot is the sole survivor."),
    ("LOS ANGELES", "Magnitude 5 quake off LA coast",
     "Largest in the area in about 12 years; a plane aborted its landing. No major damage found."),
    ("NEW YORK", "Wall Street rebounds on Black Friday",
     "S&P 500 gains 1.6%, Nasdaq 2.31% in a short session; Brent falls to $90.84, gold up 3.75%."),
]

# 23 one-line items, each one line in its column: "PLACE - fact".
STRIP = [
    "MADRID - Spain votes Sunday; PP leads polls, Vox third",
    "JERUSALEM - Netanyahu offers rotating premiership to Eisenkot",
    "KYIV - Zelensky calls Trump-Putin friendship 'strange'",
    "RIYADH - Houthi missile intercepted; third type in 72 hours",
    "HAMBURG - Tribunal rejects Argentina bid on Falklands oil, 18-3",
    "LONDON - UK energy bills to rise 26% in January",
    "OSLO - Norse Atlantic files for bankruptcy on fuel costs",
    "ENTEBBE - Uganda starts Africa's first mRNA Ebola vaccine trial",
    "TIRANA - Student protests turn violent; 30+ injured",
    "OTTAWA - Top court upholds Quebec religious symbols ban",
    "S. CHINA - Denisovan remains and unknown lineage found",
    "GUAYAQUIL - El Nino floods hit Peru and Ecuador; 34 dead",
    "LONDON - Pensions department confirms cyber-attack attempt",
    "PYONGYANG - N. Korean hackers launder $6.3bn crypto haul",
    "LONDON - UK net migration falls to 77,000, lowest in 30 years",
    "PARIS - S&P cuts France outlook to negative; A+ kept",
    "BRASILIA - Lula names banker Trabuco finance minister",
    "SPACE - Black hole jet imaged in detail by telescope array",
    "SPACE - NASA Escapade probes photograph Earth en route to Mars",
    "SAN FRANCISCO - OpenAI countersues Apple over trade secrets",
    "SAO PAULO - Palmeiras win fourth Copa Libertadores, 1-0",
    "TOKYO - Malinin sets short program world record, 114.81",
    "LUSAIL - Russell takes pole for Qatar Grand Prix",
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_title = font(SERIF_B, 46)
    f_date = font(SANS_B, 19)
    f_sub = font(SANS, 15)
    f_label = font(SANS_B, 11)
    f_hero = font(SERIF_B, 29)
    f_body = font(SANS, 15)
    f_sec = font(SANS_B, 12)
    f_tile_name = font(SANS, 12)
    f_tile_num = font(SANS_B, 20)
    f_tag = font(SANS_B, 10)
    f_card_head = font(SANS_B, 14)
    f_card_body = font(SANS, 12)
    f_strip = font(SANS, 12)
    f_foot = font(SANS, 11)

    x0 = MARGIN
    y = 22

    # ---- Masthead ----
    title = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(title, font=f_title)) / 2, y), title, font=f_title, fill=INK)
    y += 52
    date_line = "SATURDAY, 28 NOVEMBER 2026"
    d.text(((W - d.textlength(date_line, font=f_date)) / 2, y), date_line, font=f_date, fill=INK)
    y += 24
    sub = "36 Stories  |  10 Regions  |  14 Fields"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, y), sub, font=f_sub, fill=SLATE)
    y += 22
    d.line([(x0, y), (W - MARGIN, y)], fill=INK, width=3)
    d.line([(x0, y + 5), (W - MARGIN, y + 5)], fill=INK, width=1)
    y += 14

    # ---- Hero ----
    d.text((x0, y), HERO["label"], font=f_label, fill=RED)
    y += 16
    head_lines = fit(d, HERO["headline"], f_hero, CONTENT_W, 1, "hero headline")
    for line in head_lines:
        d.text((x0, y), line, font=f_hero, fill=INK)
        y += 36
    body_lines = fit(d, HERO["body"], f_body, CONTENT_W, 2, "hero body")
    for line in body_lines:
        d.text((x0, y), line, font=f_body, fill=INK)
        y += 19
    y += 6
    d.line([(x0, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 10

    # ---- Cartogram: stories by region ----
    d.text((x0, y), "WHERE IT HAPPENED - STORIES BY REGION", font=f_sec, fill=INK)
    y += 18
    assert sum(c for _, c in REGIONS) == 36, "region counts must sum to 36"
    cols, rows = 5, 2
    gap = 8
    tile_w = (CONTENT_W - gap * (cols - 1)) // cols
    tile_h = 42
    for i, (name, count) in enumerate(REGIONS):
        r, c = divmod(i, cols)
        tx = x0 + c * (tile_w + gap)
        ty = y + r * (tile_h + gap)
        d.rectangle([tx, ty, tx + tile_w, ty + tile_h], fill=TILE)
        num = str(count)
        nw = d.textlength(num, font=f_tile_num)
        d.text((tx + 10, ty + 10), num, font=f_tile_num, fill=RED)
        d.text((tx + 10 + nw + 8, ty + 13), name, font=f_tile_name, fill=INK)
    y += rows * tile_h + (rows - 1) * gap + 8
    d.line([(x0, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 10

    # ---- 12 cards, 3 x 4 ----
    d.text((x0, y), "THE DAY IN BRIEF", font=f_sec, fill=INK)
    y += 18
    card_gap = 12
    card_w = (CONTENT_W - card_gap * 2) // 3
    card_h = 86
    row_gap = 8
    for i, (tag, head, detail) in enumerate(CARDS):
        r, c = divmod(i, 3)
        cx = x0 + c * (card_w + card_gap)
        cy = y + r * (card_h + row_gap)
        pad = 8
        inner = card_w - 2 * pad
        d.rectangle([cx, cy, cx + card_w, cy + card_h], outline=INK, width=1)
        d.text((cx + pad, cy + 6), tag, font=f_tag, fill=RED)
        hy = cy + 20
        for line in fit(d, head, f_card_head, inner, 2, f"card {i} headline"):
            d.text((cx + pad, hy), line, font=f_card_head, fill=INK)
            hy += 17
        by = hy + 2
        for line in fit(d, detail, f_card_body, inner, 2, f"card {i} detail"):
            d.text((cx + pad, by), line, font=f_card_body, fill=SLATE)
            by += 15
    y += 4 * card_h + 3 * row_gap + 8
    d.line([(x0, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 10

    # ---- "Also today" strip, 2 columns ----
    d.text((x0, y), "ALSO TODAY", font=f_sec, fill=INK)
    y += 18
    col_w = (CONTENT_W - 24) // 2
    col2_x = x0 + col_w + 24
    per_col = (len(STRIP) + 1) // 2
    row_h = 14
    for i, item in enumerate(STRIP):
        col = 0 if i < per_col else 1
        row = i if col == 0 else i - per_col
        ix = x0 if col == 0 else col2_x
        iy = y + row * row_h
        lines = fit(d, item, f_strip, col_w, 1, f"strip {i}")
        d.text((ix, iy), "- " + lines[0], font=f_strip, fill=INK)
    y += per_col * row_h + 6
    d.line([(x0, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 8

    # ---- Footer ----
    foot1 = "Every story dated 28 November 2026. Sources: AP, Reuters, BBC, AFP, Guardian, France 24, Al Jazeera."
    foot2 = "Research to 00:30 UTC 29 Nov 2026; late US news after that not covered."
    for line in (foot1, foot2):
        lines = fit(d, line, f_foot, CONTENT_W, 1, "footer")
        d.text((x0, y), lines[0], font=f_foot, fill=SLATE)
        y += 15

    assert y <= H, f"page overflow: footer ends at y={y}"
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes; footer ends y =", y)


if __name__ == "__main__":
    main()
