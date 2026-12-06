# news-image-20261205 — hand-drawn with PIL, no network, no photos.
# Draws one 1024x1024 newspaper front page summing up Saturday 5 December 2026.
# Every story was verified against a dated source as happened / first reported
# on 5 December 2026 (any time zone); see verification.md. Deterministic:
# same input -> same bytes (fixed seeds, no timestamps, no randomness).
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
F = "/usr/share/fonts/truetype/dejavu/"
SERIF = lambda s: ImageFont.truetype(F + "DejaVuSerif-Bold.ttf", s)
SERIF_R = lambda s: ImageFont.truetype(F + "DejaVuSerif.ttf", s)
SANS = lambda s: ImageFont.truetype(F + "DejaVuSans.ttf", s)
SANS_B = lambda s: ImageFont.truetype(F + "DejaVuSans-Bold.ttf", s)

PAPER = (247, 243, 234)
INK = (18, 18, 20)
NAVY = (14, 27, 51)
NAVY2 = (24, 42, 74)
RED = (178, 34, 34)
DARKRED = (139, 22, 22)
GOLD = (201, 162, 75)
GREEN = (27, 120, 70)
GREEN_BG = (224, 238, 228)
GREY = (96, 96, 96)
LINE = (190, 182, 168)
CARD_BG = (255, 253, 247)
WHY_BG = (250, 238, 232)
TAN = (216, 201, 163)
TAN_D = (190, 172, 130)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text(draw, xy, s, font, fill=INK, anchor="la"):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)


