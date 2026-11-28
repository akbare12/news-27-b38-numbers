#!/usr/bin/env python3
"""Render the b38 numbers front page for news-image-20261127.

Build-time renderer (PIL). Run: python3 gen.py  -> writes entry.png
beside this file. All facts come from the 27 Nov 2026 canon: every
story happened, or was first reported, on Friday 27 November 2026,
except items explicitly labelled Thu 26 Nov.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 227)
PAPER = (252, 248, 238)
NAVY = (20, 38, 74)
NAVY2 = (28, 52, 96)
RED = (179, 39, 30)
RED2 = (196, 52, 40)
GOLD = (196, 154, 60)
GOLD_L = (224, 196, 120)
INK = (26, 26, 26)
GREY = (90, 86, 76)
TAN = (220, 196, 143)
TAN_D = (138, 109, 59)
SKY = (36, 68, 110)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap, returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x, y, code, fill=RED):
    """Small C / R / CL confidence badge, returns width used."""
    f = font(SANS_B, 10)
    w = int(draw.textlength(code, font=f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=fill)
    draw.text((x + 5, y + 1), code, font=f, fill=WHITE)
    return w


# ---------------------------------------------------------------- data
# (number, region, tag, headline, deck, source, confidence, art kind)
HEROES = [
    (1, "EUROPE", "ZELENSKYY ON BBC",
     "Like befriending Hitler",
     "Zelenskyy says Trump calling Putin a friend is like treating "
     "Hitler as a friend in WWII. He also faults slow air-defence aid.",
     "BBC", "C", "zelenskyy"),
    (2, "EUROPE", "SUMMIT FAILS",
     "EU summit: no deal",
     "After 12+ hours in Brussels, leaders fail to agree the 2028-34 "
     "budget and a EUR 45bn loan for Ukraine. 24 of 27 backed it.",
     "AP", "C", "summit"),
    (3, "EUROPE", "OVERNIGHT STRIKE",
     "155 drones over Ukraine",
     "Russia fires 155 drones, 83 jet-powered Shaheds. Air defences "
     "down 110, but 27 sites are hit; power exports halted.",
     "Kyiv Post", "C", "drones"),
]

CARDS = [
    (4, "OCEANIA", "HUNG PARLIAMENT",
     "NZ deadlocked 65-65",
     "Official count: neither bloc reaches 66. Opportunity (7) decides who governs.",
     "RNZ", "C", "parliament"),
    (5, "MIDDLE EAST", "OIL SPIKE",
     "Hormuz tension lifts Brent",
     "A tanker incident in the Strait of Hormuz stokes supply fears; Brent nears $97.71.",
     "Brief Daily", "C", "oil"),
    (6, "MIDDLE EAST", "THU 26 NOV",
     "Houthis hit Aramco refinery",
     "A Houthi strike on the Jazan refinery kills one Nepalese worker; part of it halts.",
     "Brief Daily", "R", "refinery"),
    (7, "MIDDLE EAST", "THU 26 NOV",
     "10 killed in Gaza strikes",
     "Israeli strikes kill 10 Palestinians in Gaza on Thursday, hospital officials say.",
     "Brief Daily", "R", "gaza"),
    (8, "ASIA-PACIFIC", "MARKETS",
     "China stocks jump 4.2%",
     "Chinese shares post their biggest gain in two years, rising 4.2% on Friday.",
     "Brief Daily", "C", "market"),
    (9, "NORTH AMERICA", "STORM",
     "Thanksgiving storm cuts power",
     "A Thanksgiving storm leaves almost 1 million customers without power in the East.",
     "Brief Daily", "R", "storm"),
    (10, "ASIA-PACIFIC", "CHIPS",
     "Nvidia Blackwell found in China",
     "Top Nvidia Blackwell chips turn up in China, at a firm the US is investigating.",
     "Brief Daily", "R", "chip"),
    (11, "AFRICA", "OUTBREAK",
     "Ebola passes 12,000 cases",
     "Congo's Ebola outbreak passes 12,000 cases, with 5,904 deaths recorded so far.",
     "Brief Daily", "R", "ebola"),
    (12, "MIDDLE EAST", "DEFENCE PACT",
     "Mecca pact ratified",
     "Erdogan signs the Mecca Joint Defence Agreement; an attack on one is on all.",
     "Anadolu", "R", "pact"),
    (13, "EUROPE", "AIRSPACE",
     "Mystery drone over Latvia",
     "An unidentified drone enters Latvian airspace; NATO jets scramble over Ludza.",
     "Reuters", "R", "radar"),
    (14, "EUROPE", "STRIKE BACK",
     "Ukraine hits Yefremov plant",
     "Ukrainian drones strike a rubber plant and thermal station at Yefremov, Tula.",
     "Kyiv Post", "R", "strike"),
    (15, "EUROPE", "BLACKOUT",
     "Crimea goes dark",
     "A blackout leaves Sevastopol without power; curbs may last up to 10 days.",
     "Brief Daily", "R", "blackout"),
]

ALSO = [
    (16, "EUROPE", "Spain: 2,000 migrants reach the Canary Islands in 24 hours"),
    (17, "EUROPE", "Trump: about 80,000 US troops will stay in Europe"),
    (18, "EUROPE", "Poland weighs a no-fly zone after 3 Russian missiles fell"),
    (19, "EUROPE", "Trump softens the wording of a joint NATO statement"),
    (20, "NORTH AMERICA", "US cyber intrusion reported, involving the US Air Force"),
    (21, "EUROPE", "Russian sabotage in Europe up 16% this year, IISS finds"),
    (22, "NORTH AMERICA", "NFL: three Thanksgiving games end in the final seconds"),
    (23, "EUROPE", "ECB: Hernandez de Cos named as next president"),
    (24, "EUROPE", "UK to send Ukraine ~1,000 long-range drones, GBP 260m"),
    (25, "EUROPE", "Macron: no budget talks reopened after 31 December"),
    (26, "EUROPE", "Fico: Slovakia has done enough, refuses the loan share"),
    (27, "EUROPE", "Bulgaria backs only the civil part of the EUR 45bn loan"),
    (28, "OCEANIA", "Labour wins the party vote 29.88% to 28.35%, yet trails on seats"),
    (29, "OCEANIA", "Wairarapa flips to Labour by just 81 votes"),
    (30, "OCEANIA", "Hamilton East flips to Labour by 173 votes"),
    (31, "EUROPE", "Ukraine halts electricity exports after the strikes"),
    (32, "EUROPE", "One killed in Zaporizhzhia; energy and rail hit in 9 regions"),
    (33, "EUROPE", "Zelenskyy warns of more Russian strikes on the power grid"),
    (34, "EUROPE", "Ukraine also hits Subkhankulovo station in Bashkortostan"),
    (35, "MIDDLE EAST", "IRGC claims it drove off a US F-16 near Hengam island"),
    (36, "ASIA-PACIFIC", "Marinovka airfield hit; Su-34 jets targeted in Volgograd"),
    (37, "ASIA-PACIFIC", "Pakistan hosts Saudi and Turkish talks on the Mecca pact"),
    (38, "OCEANIA", "NZ official count announced at 14:00 local (01:00 UTC)"),
]

NUMBERS = [
    ("155", "DRONES FIRED"),
    ("83", "JET SHAHEDS"),
    ("110", "DRONES DOWNED"),
    ("27", "SITES HIT"),
    ("65-65", "NZ PARLIAMENT"),
    ("$97.71", "BRENT A BARREL"),
]

EXCLUDED = [
    ("Hormuz IRGC mine claim", "25-26 Nov"),
    ("Huawei guilty verdict", "24 Nov"),
    ("COP31 ends, no deal", "22 Nov"),
    ("Macy's parade delayed", "25 Nov"),
    ("Trump tariffs announced", "25 Nov"),
    ("SpaceX Starmind approval", "25 Nov"),
]

NOT_YET = [
    "COP31 final vote",
    "NZ re-election, if no deal is struck",
    "EU summit, 17-18 Dec",
]

PINS = [  # (story number, lon, lat)
    (1, 30.5, 50.4), (2, 4.4, 50.9), (4, 174.8, -41.3),
    (5, 56.5, 26.6), (6, 42.6, 16.9), (7, 34.5, 31.5),
    (8, 116.4, 39.9), (9, -77.0, 38.9), (11, 15.3, -4.3),
    (12, 32.9, 39.9), (13, 24.1, 56.9), (15, 33.5, 44.6),
]

TOTAL_STORIES = len(HEROES) + len(CARDS) + len(ALSO)

# ---------------------------------------------------------------- art
def art_scene(draw, box, kind, big=""):
    """Draw a small recognisable vector scene inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    pal = {
        "zelenskyy": (NAVY2, (70, 110, 170), (240, 210, 90)),
        "summit": (NAVY, GOLD, (120, 30, 25)),
        "drones": ((12, 22, 48), (240, 140, 40), (200, 60, 40)),
        "parliament": ((40, 70, 50), (220, 200, 120), (180, 40, 30)),
        "oil": ((30, 50, 70), (220, 170, 60), (200, 80, 40)),
        "refinery": ((60, 45, 35), (230, 150, 50), (120, 120, 120)),
        "gaza": ((70, 60, 50), (210, 190, 150), (170, 60, 40)),
        "market": ((20, 60, 40), (90, 200, 120), (240, 200, 80)),
        "storm": ((50, 60, 80), (150, 170, 200), (240, 220, 90)),
        "chip": ((25, 35, 55), (90, 160, 220), (240, 200, 80)),
        "ebola": ((60, 30, 30), (200, 80, 60), (240, 220, 200)),
        "pact": ((30, 50, 40), (200, 170, 90), (180, 40, 30)),
        "radar": ((20, 45, 35), (90, 200, 130), (240, 220, 90)),
        "strike": ((45, 30, 25), (230, 120, 50), (240, 200, 80)),
        "blackout": ((15, 18, 30), (90, 100, 140), (240, 200, 80)),
    }.get(kind, (NAVY2, GOLD, RED))
    bg, ac, ac2 = pal
    draw.rectangle(box, fill=bg)
    if kind == "zelenskyy":
        draw.rectangle([x0, y1 - h // 3, x1, y1], fill=(30, 60, 110))
        draw.rectangle([x0, y1 - h // 3, x0 + w // 2, y1], fill=(240, 210, 90))
        draw.ellipse([cx - 16, y0 + 8, cx + 16, y0 + 40], fill=(232, 190, 150))
        draw.polygon([(cx - 26, y1 - 6), (cx + 26, y1 - 6),
                      (cx + 12, y0 + 42), (cx - 12, y0 + 42)], fill=(40, 50, 60))
        draw.line([cx - 34, y0 + 52, cx - 52, y0 + 30], fill=WHITE, width=3)
        draw.ellipse([cx - 56, y0 + 24, cx - 48, y0 + 32], fill=WHITE)
    elif kind == "summit":
        for i in range(12):
            import math
            a = math.pi * 2 * i / 12
            sx = cx + int(w * 0.30 * math.cos(a))
            sy = cy - 6 + int(h * 0.28 * math.sin(a))
            draw.regular_polygon((sx, sy, 5), 5, fill=GOLD)
        draw.rectangle([x0 + w // 4, y1 - 16, x1 - w // 4, y1 - 8], fill=(90, 60, 40))
        draw.line([cx - 30, y1 - 8, cx + 26, y0 + h // 2], fill=RED2, width=4)
    elif kind == "drones":
        for i, (dx, dy) in enumerate([(0.2, 0.3), (0.5, 0.18), (0.78, 0.35),
                                     (0.35, 0.55), (0.65, 0.6)]):
            px, py = x0 + int(w * dx), y0 + int(h * dy)
            draw.line([px - 9, py, px + 9, py], fill=WHITE, width=2)
            draw.line([px, py - 9, px, py + 9], fill=WHITE, width=2)
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=GOLD_L)
        draw.ellipse([x0 + w - 26, y1 - 24, x0 + w - 6, y1 - 4], fill=(240, 140, 40))
        draw.ellipse([x0 + 8, y1 - 18, x0 + 22, y1 - 4], fill=(200, 60, 40))
    elif kind == "parliament":
        for i in range(9):
            bx = x0 + 8 + i * ((w - 16) // 9)
            bh = 14 + (i % 3) * 6
            col = (200, 60, 50) if i < 4 else ((90, 160, 90) if i < 7 else GOLD)
            draw.rectangle([bx, y1 - 8 - bh, bx + (w - 16) // 9 - 3, y1 - 8], fill=col)
        draw.line([x0 + w // 2, y0 + 8, x0 + w // 2, y1 - 8], fill=WHITE, width=2)
    elif kind == "oil":
        draw.polygon([(x0 + 10, y1 - 8), (x0 + 30, y0 + 14), (x0 + 50, y1 - 8)],
                     fill=(200, 170, 90))
        draw.rectangle([x0 + w - 34, y0 + 12, x0 + w - 26, y1 - 8], fill=(180, 180, 180))
        draw.ellipse([x0 + w // 2 - 8, y0 + 8, x0 + w // 2 + 8, y0 + 24], fill=(240, 140, 40))
    elif kind == "refinery":
        for i, bx in enumerate([0.12, 0.42, 0.72]):
            px = x0 + int(w * bx)
            draw.rectangle([px, y0 + 18, px + 12, y1 - 8], fill=(150, 150, 150))
            draw.polygon([(px, y0 + 18), (px + 6, y0 + 8), (px + 12, y0 + 18)],
                         fill=(230, 150, 50))
        draw.ellipse([cx - 8, y0 + 6, cx + 8, y0 + 22], fill=(240, 120, 40))
    elif kind == "gaza":
        for i in range(4):
            bx = x0 + 10 + i * ((w - 20) // 4)
            draw.rectangle([bx, y1 - 22 - (i % 2) * 8, bx + 14, y1 - 8], fill=(150, 135, 115))
        draw.line([x0 + 14, y0 + 10, x0 + 30, y1 - 24], fill=(200, 200, 200), width=2)
    elif kind == "market":
        pts = [(x0 + 6, y1 - 14), (x0 + w // 4, y1 - 26), (x0 + w // 2, y1 - 20),
               (x0 + 3 * w // 4, y1 - 40), (x1 - 8, y0 + 10)]
        draw.line(pts, fill=(90, 220, 130), width=4, joint="curve")
        draw.polygon([(x1 - 20, y0 + 10), (x1 - 8, y0 + 10), (x1 - 8, y0 + 22)],
                     fill=(90, 220, 130))
    elif kind == "storm":
        draw.ellipse([x0 + 10, y0 + 10, x0 + w // 2, y0 + 34], fill=(200, 210, 220))
        draw.ellipse([x0 + w // 3, y0 + 4, x0 + 2 * w // 3, y0 + 28], fill=(230, 235, 240))
        for i in range(3):
            lx = x0 + w // 4 + i * w // 5
            draw.line([lx, y0 + 34, lx - 6, y0 + 52], fill=GOLD_L, width=3)
        draw.line([x0 + 8, y1 - 10, x1 - 8, y1 - 10], fill=(240, 220, 90), width=3)
    elif kind == "chip":
        draw.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], fill=(40, 60, 90),
                       outline=GOLD, width=2)
        for i in range(4):
            draw.line([cx - 14 + i * 9, cy - 14, cx - 14 + i * 9, cy - 22],
                      fill=GOLD, width=2)
            draw.line([cx - 14 + i * 9, cy + 14, cx - 14 + i * 9, cy + 22],
                      fill=GOLD, width=2)
        draw.text((cx - 7, cy - 7), "AI", font=font(SANS_B, 11), fill=WHITE)
    elif kind == "ebola":
        for i in range(6):
            import math
            a = math.pi * 2 * i / 6
            px = cx + int(16 * math.cos(a))
            py = cy + int(12 * math.sin(a))
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(220, 90, 70))
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(240, 200, 180))
    elif kind == "pact":
        for i, col in enumerate([(200, 60, 50), (220, 200, 90), (60, 140, 80)]):
            fx = x0 + 12 + i * ((w - 24) // 3)
            draw.rectangle([fx, y0 + 10, fx + (w - 24) // 3 - 6, y0 + 30], fill=col)
        draw.line([x0 + 10, y1 - 12, x1 - 10, y1 - 12], fill=WHITE, width=3)
    elif kind == "radar":
        draw.ellipse([cx - 18, cy - 14, cx + 18, cy + 14], outline=(120, 220, 150), width=2)
        draw.ellipse([cx - 9, cy - 7, cx + 9, cy + 7], outline=(120, 220, 150), width=2)
        draw.line([cx, cy, cx + 16, cy - 12], fill=(120, 220, 150), width=2)
        draw.ellipse([cx + 13, cy - 15, cx + 19, cy - 9], fill=GOLD_L)
    elif kind == "strike":
        draw.polygon([(x0 + 10, y1 - 10), (cx, y0 + 8), (x1 - 10, y1 - 10)],
                     fill=(230, 120, 50))
        draw.ellipse([cx - 5, y0 + 16, cx + 5, y0 + 26], fill=(240, 200, 80))
        draw.line([x0 + 8, y1 - 6, x1 - 8, y1 - 6], fill=WHITE, width=2)
    elif kind == "blackout":
        draw.rectangle([x0 + 10, y0 + 10, x0 + w - 10, y1 - 10], fill=(20, 26, 44))
        for i in range(3):
            bx = x0 + 16 + i * ((w - 32) // 3)
            draw.rectangle([bx, y0 + 18, bx + 10, y1 - 16], fill=(40, 50, 70))
        draw.line([x0 + w // 2 - 4, y0 + 12, x0 + w // 2 + 2, y0 + 24,
                   x0 + w // 2 - 2, y0 + 24, x0 + w // 2 + 4, y0 + 36],
                  fill=GOLD_L, width=3)
    if big:
        bf = font(SERIF, max(18, h // 2))
        tw = draw.textlength(big, font=bf)
        draw.text((x1 - tw - 6, y0 + 2), big, font=bf,
                  fill=(255, 255, 255, 90) if False else (250, 250, 250))

# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -41), (-70, -52), (-73, -37), (-70, -20), (-77, -12)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (43, 12),
     (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (20, -35),
     (12, -18), (13, -5), (9, 4), (-8, 5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (25, 71),
     (18, 69), (12, 66), (5, 60), (-5, 50)],
    [(30, 70), (40, 68), (60, 69), (75, 73), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 40), (135, 35), (127, 33), (120, 28), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 20), (60, 25),
     (52, 26), (48, 30), (43, 29), (36, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (136, -12), (132, -11), (126, -14), (122, -17)],
]


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    px = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    py = y0 + (75.0 - lat) / 130.0 * (y1 - y0)
    return px, py


def draw_map(draw, box):
    """Dotted tan world map with numbered pins. Land is tan, never green."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(238, 226, 196))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for poly in CONTINENTS:
        pts = [project(lon, lat, box) for lon, lat in poly]
        md.polygon(pts, fill=255)
    dots = Image.new("RGB", (W, H), (238, 226, 196))
    dd = ImageDraw.Draw(dots)
    step = 7
    for gx in range(x0, x1, step):
        for gy in range(y0, y1, step):
            if mask.getpixel((gx, gy)):
                dd.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN_D)
    # paste dotted land only where the mask says land
    base = Image.new("RGB", (W, H), (238, 226, 196))
    base.paste(dots, (0, 0), mask)
    return base


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    # top rules
    draw.rectangle([0, 0, W, 7], fill=GOLD)
    draw.rectangle([0, H - 7, W, H], fill=NAVY)

    # kicker + giant date (largest text on the page)
    kf = font(SANS_B, 17)
    kicker = "THE WORLD IN ONE DAY  -  38 STORIES  -  6 REGIONS"
    tw = draw.textlength(kicker, font=kf)
    draw.text(((W - tw) / 2, 16), kicker, font=kf, fill=NAVY)
    f_day = font(SERIF, 62)
    draw.text((24, 40), "Friday", font=f_day, fill=NAVY)
    f_date = font(SERIF, 88)
    draw.text((24, 96), "27 November 2026", font=f_date, fill=RED)
    draw.line([24, 196, W - 24, 196], fill=NAVY, width=2)

    # strip of six numbers
    y_num = 206
    cell_w = (W - 48) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = 24 + i * cell_w
        nf = font(SERIF, 40 if len(num) <= 4 else 32)
        tw = draw.textlength(num, font=nf)
        draw.text((cx + (cell_w - tw) / 2, y_num), num, font=nf,
                  fill=RED if i % 2 == 0 else NAVY)
        lf = font(SANS_B, 11)
        tw = draw.textlength(label, font=lf)
        draw.text((cx + (cell_w - tw) / 2, y_num + 46), label, font=lf, fill=GREY)
        if i:
            draw.line([cx, y_num + 4, cx, y_num + 58], fill=GOLD, width=1)
    draw.line([24, 272, W - 24, 272], fill=GOLD, width=2)

    # region bar (counts computed from the story data)
    regions = {}
    for _n, r, *_ in HEROES + CARDS:
        regions[r] = regions.get(r, 0) + 1
    for _n, r, _t in ALSO:
        regions[r] = regions.get(r, 0) + 1
    order = ["EUROPE", "MIDDLE EAST", "ASIA-PACIFIC", "NORTH AMERICA",
             "AFRICA", "OCEANIA"]
    bar = "   -   ".join(f"{r} {regions.get(r, 0)}" for r in order)
    draw.rectangle([24, 280, W - 24, 306], fill=NAVY)
    bf = font(SANS_B, 14)
    tw = draw.textlength(bar, font=bf)
    draw.text(((W - tw) / 2, 286), bar, font=bf, fill=WHITE)

    # heroes: three equal columns, art on top
    hy, hh = 314, 196
    col_w = (W - 48 - 24) / 3
    for i, (num, region, tag, head, deck, src, conf, kind) in enumerate(HEROES):
        x0 = 24 + i * (col_w + 12)
        x1 = x0 + col_w
        draw.rectangle([x0, hy, x1, hy + hh], fill=PAPER, outline=NAVY, width=1)
        art_scene(draw, (x0 + 1, hy + 1, x1 - 1, hy + 86), kind)
        draw.rectangle([x0, hy + 1, x0 + 34, hy + 21], fill=RED)
        draw.text((x0 + 12, hy + 4), str(num), font=font(SANS_B, 14), fill=WHITE)
        tf = font(SANS_B, 11)
        draw.text((x0 + 10, hy + 92), f"{region}  -  {tag}", font=tf, fill=RED)
        hf = font(SERIF, 21)
        y = hy + 108
        for line in wrap(draw, head, hf, col_w - 20):
            draw.text((x0 + 10, y), line, font=hf, fill=NAVY)
            y += 25
        df = font(SANS, 12)
        y = text_block(draw, x0 + 10, y + 1,
                       wrap(draw, deck, df, col_w - 20), df, INK, 14)
        draw.text((x0 + 10, hy + hh - 16),
                  f"WHY IT MATTERS: {src} reports it first.",
                  font=font(SANS, 10), fill=GREY)
        badge(draw, x1 - 30, hy + hh - 17, conf)

    # cards: 4 x 3 grid, art ~45% of card height
    gy, gh = 518, 82
    cw = (W - 48 - 36) / 4
    for i, (num, region, tag, head, deck, src, conf, kind) in enumerate(CARDS):
        r, c = divmod(i, 4)
        x0 = 24 + c * (cw + 12)
        y0 = gy + r * (gh + 8)
        x1, y1 = x0 + cw, y0 + gh
        draw.rectangle([x0, y0, x1, y1], fill=PAPER, outline=(180, 170, 140), width=1)
        art_scene(draw, (x0 + 1, y0 + 1, x1 - 1, y0 + 38), kind)
        draw.rectangle([x0 + 1, y0 + 1, x0 + 24, y0 + 17], fill=NAVY)
        draw.text((x0 + 8, y0 + 3), str(num), font=font(SANS_B, 11), fill=WHITE)
        hf = font(SANS_B, 11)
        y = y0 + 39
        for line in wrap(draw, head, hf, cw - 12)[:1]:
            draw.text((x0 + 6, y), line, font=hf, fill=NAVY)
            y += 12
        df = font(SANS, 9)
        y = text_block(draw, x0 + 6, y,
                       wrap(draw, deck, df, cw - 12)[:2], df, INK, 10)
        sf = font(SANS, 8)
        draw.text((x0 + 6, y1 - 11), src, font=sf, fill=GREY)
        badge(draw, x1 - 26, y1 - 12, conf)

    # ---- bottom: ALSO list (left) + map + DATE CHECK (right) ----
    by = 788
    tf = font(SANS_B, 13)
    draw.text((24, by), "ALSO  -  23 MORE STORIES", font=tf, fill=NAVY)
    draw.line([24, by + 18, 648, by + 18], fill=GOLD, width=1)
    af = font(SANS, 9)
    col_a, col_b = ALSO[:12], ALSO[12:]
    for ci, col in enumerate((col_a, col_b)):
        x = 24 + ci * 316
        y = by + 24
        for num, region, text in col:
            lines = wrap(draw, text, af, 288)
            draw.text((x, y), str(num), font=font(SANS_B, 9), fill=RED)
            text_block(draw, x + 22, y, lines[:2], af, INK, 12)
            y += 12 * max(1, len(lines[:2]))
    # map panel
    draw.rectangle([660, by, 1000, 900], fill=PAPER, outline=NAVY, width=1)
    draw.text((670, by + 4), "WHERE IT HAPPENED", font=tf, fill=NAVY)
    mbox = (662, by + 24, 998, 898)
    dotted = draw_map(draw, mbox)
    img.paste(dotted.crop(mbox), (mbox[0], mbox[1]))
    draw = ImageDraw.Draw(img)
    pf = font(SANS_B, 9)
    for num, lon, lat in PINS:
        px, py = project(lon, lat, mbox)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=WHITE, width=1)
        tw = draw.textlength(str(num), font=pf)
        draw.text((px - tw / 2, py - 6), str(num), font=pf, fill=WHITE)
    # DATE CHECK: red-bordered box, two parts
    draw.rectangle([660, 906, 1000, 1014], outline=RED, width=2)
    draw.text((670, 912), "DATE CHECK - LEFT OUT ON PURPOSE",
              font=font(SANS_B, 11), fill=RED)
    ef = font(SANS, 8)
    for i, (name, when) in enumerate(EXCLUDED):
        ex = 670 + (i % 2) * 168
        ey = 932 + (i // 2) * 12
        draw.text((ex, ey), f"{name} - {when}", font=ef, fill=INK)
    draw.text((670, 972), "NOT YET:", font=font(SANS_B, 9), fill=RED)
    nf = font(SANS, 8)
    for i, item in enumerate(NOT_YET):
        draw.text((726, 972 + i * 11), item, font=nf, fill=INK)
    # footer: HOW SURE legend + sources
    ff = font(SANS, 9)
    fy = 982
    draw.text((24, fy), "HOW SURE:  OFFICIAL = authority  -  C = 2+ outlets  -  "
              "R = 1 outlet  -  CL = one side, unverified", font=ff, fill=GREY)
    draw.text((24, fy + 12), "Sources: BBC, Reuters, AP, RNZ, Kyiv Post, "
              "Electoral Commission NZ, Brief Daily, IISS, Anadolu.",
              font=ff, fill=GREY)
    draw.text((24, fy + 24), "Scenes are drawn illustrations, not photographs.",
              font=ff, fill=GREY)

    return img, draw, regions


if __name__ == "__main__":
    # asserts: winner-template invariants (brief Tuas 1-8)
    assert TOTAL_STORIES == 38, TOTAL_STORIES
    assert len(NUMBERS) == 6
    assert len(HEROES) == 3 and len(CARDS) == 12 and len(ALSO) == 23
    assert all(len(str(n)) for n, *_ in HEROES + CARDS + ALSO)
    assert len({n for n, *_ in HEROES + CARDS + ALSO}) == TOTAL_STORIES
    assert all(src for *_, src, _c, _k in HEROES + CARDS)
    assert all(c in ("C", "R", "CL") for *_, c, _k in HEROES + CARDS)
    assert len(EXCLUDED) == 6 and len(NOT_YET) == 3
    assert TAN[1] > TAN[2] and TAN_D[0] > TAN_D[1]  # map is tan, not green
    title_h = font(SERIF, 88).size
    assert title_h > font(SERIF, 62).size  # date is the largest text
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img, draw, regions = render()
    assert img.size == (1024, 1024)
    assert sum(regions.values()) == TOTAL_STORIES, regions
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    assert size <= 1048576, size
    print("stories:", TOTAL_STORIES, "regions:", regions)
    print("saved:", out, size, "bytes")