def rrect(draw, box, r, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def pill(draw, x, y, label, bg, fg=(255, 255, 255)):
    f = SANS_B(10)
    w_ = draw.textlength(label, font=f) + 14
    rrect(draw, [x, y, x + w_, y + 17], 8, fill=bg)
    text(draw, (x + 7, y + 3), label, f, fg)
    return w_


# ---------------------------------------------------------------- story data
# (kicker, headline, body, why, sources, status, scene_tag)
BIG = [
    ("UKRAINE \u00b7 WAR & ENERGY",
     "Russian attacks kill 12 across Ukraine",
     "123 drones and 25 cruise missiles overnight; Kaniv dam hit, six regions lose power. Deaths in Kyiv, Kaniv, Zaporizhzhia, Balabyne, Rivne, Izium.",
     "Zelenskyy says Ukraine needs Patriot missiles.",
     "5 Dec \u00b7 Al Jazeera \u00b7 Reuters", "CONFIRMED", "12 KILLED"),
    ("UNITED STATES \u00b7 JUSTICE",
     "Fort Hood shooter executed by firing squad",
     "Ex-Maj. Nidal Hasan, who killed 13 in the 2009 attack, was executed on Saturday after the Supreme Court denied a final stay.",
     "The first US military execution in more than 60 years \u2014 since 1961.",
     "AFP \u00b7 WSJ \u00b7 AP", "OFFICIAL", "FIRST IN 65 YRS"),
    ("THE GAMBIA \u00b7 ELECTION",
     "Gambians vote as Barrow seeks a third term",
     "More than 1.1m voters cast ballots at 1,700+ stations from 08:00\u201317:00 GMT; results are due on Sunday night.",
     "Barrow seeks a third term; the cost of living, power cuts and graft top voters' concerns.",
     "Al Jazeera \u00b7 DW \u00b7 AFP", "TODAY", "1.1M+ VOTERS"),
]
SMALL = [
    ("PAKISTAN \u00b7 BALOCHISTAN",
     "Siege ends: 8 hostages, 7 gunmen dead",
     "Troops ended the BLF raid; 1,000+ workers safe.",
     "AP \u00b7 BBC", "CONFIRMED", "SIEGE ENDS"),
    ("GAZA \u00b7 HUMANITARIAN",
     "Storms flood 12 Gaza camps; WHO warns",
     "Rain swamped 12 camps, hitting 4,000+ people.",
     "Al Jazeera \u00b7 WHO", "REPORTED", "12 CAMPS"),
    ("INDIA \u00b7 AVIATION",
     "SpiceJet halts flights for six days",
     "Cash-strapped carrier suspends flights 5\u201310 Dec.",
     "Reuters \u00b7 PTI", "OFFICIAL", "6-DAY HALT"),
    ("QATAR \u00b7 DIPLOMACY",
     "24th Doha Forum opens on \u2018Global Trust\u2019",
     "Guterres, Banga and Gulf leaders open talks.",
     "QNA \u00b7 Euronews", "OFFICIAL", "24TH DOHA"),
    ("VENEZUELA \u00b7 POLITICS",
     "Gonz\u00e1lez & Machado rally at Coromoto",
     "Gonz\u00e1lez joins Machado at Coromoto after exile.",
     "El Pa\u00eds \u00b7 RTVE", "TODAY", "GUANARE"),
    ("NIGERIA \u00b7 VIOLENCE",
     "Armed men kill at least 30 in Plateau villages",
     "Raids on farming villages; thousands flee.",
     "Al Jazeera \u00b7 AFP", "REPORTED", "30+ KILLED"),
    ("ENGLAND \u00b7 SPORT",
     "Chelsea beat 10-man Liverpool 3-0",
     "Caicedo, Emegha, Estevao score; Barcola sent off.",
     "Al Jazeera \u00b7 Reuters", "CONFIRMED", "3-0"),
    ("UAE \u00b7 FORMULA 1",
     "Hadjar takes first F1 pole in Abu Dhabi",
     "Red Bull's Hadjar beats Antonelli by a tenth in Q3.",
     "F1 \u00b7 Reuters", "CONFIRMED", "MAIDEN POLE"),
    ("IRAN \u00b7 GULF WAR",
     "Iran says 5 tankers exploded at sea",
     "IRGC says five tankers caught fire; unverified.",
     "IRGC \u00b7 AP", "CLAIM", "5 TANKERS"),
    ("SAUDI ARABIA \u00b7 DEFENCE",
     "Houthis target Riyadh a third night",
     "Coalition downed a missile and a drone bound for Riyadh.",
     "Reuters \u00b7 Al Jazeera", "CONFIRMED", "3RD NIGHT"),
]
# (tag, text, source) — 18 more, all dated 5 Dec 2026
ALSO = [
    ("BOLIVIA \u00b7 UNREST", "Diesel-subsidy strike hits day six", "EL DEBER"),
    ("ITALY \u00b7 EUROPE", "Meloni keynotes Atreju rally in Rome", "AGI"),
    ("CHINA \u00b7 SPACE", "Tianwen-2 samples asteroid Kamo'oalewa", "SPACENEWS"),
    ("INDIA \u00b7 SEC", "Modi at 61st DGP-IGP summit, Tirupati", "THE HINDU"),
    ("US \u00b7 NBA", "NBA Cup QFs: Spurs, Hawks advance", "NBA"),
    ("US \u00b7 POLITICS", "Trump names Waltz press secretary", "NPR"),
    ("US \u00b7 TECH", "OpenAI, Anthropic calm encryption fears", "AXIOS"),
    ("US \u00b7 ICE", "ICE officer shoots man in San Antonio", "AXIOS"),
    ("SYRIA \u00b7 DIPLOMACY", "Al-Sharaa: 3m returnees, 2m homes", "MADAR"),
    ("UN \u00b7 DIPLOMACY", "Guterres urges UNSC reform", "SANA"),
    ("IRAN \u00b7 WAR", "Tehran: war with US \u2018volatile\u2019", "AP"),
    ("CHINA \u00b7 FUJIAN", "26 die in Fujian tunnel truck fire", "CCTV"),
    ("WORLD \u00b7 MARKETS", "Bitcoin crashes below $42,000", "CNBC AWAAZ"),
    ("AUSTRALIA \u00b7 WEATHER", "Heatwave keeps bushfire risk high", "REUTERS"),
    ("GREECE \u00b7 CYBER", "Cyber-attack takes tax portal offline", "BBC"),
    ("NAURU \u00b7 HEALTH", "Nauru orders HIV tests via Fiji", "AFP"),
    ("UGANDA \u00b7 CRASH", "Bus-taxi crash kills 10 in Kassanda", "MONITOR"),
    ("AFGHANISTAN \u00b7 DISASTER", "Landslide kills 3 in Kunar", "XINHUA"),
]
NUMBERS = [
    ("12", "killed in Russian\nattacks on Ukraine"),
    ("30+", "killed in Nigeria\nPlateau attacks"),
    ("8", "hostages killed\nat Reko Diq mine"),
    ("1.1M+", "Gambia voters,\npresidential poll"),
    ("5", "tankers Iran\nsays exploded"),
    ("65 yrs", "since last US\nmilitary execution"),
]
TIMELINE = [
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea\u2013Liverpool"),
    ("17:00", "Gambia polls close"),
    ("19:00", "Fort Hood execution (1 p.m. CT)"),
]
DATECHECK = ("Cuba leaflet plane (4 Dec) \u00b7 Billie Holiday pardon (4 Dec) \u00b7 Lebanon grenade attack (4 Dec) \u00b7 "
             "Sarov nuclear blast, 5 dead (4 Dec) \u00b7 Bolton 6-mo sentence (4 Dec) \u00b7 US payrolls \u22126k (4 Dec) \u00b7 "
             "US F-16 down near Hormuz (4 Dec) \u00b7 KZN gales (4 Dec) \u00b7 Sydney 40\u00b0C peak (4 Dec)")

# ------------------------------------------------------------------- scenes
# Each scene is a small hand-drawn vector picture in a (x, y, w, h) box.

def scene_gambia(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(233, 224, 203))
    # Gambian flag stripes across the top
    for i, c in enumerate([(206, 17, 38), (255, 255, 255), (0, 47, 108), (0, 122, 61)]):
        dr.rectangle([x, y + i * 5, x + w, y + i * 5 + 5], fill=c)
    # ballot box
    bx, by, bw, bh = x + 30, y + 34, 74, 46
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(250, 248, 240), outline=INK, width=2)
    dr.rectangle([bx - 6, by - 8, bx + bw + 6, by + 2], fill=(60, 60, 66))
    dr.rectangle([bx + 26, by - 8, bx + 48, by + 2], fill=(18, 18, 20))
    dr.polygon([(bx + 34, by - 22), (bx + 40, by - 22), (bx + 37, by - 8)], fill=(255, 255, 255))
    # voters: simple silhouettes
    for i, vx in enumerate([x + 150, x + 185, x + 220, x + 255]):
        dr.ellipse([vx, y + 40, vx + 16, y + 56], fill=(40, 40, 48))
        dr.polygon([(vx - 4, y + h), (vx + 20, y + h), (vx + 16, y + 58), (vx, y + 58)], fill=(40, 40, 48))
    dr.ellipse([x + 8, y + 38, x + 26, y + 54], fill=(60, 60, 66))
    dr.rectangle([x + 6, y + 56, x + 28, y + h], fill=(60, 60, 66))
    text(dr, (x + 8, y + 62), "IEC", SANS_B(11), (255, 255, 255))


def scene_forthood(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(24, 32, 56))
    # dusk sun
    dr.ellipse([x + w - 78, y + 12, x + w - 38, y + 52], fill=(232, 148, 60))
    # courthouse: pediment + columns
    cx, cy = x + 26, y + 28
    dr.polygon([(cx - 6, cy), (cx + 118, cy), (cx + 56, cy - 18)], fill=(214, 204, 182))
    dr.rectangle([cx, cy, cx + 112, cy + 8], fill=(214, 204, 182))
    for i in range(5):
        px = cx + 10 + i * 22
        dr.rectangle([px, cy + 8, px + 9, cy + 48], fill=(232, 224, 205))
    dr.rectangle([cx - 4, cy + 48, cx + 116, cy + 54], fill=(214, 204, 182))
    # US flag
    fx = x + w - 34
    dr.rectangle([fx, y + 26, fx + 3, y + h], fill=(120, 120, 120))
    for i, c in enumerate([(178, 34, 34), (255, 255, 255)] * 4):
        dr.rectangle([fx + 3, y + 26 + i * 5, fx + 33, y + 26 + i * 5 + 5], fill=c)
    dr.rectangle([fx + 3, y + 26, fx + 15, y + 44], fill=(30, 50, 110))


def scene_ukraine(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(16, 22, 40))
    # dark city blocks, a few lit windows
    import random as _r
    rnd = _r.Random(5)
    bx = x + 8
    while bx < x + w - 30:
        bw = rnd.randint(22, 40)
        bh = rnd.randint(24, 52)
        dr.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(34, 44, 66))
        for wy in range(y + h - bh + 6, y + h - 6, 10):
            for wx in range(bx + 5, bx + bw - 5, 11):
                if rnd.random() < 0.35:
                    dr.rectangle([wx, wy, wx + 4, wy + 5], fill=(240, 200, 90))
        bx += bw + 6
    # power pylon + lightning
    px = x + w - 78
    dr.polygon([(px, y + 14), (px + 34, y + 14), (px + 26, y + h - 8), (px + 8, y + h - 8)], outline=(220, 220, 210), width=2)
    dr.line([(px + 4, y + 30), (px + 30, y + 30)], fill=(220, 220, 210), width=2)
    dr.line([(px + 8, y + 48), (px + 26, y + 48)], fill=(220, 220, 210), width=2)
    dr.polygon([(x + 128, y + 8), (x + 118, y + 30), (x + 128, y + 30), (x + 118, y + 52), (x + 136, y + 24), (x + 126, y + 24)], fill=(250, 210, 60))


def scene_riyadh(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(18, 26, 48))
    for sx, sy in [(x + 20, y + 10), (x + 70, y + 22), (x + 150, y + 8), (x + 210, y + 18)]:
        dr.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
    # missile arc
    pts = []
    for t in range(0, 101, 5):
        px = x + 12 + t * (w - 40) / 100
        py = y + h - 26 - 46 * math.sin(math.pi * t / 100)
        pts.append((px, py))
    dr.line(pts, fill=(250, 190, 80), width=3)
    dr.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4], fill=(255, 220, 120))
    # skyline
    for bx, bw, bh in [(x + 10, 34, 26), (x + 52, 26, 40), (x + 86, 30, 30), (x + 160, 36, 44), (x + 204, 30, 28)]:
        dr.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(44, 56, 84))
        for wy in range(y + h - bh + 6, y + h - 4, 9):
            dr.rectangle([bx + 5, wy, bx + 9, wy + 4], fill=(240, 200, 90))


def scene_mine(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 196, 158))
    # mountains
    dr.polygon([(x, y + h), (x + 60, y + 12), (x + 120, y + h)], fill=(150, 128, 92))
    dr.polygon([(x + 70, y + h), (x + 150, y + 6), (x + 235, y + h)], fill=(120, 100, 72))
    dr.polygon([(x + 138, y + 18), (x + 150, y + 6), (x + 162, y + 18)], fill=(250, 248, 240))
    # mine entrance + truck
    dr.rectangle([x + 14, y + h - 30, x + 66, y + h], fill=(60, 50, 40))
    dr.polygon([(x + 24, y + h - 22), (x + 56, y + h - 22), (x + 40, y + h - 6)], fill=(20, 16, 12))
    dr.rectangle([x + 170, y + h - 26, x + 218, y + h - 12], fill=(178, 34, 34))
    dr.rectangle([x + 218, y + h - 22, x + 232, y + h - 12], fill=(178, 34, 34))
    dr.ellipse([x + 178, y + h - 12, x + 188, y + h - 2], fill=(20, 20, 20))
    dr.ellipse([x + 206, y + h - 12, x + 216, y + h - 2], fill=(20, 20, 20))


def scene_tunnel(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(30, 30, 36))
    # tunnel mouth
    dr.pieslice([x + 40, y + 2, x + w - 40, y + h + 26], 180, 360, fill=(96, 88, 78))
    dr.pieslice([x + 58, y + 14, x + w - 58, y + h + 22], 180, 360, fill=(16, 14, 12))
    # flames
    cx = x + w // 2
    dr.polygon([(cx - 26, y + h), (cx - 10, y + 22), (cx, y + 40), (cx + 12, y + 18), (cx + 26, y + h)], fill=(232, 110, 30))
    dr.polygon([(cx - 14, y + h), (cx - 4, y + 38), (cx + 4, y + 52), (cx + 14, y + h)], fill=(250, 200, 60))
    # road lines
    dr.line([(x + 10, y + h - 4), (x + w - 10, y + h - 4)], fill=(220, 200, 60), width=2)


def scene_plane(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(196, 214, 228))
    # runway
    dr.rectangle([x, y + h - 16, x + w, y + h], fill=(90, 90, 96))
    for i in range(8):
        dr.rectangle([x + 10 + i * 30, y + h - 9, x + 26 + i * 30, y + h - 7], fill=(255, 255, 255))
    # plane silhouette
    px, py = x + 30, y + 18
    dr.ellipse([px, py, px + 150, py + 20], fill=(255, 255, 255))
    dr.polygon([(px + 150, py + 4), (px + 185, py + 10), (px + 150, py + 16)], fill=(255, 255, 255))
    dr.polygon([(px + 60, py + 16), (px + 84, py + 34), (px + 96, py + 16)], fill=(220, 60, 50))
    dr.polygon([(px + 118, py), (px + 132, py - 12), (px + 142, py)], fill=(220, 60, 50))
    # red halt sign
    sx, sy = x + w - 46, y + 8
    dr.ellipse([sx, sy, sx + 34, sy + 34], fill=(178, 34, 34))
    dr.rectangle([sx + 6, sy + 14, sx + 28, sy + 20], fill=(255, 255, 255))


def scene_bitcoin(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(22, 28, 44))
    # grid
    for gy in range(y + 8, y + h - 6, 12):
        dr.line([(x + 8, gy), (x + w - 8, gy)], fill=(44, 54, 78), width=1)
    # falling red line
    pts = [(x + 12, y + 12), (x + 60, y + 18), (x + 105, y + 16), (x + 150, y + 30), (x + 195, y + 44), (x + w - 12, y + 52)]
    dr.line(pts, fill=(232, 60, 60), width=3)
    for px, py in pts:
        dr.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 120, 120))
    # coin
    cx, cy, r = x + w - 42, y + h - 26, 17
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 170, 50), outline=(255, 220, 120), width=2)
    text(dr, (cx, cy), "B", SERIF(22), (120, 70, 10), anchor="mm")


def scene_doha(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(232, 222, 198))
    # dome + towers
    dr.rectangle([x + 16, y + h - 34, x + w - 16, y + h], fill=(120, 90, 60))
    dr.pieslice([x + w // 2 - 34, y + 6, x + w // 2 + 34, y + 40], 180, 360, fill=(150, 116, 76))
    dr.rectangle([x + w // 2 - 2, y + 2, x + w // 2 + 2, y + 10], fill=(150, 116, 76))
    for bx, bw, bh in [(x + 8, 16, 44), (x + w - 26, 16, 50)]:
        dr.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(90, 70, 50))
    # flags
    for fx, c in [(x + 30, (139, 22, 60)), (x + w - 46, (0, 122, 61))]:
        dr.rectangle([fx, y + 18, fx + 2, y + 44], fill=(80, 80, 80))
        dr.polygon([(fx + 2, y + 18), (fx + 20, y + 23), (fx + 2, y + 28)], fill=c)


def scene_rally(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
    # basilica silhouette
    dr.rectangle([x + 20, y + 20, x + 96, y + h - 8], fill=(140, 110, 80))
    dr.polygon([(x + 46, y + 20), (x + 70, y + 6), (x + 94, y + 20)], fill=(140, 110, 80))
    dr.rectangle([x + 112, y + 32, x + 150, y + h - 8], fill=(160, 132, 100))
    # crowd
    for i, vx in enumerate(range(x + 158, x + w - 14, 18)):
        dr.ellipse([vx, y + h - 20, vx + 11, y + h - 9], fill=(52, 52, 60))
        dr.polygon([(vx - 2, y + h - 2), (vx + 13, y + h - 2), (vx + 11, y + h - 10), (vx, y + h - 10)], fill=(52, 52, 60))
    # small flags
    for fx in [x + 170, x + 206]:
        dr.rectangle([fx, y + h - 38, fx + 2, y + h - 22], fill=(90, 90, 90))
        dr.polygon([(fx + 2, y + h - 38), (fx + 16, y + h - 33), (fx + 2, y + h - 28)], fill=(220, 180, 40))


def scene_heat(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(246, 226, 178))
    # sun
    sx, sy = x + 34, y + 22
    dr.ellipse([sx - 15, sy - 15, sx + 15, sy + 15], fill=(240, 120, 30))
    for a in range(0, 360, 45):
        ax = sx + 21 * math.cos(math.radians(a))
        ay = sy + 21 * math.sin(math.radians(a))
        bx = sx + 27 * math.cos(math.radians(a))
        by = sy + 27 * math.sin(math.radians(a))
        dr.line([(ax, ay), (bx, by)], fill=(240, 120, 30), width=3)
    # dry hills
    dr.polygon([(x, y + h), (x + 70, y + h - 26), (x + 140, y + h)], fill=(200, 160, 100))
    dr.polygon([(x + 90, y + h), (x + 170, y + h - 20), (x + w, y + h)], fill=(180, 140, 88))
    # thermometer
    tx = x + w - 34
    dr.rounded_rectangle([tx, y + 10, tx + 12, y + h - 16], radius=6, fill=(255, 255, 255), outline=INK, width=2)
    dr.ellipse([tx - 5, y + h - 24, tx + 17, y + h - 2], fill=(178, 34, 34))
    dr.rectangle([tx + 4, y + 26, tx + 8, y + h - 14], fill=(178, 34, 34))


def scene_gaza(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(170, 196, 222))
    # rain streaks
    for rx in range(x + 8, x + w - 4, 16):
        dr.line([(rx, y + 4), (rx - 4, y + 16)], fill=(120, 150, 190), width=2)
        dr.line([(rx + 6, y + 20), (rx + 2, y + 32)], fill=(120, 150, 190), width=2)
    # flooded tents: triangles in standing water
    dr.rectangle([x, y + h - 18, x + w, y + h], fill=(90, 120, 160))
    for tx in [x + 14, x + 66, x + 118, x + 168]:
        dr.polygon([(tx, y + h - 18), (tx + 22, y + 34), (tx + 44, y + h - 18)], fill=(232, 222, 198))
        dr.polygon([(tx + 22, y + 34), (tx + 26, y + 40), (tx + 18, y + 40)], fill=(200, 180, 140))
    # ripple lines
    for ry in [y + h - 10, y + h - 5]:
        dr.line([(x + 10, ry), (x + w - 10, ry)], fill=(200, 220, 240), width=1)


def scene_chelsea(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(30, 90, 50))
    # pitch stripes
    for i in range(6):
        if i % 2 == 0:
            dr.rectangle([x + i * w // 6, y, x + (i + 1) * w // 6, y + h], fill=(38, 105, 60))
    # goal + ball
    dr.rectangle([x + 14, y + 12, x + 60, y + 12], fill=(255, 255, 255))
    dr.rectangle([x + 14, y + 12, x + 14, y + 36], fill=(255, 255, 255))
    dr.rectangle([x + 60, y + 12, x + 60, y + 36], fill=(255, 255, 255))
    dr.ellipse([x + w - 52, y + h - 34, x + w - 32, y + h - 14], fill=(255, 255, 255), outline=INK, width=1)
    # scoreboard "3-0"
    dr.rectangle([x + w // 2 - 34, y + 6, x + w // 2 + 34, y + 26], fill=(16, 24, 40))
    text(dr, (x + w // 2, y + 16), "3-0", SANS_B(14), (255, 255, 255), anchor="mm")


def scene_greek(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(24, 32, 52))
    # monitor / terminal
    dr.rectangle([x + 30, y + 10, x + w - 30, y + h - 16], fill=(10, 16, 28), outline=(120, 140, 170), width=2)
    dr.line([(x + 44, y + 20), (x + w - 44, y + 20)], fill=(80, 200, 120), width=2)
    dr.line([(x + 44, y + 28), (x + w - 70, y + 28)], fill=(80, 200, 120), width=2)
    dr.line([(x + 44, y + 36), (x + w - 90, y + 36)], fill=(80, 200, 120), width=2)
    # red warning triangle
    cx, cy = x + w // 2, y + h - 26
    dr.polygon([(cx, cy - 10), (cx + 12, cy + 8), (cx - 12, cy + 8)], fill=(232, 60, 60))
    text(dr, (cx, cy + 1), "!", SANS_B(11), (255, 255, 255), anchor="mm")


def scene_iran(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(40, 60, 90))
    # sea
    dr.rectangle([x, y + h - 22, x + w, y + h], fill=(24, 44, 70))
    # tanker silhouettes
    for tx, tw in [(x + 12, 70), (x + 96, 60), (x + 164, 54)]:
        dr.rectangle([tx, y + h - 34, tx + tw, y + h - 22], fill=(30, 30, 36))
        dr.rectangle([tx + tw - 18, y + h - 44, tx + tw - 8, y + h - 34], fill=(30, 30, 36))
    # flames + smoke
    for fx, fy in [(x + 40, y + 12), (x + 120, y + 8), (x + 185, y + 14)]:
        dr.polygon([(fx - 10, fy + 18), (fx - 2, fy), (fx + 4, fy + 10), (fx + 10, fy + 18)], fill=(232, 110, 30))
        dr.ellipse([fx - 6, fy - 10, fx + 8, fy + 2], fill=(90, 90, 100))


def scene_nauru(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(150, 200, 220))
    # island: sand strip + palm
    dr.ellipse([x + 20, y + h - 22, x + w - 20, y + h + 6], fill=(232, 214, 160))
    dr.rectangle([x + 60, y + 22, x + 64, y + h - 20], fill=(120, 90, 60))
    for a, l in [(200, 26), (250, 24), (290, 26), (340, 24)]:
        ex = x + 62 + l * math.cos(math.radians(a))
        ey = y + 24 + l * math.sin(math.radians(a)) * 0.5
        dr.line([(x + 62, y + 24), (ex, ey)], fill=(0, 122, 61), width=3)
    # test tube
    tx = x + w - 44
    dr.rectangle([tx, y + 14, tx + 14, y + h - 26], fill=(255, 255, 255), outline=INK, width=1)
    dr.rectangle([tx + 2, y + h - 36, tx + 12, y + h - 28], fill=(178, 34, 34))


def scene_nigeria(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(200, 170, 120))
    # dry savanna + village huts
    dr.polygon([(x, y + h), (x + 60, y + h - 18), (x + 120, y + h)], fill=(170, 140, 90))
    dr.polygon([(x + 100, y + h), (x + 170, y + h - 14), (x + w, y + h)], fill=(150, 122, 78))
    for hx in [x + 24, x + 96, x + 160]:
        dr.polygon([(hx, y + h - 16), (hx + 20, y + h - 38), (hx + 40, y + h - 16)], fill=(120, 85, 50))
        dr.rectangle([hx + 6, y + h - 16, hx + 34, y + h - 6], fill=(140, 100, 60))
    # sun + smoke column
    dr.ellipse([x + w - 40, y + 8, x + w - 16, y + 32], fill=(240, 120, 30))
    dr.ellipse([x + 30, y + 10, x + 44, y + 24], fill=(90, 90, 100))
    dr.ellipse([x + 34, y + 4, x + 52, y + 20], fill=(110, 110, 118))


def scene_f1(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(20, 24, 48))
    # night circuit: track curve + floodlights
    dr.arc([x - 30, y + h - 40, x + w + 30, y + h + 60], 180, 360, fill=(255, 255, 255), width=3)
    dr.arc([x + 20, y + h - 20, x + w - 20, y + h + 40], 180, 360, fill=(255, 220, 60), width=2)
    # floodlight poles
    for fx in [x + 24, x + w // 2, x + w - 24]:
        dr.rectangle([fx, y + 8, fx + 3, y + 30], fill=(180, 180, 190))
        dr.ellipse([fx - 4, y + 4, fx + 7, y + 14], fill=(255, 240, 160))
    # race car silhouette
    cx, cy = x + w // 2 - 40, y + h - 34
    dr.rectangle([cx, cy, cx + 80, cy + 10], fill=(220, 40, 40))
    dr.polygon([(cx + 20, cy), (cx + 34, cy - 10), (cx + 56, cy - 10), (cx + 62, cy)], fill=(220, 40, 40))
    dr.ellipse([cx + 10, cy + 6, cx + 22, cy + 18], fill=(20, 20, 20))
    dr.ellipse([cx + 58, cy + 6, cx + 70, cy + 18], fill=(20, 20, 20))
    # chequered flag
    fx = x + w - 30
    dr.rectangle([fx, y + 20, fx + 2, y + 44], fill=(200, 200, 200))
    for r in range(2):
        for c in range(2):
            dr.rectangle([fx + 2 + c * 7, y + 20 + r * 7, fx + 9 + c * 7, y + 27 + r * 7],
                         fill=(255, 255, 255) if (r + c) % 2 == 0 else (20, 20, 20))


SCENES = [scene_ukraine, scene_forthood, scene_gambia, scene_mine, scene_gaza,
          scene_plane, scene_doha, scene_rally, scene_nigeria, scene_chelsea,
          scene_f1, scene_iran, scene_riyadh]

# ------------------------------------------------------------------- layout
M = 16
CW = 992  # content width


def draw_header():
    d.rectangle([0, 0, W, 116], fill=NAVY)
    text(d, (M, 10), "THE WORLD IN ONE DAY", SANS_B(13), GOLD)
    text(d, (W - M, 11), "29 SOURCED STORIES \u00b7 6 CONTINENTS \u00b7 ALL 5 DEC 2026 \u00b7 UTC",
         SANS_B(11), (200, 205, 220), anchor="ra")
    text(d, (M, 30), "Saturday 5 December 2026", SERIF(52), (255, 255, 255))
    text(d, (M, 94), "Gambia votes \u00b7 Fort Hood execution carried out \u00b7 Ukraine power cuts \u00b7 "
                      "SpiceJet halts flights \u2014 all dated 5 Dec", SANS(14), (205, 210, 225))


def draw_timeline(y):
    text(d, (M, y + 4), "THE DAY IN UTC", SANS_B(11), RED)
    x = M + 118
    for t, label in TIMELINE:
        text(d, (x, y + 4), t, SANS_B(12), RED)
        x += d.textlength(t, font=SANS_B(12)) + 6
        text(d, (x, y + 4), label, SANS(12), INK)
        x += d.textlength(label, font=SANS(12)) + 22
    d.line([(M, y + 24), (W - M, y + 24)], fill=LINE, width=1)
    return y + 30


def draw_numbers(y):
    text(d, (M, y + 2), "SATURDAY", SANS_B(12), RED)
    text(d, (M, y + 18), "IN NUMBERS", SANS_B(12), RED)
    text(d, (M, y + 34), "story no. in red", SANS(9), GREY)
    x0 = M + 108
    colw = (CW - 108) / 6
    for i, (num, cap) in enumerate(NUMBERS):
        x = x0 + i * colw
        if i:
            d.line([(x - 6, y + 2), (x - 6, y + 52)], fill=LINE, width=1)
        text(d, (x, y), num, SERIF(27), DARKRED)
        yy = y + 32
        for line in cap.split("\n"):
            text(d, (x, yy), line, SANS(10), (60, 60, 60))
            yy += 12
    return y + 58


def draw_big_card(x, y, w, h, idx, data):
    kicker, headline, body, why, sources, status, tag = data
    rrect(d, [x, y, x + w, y + h], 4, fill=CARD_BG, outline=LINE, width=1)
    # scene
    SCENES[idx](d, x + 1, y + 1, w - 2, 84)
    # number badge
    bx, by = x + 8, y + 8
    d.ellipse([bx, by, bx + 26, by + 26], fill=RED)
    text(d, (bx + 13, by + 13), str(idx + 1), SANS_B(14), (255, 255, 255), anchor="mm")
    # scene tag, top right
    f = SANS_B(9)
    tw = d.textlength(tag, font=f) + 12
    rrect(d, [x + w - tw - 8, y + 10, x + w - 8, y + 27], 3, fill=RED)
    text(d, (x + w - tw - 8 + 6, y + 14), tag, f, (255, 255, 255))
    cy = y + 92
    text(d, (x + 10, cy), kicker, SANS_B(11), RED)
    cy += 15
    for line in wrap(d, headline, SERIF(18), w - 20):
        text(d, (x + 10, cy), line, SERIF(18), INK)
        cy += 21
    cy += 2
    for line in wrap(d, body, SANS(11), w - 20):
        text(d, (x + 10, cy), line, SANS(11), (40, 40, 40))
        cy += 14
    # WHY IT MATTERS
    why_lines = wrap(d, why, SANS(10.5), w - 26)
    wh = 15 + 12 * len(why_lines)
    wy = cy + 4
    rrect(d, [x + 10, wy, x + w - 10, wy + wh], 3, fill=WHY_BG)
    text(d, (x + 16, wy + 3), "WHY IT MATTERS", SANS_B(9), RED)
    yy = wy + 15
    for line in why_lines:
        text(d, (x + 16, yy), line, SANS(10.5), (60, 30, 25))
        yy += 12
    # footer
    text(d, (x + 10, y + h - 20), sources, SANS(9.5), GREY)
    bg = {"CONFIRMED": GREEN, "OFFICIAL": NAVY2, "TODAY": (110, 60, 140), "REPORTED": (170, 120, 20), "CLAIM": (110, 110, 110)}[status]
    fw = d.textlength(status, font=SANS_B(10)) + 14
    rrect(d, [x + w - fw - 10, y + h - 22, x + w - 10, y + h - 5], 8, fill=bg)
    text(d, (x + w - fw - 10 + 7, y + h - 19), status, SANS_B(10), (255, 255, 255))


def draw_small_card(x, y, w, h, idx, data):
    kicker, headline, body, sources, status, tag = data
    rrect(d, [x, y, x + w, y + h], 4, fill=CARD_BG, outline=LINE, width=1)
    SCENES[idx](d, x + 1, y + 1, w - 2, 52)
    bx, by = x + 6, y + 6
    d.ellipse([bx, by, bx + 22, by + 22], fill=RED)
    text(d, (bx + 11, by + 11), str(idx + 1), SANS_B(12), (255, 255, 255), anchor="mm")
    f = SANS_B(8)
    tw = d.textlength(tag, font=f) + 10
    rrect(d, [x + w - tw - 6, y + 8, x + w - 6, y + 23], 3, fill=RED)
    text(d, (x + w - tw - 6 + 5, y + 11), tag, f, (255, 255, 255))
    cy = y + 58
    text(d, (x + 8, cy), kicker, SANS_B(9.5), RED)
    cy += 13
    for line in wrap(d, headline, SERIF(13), w - 16):
        text(d, (x + 8, cy), line, SERIF(13), INK)
        cy += 15
    cy += 1
    for line in wrap(d, body, SANS(10), w - 16):
        text(d, (x + 8, cy), line, SANS(10), (45, 45, 45))
        cy += 12
    text(d, (x + 8, y + h - 16), sources, SANS(8.5), GREY)
    bg = {"CONFIRMED": GREEN, "OFFICIAL": NAVY2, "TODAY": (110, 60, 140), "REPORTED": (170, 120, 20), "CLAIM": (110, 110, 110)}[status]
    fw = d.textlength(status, font=SANS_B(9)) + 12
    rrect(d, [x + w - fw - 8, y + h - 18, x + w - 8, y + h - 4], 7, fill=bg)
    text(d, (x + w - fw - 8 + 6, y + h - 15), status, SANS_B(9), (255, 255, 255))

# ------------------------------------------------------------------- map
CONTINENTS = [
    # N America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 72), (-80, 70), (-60, 60), (-55, 47), (-70, 42),
     (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-100, 18), (-110, 23), (-125, 40), (-150, 60)],
    # S America
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10), (-40, -20), (-50, -30),
     (-60, -40), (-70, -50), (-75, -40), (-80, -20), (-80, -5)],
    # Europe
    [(-10, 36), (-5, 44), (0, 50), (5, 55), (10, 57), (18, 56), (25, 60), (30, 65), (35, 68),
     (40, 65), (30, 60), (25, 55), (20, 45), (15, 40), (10, 38), (0, 36)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15), (50, 10),
     (45, 0), (40, -10), (35, -20), (30, -30), (20, -35), (15, -25), (12, -15), (10, -5), (0, 5), (-8, 5)],
    # Asia
    [(40, 70), (60, 72), (90, 75), (120, 73), (150, 70), (170, 66), (180, 60), (160, 55), (140, 45),
     (130, 40), (120, 35), (110, 25), (100, 20), (90, 15), (80, 10), (75, 20), (65, 25), (55, 30), (45, 35), (40, 45), (40, 60)],
    # Australia
    [(113, -22), (125, -15), (135, -12), (145, -15), (150, -22), (150, -30), (145, -38), (135, -35), (125, -32), (115, -32)],
]
PINS = [(32, 49), (-97.7, 31.1), (-16, 13), (62, 29), (34.5, 31.5), (77, 28),
        (51.5, 25.3), (-69.5, 9.5), (9, 10), (-0.13, 51.5), (54.4, 24.4),
        (56.5, 26.5), (46.7, 24.6)]


def draw_map_panel(x, y, w, h):
    rrect(d, [x, y, x + w, y + h], 4, fill=CARD_BG, outline=LINE, width=1)
    text(d, (x + 10, y + 8), "WHERE IT HAPPENED", SANS_B(11), RED)
    text(d, (x + w - 10, y + 9), "PINS 1\u201313", SANS_B(9), GREY, anchor="ra")
    mx0, my0, mx1, my1 = x + 8, y + 28, x + w - 8, y + h - 10

    def proj(lon, lat):
        px = mx0 + (lon + 170) / 360 * (mx1 - mx0)
        py = my0 + (75 - lat) / 130 * (my1 - my0)
        return px, py

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=TAN, outline=TAN_D)
    for i, (lon, lat) in enumerate(PINS):
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        text(d, (px, py), str(i + 1), SANS_B(8), (255, 255, 255), anchor="mm")
    text(d, (x + 10, y + h - 12), "All 6 inhabited continents \u2014 pins match stories 1\u201313",
         SANS(8.5), GREY)


def draw_also_panel(x, y, w, h):
    rrect(d, [x, y, x + w, y + h], 4, fill=NAVY, outline=NAVY, width=1)
    text(d, (x + 12, y + 8), "ALSO ON SATURDAY 5 DECEMBER \u2014 18 MORE", SANS_B(11), (255, 255, 255))
    text(d, (x + w - 12, y + 9), "ALL DATED 5 DEC \u00b7 SOURCED", SANS_B(9), (170, 180, 200), anchor="ra")
    colw = (w - 24) / 2
    for i, (tag, item, src) in enumerate(ALSO):
        col = i % 2
        row = i // 2
        ix = x + 12 + col * colw
        iy = y + 26 + row * 13
        f_tag = SANS_B(9)
        tw = d.textlength(tag, font=f_tag)
        text(d, (ix, iy), tag, f_tag, GOLD)
        rest = colw - tw - 12
        s = item
        while s and d.textlength(s + "\u2026", font=SANS(9.5)) > rest:
            s = s[:-1]
        if s != item:
            s += "\u2026"
        text(d, (ix + tw + 6, iy), s, SANS(9.5), (235, 235, 235))


def draw_datecheck(y, h):
    d.rectangle([0, y, W, y + h], fill=NAVY)
    text(d, (M, y + 7), "DATE CHECK \u2014 NOT 5 DECEMBER, SO LEFT OUT:", SANS_B(11), GOLD)
    lines = wrap(d, DATECHECK, SANS(10.5), W - 2 * M)
    yy = y + 22
    for line in lines:
        text(d, (M, yy), line, SANS(10.5), (210, 215, 228))
        yy += 13


def draw_legend(y):
    text(d, (M, y), "CONFIRMED  2+ outlets   \u00b7   OFFICIAL  court / agency / data   \u00b7   TODAY  scheduled 5 Dec   \u00b7   "
                    "All 29 items dated Sat 5 Dec 2026 (any time zone)   \u00b7   Original editorial vector art, not photos",
         SANS(9.5), GREY)


# ------------------------------------------------------------------- build
draw_header()
y = draw_timeline(122)
y = draw_numbers(y + 6)
big_y = y + 8
big_w = (CW - 16) // 3
for i, data in enumerate(BIG):
    draw_big_card(M + i * (big_w + 8), big_y, big_w, 258, i, data)
small_y1 = big_y + 258 + 8
small_w = (CW - 32) // 5
for j in range(5):
    draw_small_card(M + j * (small_w + 8), small_y1, small_w, 148, 3 + j, SMALL[j])
small_y2 = small_y1 + 148 + 8
for j in range(5):
    draw_small_card(M + j * (small_w + 8), small_y2, small_w, 148, 8 + j, SMALL[5 + j])
bot_y = small_y2 + 148 + 8
draw_map_panel(M, bot_y, 302, 150)
draw_also_panel(M + 310, bot_y, 682, 150)
draw_datecheck(bot_y + 158, 46)
draw_legend(bot_y + 158 + 52)

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
