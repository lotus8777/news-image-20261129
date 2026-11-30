#!/usr/bin/env python3
"""Draw the 29 November 2026 broadsheet poster (1024x1024, deterministic).

Dense newspaper front page in the style of recent make.fun news-image
winners: serif masthead, stat band, UTC timeline, 13 illustrated story
cards, a world map with numbered pins, ~30 one-line briefs, a date-check
box and a verification-tag legend. PIL shapes and text only; no network,
no randomness, so two runs produce byte-identical PNGs.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 14

PAPER = (250, 246, 236)
INK = (26, 26, 26)
NAVY = (22, 50, 79)
NAVY_DARK = (13, 32, 52)
RED = (179, 35, 42)
RED_DARK = (143, 26, 33)
GOLD = (201, 162, 39)
CREAM = (250, 246, 236)
GRAY = (110, 106, 96)
HAIRLINE = (190, 182, 164)
CARD_BG = (255, 253, 248)
SKY = (168, 205, 226)
SKY_DEEP = (52, 84, 122)
GROUND = (196, 178, 140)
GREEN = (46, 125, 50)
BLUE = (21, 101, 192)
AMBER = (214, 132, 0)
PURPLE = (106, 63, 160)

TAG_COLORS = {
    "OFFICIAL": GREEN,
    "CONFIRMED": BLUE,
    "REPORTED": AMBER,
    "CLAIM": PURPLE,
}

FDIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FDIR}/dejavu/DejaVuSerif-Bold.ttf"
SERIF = f"{FDIR}/dejavu/DejaVuSerif.ttf"
SANS = f"{FDIR}/noto/NotoSans-Regular.ttf"
SANS_B = f"{FDIR}/noto/NotoSans-Bold.ttf"
SANS_I = f"{FDIR}/noto/NotoSans-Italic.ttf"
COND = f"{FDIR}/noto/NotoSans-Condensed.ttf"
COND_B = f"{FDIR}/noto/NotoSans-CondensedBold.ttf"
COND_I = f"{FDIR}/noto/NotoSans-CondensedItalic.ttf"
SCOND = f"{FDIR}/noto/NotoSans-SemiCondensed.ttf"
SCOND_B = f"{FDIR}/noto/NotoSans-SemiCondensedBold.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def fit_font(draw, s, path, size, max_w, min_size=8):
    """Largest font size <= size whose rendered width fits max_w."""
    while size > min_size:
        fnt = font(path, size)
        if text_w(draw, s, fnt) <= max_w:
            return fnt
        size -= 1
    return font(path, min_size)


def wrap(draw, s, fnt, max_w, max_lines=None):
    """Greedy word wrap; returns list of lines (truncated with ellipsis)."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and text_w(draw, last + "…", fnt) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "…"
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def chip(draw, x, y, label, bg, fg=(255, 255, 255), fnt=None, pad_x=5, pad_y=2):
    """Small filled label chip; returns its width."""
    if fnt is None:
        fnt = font(COND_B, 10)
    w = text_w(draw, label, fnt) + pad_x * 2
    h = fnt.size + pad_y * 2
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), label, font=fnt, fill=fg)
    return w


def number_badge(draw, cx, cy, n, r=11):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY_DARK)
    fnt = font(SANS_B, 13 if n < 10 else 11)
    s = str(n)
    tw = text_w(draw, s, fnt)
    draw.text((cx - tw / 2, cy - fnt.size / 2 - 1), s, font=fnt, fill=(255, 255, 255))


# ---------------------------------------------------------------------------
# Poster data (filled in once story verification lands)
# ---------------------------------------------------------------------------

DAY_LINE = "SUN 29 NOV 2026"
SUMMARY = "Spain turns right, Kyiv offers a front-line freeze, and France steal the rugby at the death"

STATS = [
    ("184", "seats for Spain's right bloc"),
    ("40–34", "France beat South Africa"),
    ("6,025", "Ebola deaths in DR Congo"),
    ("3m", "rials to the dollar, Iran first"),
    ("5,280", "US flight delays on Sunday"),
    ("15:42", "UTC: Shenzhou-23 undocks"),
]

TIMELINE = [
    ("03:53", "Long March launch"),
    ("10:37", "Hormuz mine claim"),
    ("15:42", "Shenzhou undocks"),
    ("16:40", "Rugby kicks off"),
    ("18:25", "Winning try"),
    ("21:21", "Shenzhou lands"),
    ("22:00", "Sánchez concedes"),
]

OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
N_REGIONS = 11
N_FIELDS = 20

STORIES = [
    dict(n=1, scene="ballot", scene_label="SNAP ELECTION", kicker="EUROPE · SPAIN", tag="CONFIRMED",
         headline="Spain turns right as PP and Vox win",
         body="PP 132 + Vox 52 = 184 of 350 seats, over the 176 majority. Sánchez concedes after eight years; Feijóo to govern. Turnout above 79%.",
         why="Far right joins national government for the first time since Franco.",
         footer="≈22:00 UTC · Reuters · CNN · The Times", lonlat=(-3.7, 40.4), place="Madrid"),
    dict(n=2, scene="dove", scene_label="FREEZE OFFER", kicker="EUROPE · UKRAINE", tag="CONFIRMED",
         headline="Kyiv offers front-line ceasefire freeze",
         body="Zelenskyy tells Al Jazeera Ukraine will stop where it stands — “a very big compromise” — then go to diplomacy.",
         why="First freeze offer after US-led Abu Dhabi talks stalled.",
         footer="≈15:08 UTC · Al Jazeera · Kyiv Independent", lonlat=(30.5, 50.4), place="Kyiv"),
    dict(n=3, scene="capsule", scene_label="CREW RETURNS", kicker="SPACE · CHINA–PAKISTAN", tag="OFFICIAL",
         headline="First Pakistani in orbit comes home",
         body="Zeeshan Ali undocked 15:42 UTC aboard Shenzhou-23 with Zhang Zhiyuan and Lai Ka-ying; landed Inner Mongolia 21:21 UTC.",
         why="First foreign astronaut to visit China's Tiangong station.",
         footer="CMSA · Xinhua · Reuters", lonlat=(111.0, 41.0), place="Inner Mongolia"),
    dict(n=4, scene="tanker", scene_label="MINES CLAIMED", kicker="MIDDLE EAST · HORMUZ", tag="CLAIM",
         headline="Iran says three tankers hit mines",
         body="IRGC claims two tankers mined early Sunday, a third off Ghanam Island later; no names given, unverified.",
         footer="≈10:37 UTC · ISNA · Al Jazeera", lonlat=(56.3, 26.5), place="Hormuz"),
    dict(n=5, scene="rugby", scene_label="FINAL 40–34", kicker="EUROPE · TWICKENHAM", tag="CONFIRMED",
         headline="France steal it at the death",
         body="Attissogbe's 85th-minute try beats South Africa 40–34 for the first Nations Championship; Ramos 8/8 kicks.",
         footer="≈18:25 UTC · Reuters · CNA", lonlat=(-0.34, 51.45), place="London"),
    dict(n=6, scene="storm", scene_label="5,280 DELAYS", kicker="N. AMERICA · USA", tag="CONFIRMED",
         headline="Storms snarl Thanksgiving return",
         body="5,280 delays, 123 cancellations by Sunday evening; 65 mph gusts, 3m+ TSA screenings expected.",
         footer="≈23:00 UTC · USA TODAY · NWS", lonlat=(-86.0, 36.0), place="Tennessee"),
    dict(n=7, scene="virus", scene_label="6,025 DEAD", kicker="AFRICA · DR CONGO", tag="OFFICIAL",
         headline="Ebola deaths pass 6,000 in Congo",
         body="12,254 confirmed cases, 6,025 deaths (49.2%); Uganda starts first mRNA vaccine trial.",
         footer="Xinhua · AFP · Al Jazeera", lonlat=(29.0, 1.5), place="Ituri"),
    dict(n=8, scene="ballot", scene_label="LOCAL VOTE", kicker="LATIN AMERICA · ECUADOR", tag="CONFIRMED",
         headline="Ecuador elects 222 mayors early",
         body="13.8m voters pick 222 mayors, 23 prefects; vote moved up from February over flood fears.",
         footer="AS/COA · teleSUR", lonlat=(-78.5, -0.2), place="Quito"),
    dict(n=9, scene="flood", scene_label="143MM RAIN", kicker="LATIN AMERICA · PERU", tag="CONFIRMED",
         headline="El Niño floods swamp Piura streets",
         body="143mm rain in 24h; ~400 rescued, 2,000 families hit. Ecuador toll since August: 34 dead.",
         footer="AP · Al Jazeera", lonlat=(-80.6, -5.2), place="Piura"),
    dict(n=10, scene="parliament", scene_label="PILOT FORCE", kicker="MIDDLE EAST · ISRAEL", tag="OFFICIAL",
         headline="Israel approves pilot Gaza force",
         body="Cabinet OKs first foreign stabilization troops to disarm Hamas; 20,000 planned. No date set.",
         footer="≈20:39 UTC · Reuters · JPost", lonlat=(35.2, 31.8), place="Jerusalem"),
    dict(n=11, scene="chart", scene_label="RECORD LOW", kicker="MIDDLE EAST · IRAN", tag="CONFIRMED",
         headline="Iran's rial crosses 3m to the dollar",
         body="Open-market dollar hits 3.04m rials, a record low; urban inflation 85.8% year on year.",
         footer="≈09:20 UTC · JPost · Al Jazeera", lonlat=(51.4, 35.7), place="Tehran"),
    dict(n=12, scene="city", scene_label="LOCKDOWN CALL", kicker="S. ASIA · BANGLADESH", tag="CONFIRMED",
         headline="Two killed in Bangladesh clashes",
         body="Violence near Padma Bridge as ex-PM Hasina vows Dec 16 return; her party calls 48-hour lockdown.",
         footer="Al Jazeera · AFP · The Hindu", lonlat=(90.4, 23.8), place="Dhaka"),
    dict(n=13, scene="oil", scene_label="NO NEW QUOTAS", kicker="GLOBAL · OPEC+", tag="OFFICIAL",
         headline="OPEC+ holds output, defers quotas",
         body="Ministers keep targets, put 2027 quotas off to June 2027; Iraq and Kazakhstan dispute capacity.",
         footer="OPEC · Reuters · CNBC-TV18", lonlat=(16.4, 48.2), place="Vienna"),
]

BRIEFS = [
    ("Cortez", "3 killed at McDonald's; suspect dead", "Cortez PD", "OFFICIAL"),
    ("Los Angeles", "M3.5 quake after Saturday's 5.0", "USGS", "OFFICIAL"),
    ("Washington", "White House defends Nvidia chief", "AP", "CONFIRMED"),
    ("New York", "Hack keeps aid forms offline", "College Board", "OFFICIAL"),
    ("Florida", "St. Johns River record flood 9.1ft", "NWS", "OFFICIAL"),
    ("Niamey", "Niger sanctions CNPC over $5bn", "AFP", "OFFICIAL"),
    ("Algiers", "FLN leads local vote; turnout ~35%", "ANIE", "OFFICIAL"),
    ("Johannesburg", "Mayor Mashaba tours water crisis", "Daily Maverick", "REPORTED"),
    ("Santarém", "180-day smoke emergency declared", "Rio Times", "REPORTED"),
    ("Valencia", "Fernandez wins; Marquez 2nd farewell", "Reuters", "CONFIRMED"),
    ("Bern", "Swiss ease arms-export curbs 54.3%", "Swissinfo", "OFFICIAL"),
    ("Odesa", "Russian strikes kill at least 4", "AP", "CONFIRMED"),
    ("Sanaa", "Coalition: 16 Houthi targets hit", "APA", "CLAIM"),
    ("Yemen", "Houthis unveil ceasefire via Oman", "South24", "CLAIM"),
    ("Tel Aviv", "Unity talks end without deal", "CNA", "CONFIRMED"),
    ("Sofia", "Snowstorm strands 200 on train", "BNR", "CONFIRMED"),
    ("Tirana", "Anti-Rama protests turn violent", "Reuters", "CONFIRMED"),
    ("Brussels", "Eurostar cancels Paris–London", "Reuters", "CONFIRMED"),
    ("Sarajevo", "Bosnia expels four Iranians", "Al Jazeera", "CONFIRMED"),
    ("Manila", "Coast guard challenges survey ship", "CNA", "OFFICIAL"),
    ("Seoul", "NIS denies Taiwan intel offer", "Korea Times", "OFFICIAL"),
    ("Islamabad", "Pakistan sends troops to Saudi", "Reuters", "OFFICIAL"),
    ("Ramgarh", "13 killed as SUV rams vehicle", "PTI", "CONFIRMED"),
    ("Hollywood", "Hunger Games No.1, $419m global", "Media Play News", "REPORTED"),
    ("Taiyuan", "Long March-6C launches 4 satellites", "Xinhua", "OFFICIAL"),
    ("Cape Canaveral", "Cygnus XL launched to station", "Space.com", "CONFIRMED"),
    ("Wellington", "Luxon in coalition talks", "Reuters", "CONFIRMED"),
    ("Tokyo", "Takaichi disapproval record 45%", "Mainichi", "REPORTED"),
    ("Lusail", "Antonelli wins Qatar GP", "Reuters", "CONFIRMED"),
    ("Bologna", "Italy win fourth Davis Cup", "Reuters", "CONFIRMED"),
]

EXCLUDED = [
    ("Mike Love dies at 85", "Sat 28"),
    ("Taiwan local elections", "Sat 28"),
    ("Victoria election, Australia", "Sat 28"),
    ("Libertadores final", "Sat 28"),
    ("Black Friday $13.1bn sales", "Fri 27"),
    ("US Thanksgiving Day", "Thu 26"),
]


# ---------------------------------------------------------------------------
# Header sections
# ---------------------------------------------------------------------------

def draw_top_strip(draw, n_stories, n_regions, n_fields):
    draw.rectangle([0, 0, W, 24], fill=(12, 12, 12))
    left = "THE WORLD IN ONE DAY"
    draw.text((MARGIN, 5), left, font=font(SANS_B, 13), fill=(255, 255, 255))
    right = (f"{n_stories} STORIES · {n_regions} REGIONS · {n_fields} FIELDS · "
             f"ALL HAPPENED OR FIRST REPORTED ON {DAY_LINE}")
    fnt = fit_font(draw, right, SANS_B, 12, W - MARGIN * 2 - 190)
    draw.text((W - MARGIN - text_w(draw, right, fnt), 6), right, font=fnt, fill=GOLD)


def draw_masthead(draw):
    title = "Sunday 29 November 2026"
    fnt = fit_font(draw, title, SERIF_B, 60, W - MARGIN * 2)
    tw = text_w(draw, title, fnt)
    draw.text(((W - tw) / 2, 30), title, font=fnt, fill=NAVY_DARK)
    y = 30 + fnt.size + 6
    sfnt = fit_font(draw, SUMMARY, SERIF, 20, W - MARGIN * 2)
    sw = text_w(draw, SUMMARY, sfnt)
    draw.text(((W - sw) / 2, y), SUMMARY, font=sfnt, fill=RED)
    return y + sfnt.size + 8


def draw_stat_band(draw, y):
    n = len(STATS)
    col_w = (W - MARGIN * 2) / n
    for i, (big, label) in enumerate(STATS):
        x = MARGIN + i * col_w
        if i:
            draw.line([x - 6, y + 2, x - 6, y + 46], fill=HAIRLINE, width=1)
        bfnt = fit_font(draw, big, SERIF_B, 30, col_w - 12)
        draw.text((x, y), big, font=bfnt, fill=RED)
        lfnt = font(SCOND, 11)
        lines = wrap(draw, label, lfnt, col_w - 12, max_lines=2)
        draw_lines(draw, x, y + 34, lines, lfnt, INK, 12)
    return y + 60


def draw_timeline(draw, y):
    draw.rectangle([0, y, W, y + 24], fill=(12, 12, 12))
    draw.text((MARGIN, y + 5), "SUN IN UTC", font=font(SANS_B, 12), fill=(255, 255, 255))
    # shrink fonts until the whole strip fits
    for size in (11, 10.5, 10, 9.5):
        tfnt = font(f"{FDIR}/dejavu/DejaVuSans-Bold.ttf", int(size))
        lfnt = font(SANS, int(size))
        total = MARGIN + 92 + sum(text_w(draw, t, tfnt) + 5 + text_w(draw, l, lfnt) + 10
                                  for t, l in TIMELINE)
        if total <= W - MARGIN:
            break
    x = MARGIN + 92
    for time_s, label in TIMELINE:
        draw.text((x, y + 6), time_s, font=tfnt, fill=GOLD)
        x += text_w(draw, time_s, tfnt) + 5
        draw.text((x, y + 6), label, font=lfnt, fill=CREAM)
        x += text_w(draw, label, lfnt) + 10
    return y + 24


# ---------------------------------------------------------------------------
# Flat scene illustrations (simple PIL shapes, one per story kind)
# ---------------------------------------------------------------------------

def _sky(draw, x, y, w, h, top=SKY, bottom=(214, 232, 242), ground=None):
    draw.rectangle([x, y, x + w, y + h], fill=top)
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=bottom)
    if ground is not None:
        draw.rectangle([x, y + h - 12, x + w, y + h], fill=ground)


def _sun(draw, cx, cy, r=9, color=(245, 197, 66)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def _cloud(draw, x, y, s=1.0, color=(255, 255, 255)):
    draw.ellipse([x, y, x + 34 * s, y + 13 * s], fill=color)
    draw.ellipse([x + 8 * s, y - 6 * s, x + 26 * s, y + 8 * s], fill=color)


def scene(draw, kind, x, y, w, h):
    """Draw a tiny flat illustration of the given kind in the box."""
    cx, cy = x + w / 2, y + h / 2
    if kind == "ballot":
        _sky(draw, x, y, w, h, ground=GROUND)
        _sun(draw, x + w - 26, y + 16)
        draw.rectangle([cx - 26, y + h - 34, cx + 26, y + h - 10], fill=NAVY)
        draw.rectangle([cx - 26, y + h - 34, cx + 26, y + h - 28], fill=NAVY_DARK)
        draw.rectangle([cx - 9, y + 14, cx + 9, y + h - 30], fill=(255, 255, 255))
        draw.line([cx - 5, y + 30, cx - 1, y + 36], fill=RED, width=3)
        draw.line([cx - 1, y + 36, cx + 6, y + 22], fill=RED, width=3)
    elif kind == "capsule":
        _sky(draw, x, y, w, h, top=SKY_DEEP, bottom=(90, 120, 165))
        draw.pieslice([cx - 30, y + 6, cx + 30, y + 42], 180, 360, fill=RED)
        draw.line([cx - 28, y + 24, cx, y + h - 22], fill=(255, 255, 255), width=1)
        draw.line([cx + 28, y + 24, cx, y + h - 22], fill=(255, 255, 255), width=1)
        draw.polygon([(cx - 12, y + h - 22), (cx + 12, y + h - 22),
                      (cx + 7, y + h - 6), (cx - 7, y + h - 6)], fill=(240, 180, 60))
        for sx, sy in [(18, 12), (40, 26), (w - 30, 18), (w - 52, 34), (60, 10)]:
            draw.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    elif kind == "tanker":
        _sky(draw, x, y, w, h, top=(70, 100, 140), bottom=(40, 90, 140))
        draw.rectangle([x, y + h - 16, x + w, y + h], fill=(30, 70, 115))
        draw.polygon([(cx - 44, y + h - 26), (cx + 44, y + h - 26),
                      (cx + 34, y + h - 12), (cx - 34, y + h - 12)], fill=(35, 35, 40))
        draw.rectangle([cx - 40, y + h - 34, cx + 18, y + h - 26], fill=(180, 60, 50))
        draw.rectangle([cx + 24, y + h - 40, cx + 34, y + h - 26], fill=(230, 230, 230))
        mx, my = x + 26, y + 18
        draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 20))
        for dx, dy in [(-10, 0), (10, 0), (0, -10), (0, 10), (-7, -7), (7, 7), (-7, 7), (7, -7)]:
            draw.line([mx, my, mx + dx, my + dy], fill=(20, 20, 20), width=2)
        draw.polygon([(cx - 8, y + h - 34), (cx - 2, y + h - 48), (cx + 4, y + h - 34)],
                     fill=(240, 140, 40))
    elif kind == "dove":
        _sky(draw, x, y, w, h, ground=(150, 180, 120))
        draw.ellipse([cx - 26, cy - 4, cx + 18, cy + 16], fill=(255, 255, 255))
        draw.ellipse([cx + 10, cy - 14, cx + 26, cy + 2], fill=(255, 255, 255))
        draw.polygon([(cx + 24, cy - 8), (cx + 34, cy - 5), (cx + 24, cy - 2)], fill=(240, 160, 40))
        draw.polygon([(cx - 26, cy + 2), (cx - 44, cy - 8), (cx - 40, cy + 8)], fill=(235, 235, 235))
        draw.arc([cx - 14, cy - 16, cx + 12, cy + 8], 200, 330, fill=(200, 200, 200), width=2)
        draw.line([cx + 30, cy - 2, cx + 40, cy - 8], fill=GREEN, width=2)
        draw.ellipse([cx + 36, cy - 12, cx + 44, cy - 6], fill=GREEN)
    elif kind == "rugby":
        _sky(draw, x, y, w, h, top=(120, 180, 220), bottom=(90, 160, 90), ground=(70, 140, 70))
        for px in (cx - 20, cx + 20):
            draw.line([px, y + 8, px, y + h - 8], fill=(255, 255, 255), width=3)
        draw.line([cx - 20, y + h - 26, cx + 20, y + h - 26], fill=(255, 255, 255), width=3)
        draw.ellipse([cx - 16, cy + 2, cx + 16, cy + 18], fill=(150, 80, 40))
        draw.line([cx - 8, cy + 10, cx + 8, cy + 10], fill=(255, 255, 255), width=2)
    elif kind == "quake":
        draw.rectangle([x, y, x + w, y + h], fill=(245, 240, 225))
        pts = []
        for i in range(25):
            px = x + 8 + i * (w - 16) / 24
            amp = [0, 1, -1, 2, -3, 6, -8, 10, -7, 4, -2, 1, 0, 2, -4, 5, -3, 1, 0, 1, -1, 0, 0, 0, 0][i]
            pts.append((px, cy + amp * (h / 22)))
        draw.line(pts, fill=RED, width=2)
        draw.line([x + 8, cy, x + w - 8, cy], fill=HAIRLINE, width=1)
    elif kind == "storm":
        _sky(draw, x, y, w, h, top=(110, 130, 155), bottom=(160, 175, 190), ground=(90, 110, 90))
        _cloud(draw, cx - 40, y + 12, 1.4, color=(80, 90, 105))
        _cloud(draw, cx + 6, y + 18, 1.1, color=(95, 105, 120))
        for i in range(7):
            rx = cx - 42 + i * 14
            draw.line([rx, y + 34, rx - 5, y + 48], fill=(70, 120, 190), width=2)
        draw.polygon([(cx + 30, y + 30), (cx + 22, y + 48), (cx + 30, y + 48), (cx + 24, y + 62)],
                     fill=(250, 200, 40))
    elif kind == "chip":
        draw.rectangle([x, y, x + w, y + h], fill=(25, 45, 40))
        draw.rectangle([cx - 22, cy - 18, cx + 22, cy + 18], fill=(40, 120, 90), outline=(120, 220, 180))
        draw.rectangle([cx - 10, cy - 8, cx + 10, cy + 8], fill=(20, 70, 55))
        for i in range(-2, 3):
            draw.line([cx + i * 9, cy - 18, cx + i * 9, cy - 26], fill=(200, 200, 200), width=2)
            draw.line([cx + i * 9, cy + 18, cx + i * 9, cy + 26], fill=(200, 200, 200), width=2)
            draw.line([cx - 22, cy + i * 7, cx - 30, cy + i * 7], fill=(200, 200, 200), width=2)
            draw.line([cx + 22, cy + i * 7, cx + 30, cy + i * 7], fill=(200, 200, 200), width=2)
    elif kind == "lock":
        draw.rectangle([x, y, x + w, y + h], fill=(45, 50, 70))
        draw.arc([cx - 14, cy - 26, cx + 14, cy + 2], 180, 360, fill=(220, 180, 60), width=5)
        draw.rectangle([cx - 20, cy - 8, cx + 20, cy + 22], fill=(220, 180, 60))
        draw.ellipse([cx - 4, cy + 2, cx + 4, cy + 10], fill=(45, 50, 70))
        draw.rectangle([cx - 2, cy + 8, cx + 2, cy + 16], fill=(45, 50, 70))
    elif kind == "flood":
        _sky(draw, x, y, w, h, top=(130, 160, 190), bottom=(150, 180, 200))
        draw.rectangle([x, y + h - 20, x + w, y + h], fill=(60, 110, 170))
        for hx in (cx - 44, cx - 12, cx + 20):
            draw.rectangle([hx, y + h - 34, hx + 22, y + h - 18], fill=(235, 225, 200))
            draw.polygon([(hx - 2, y + h - 34), (hx + 11, y + h - 44), (hx + 24, y + h - 34)],
                         fill=(160, 70, 50))
        for i in range(5):
            wx = x + 10 + i * (w - 20) / 4
            draw.arc([wx - 8, y + h - 14, wx + 8, y + h - 4], 0, 180, fill=(180, 215, 240), width=2)
    elif kind == "virus":
        draw.rectangle([x, y, x + w, y + h], fill=(30, 40, 55))
        for vx, vy, r in [(cx - 30, cy - 6, 12), (cx + 4, cy + 8, 15), (cx + 36, cy - 12, 9)]:
            draw.ellipse([vx - r, vy - r, vx + r, vy + r], fill=(200, 90, 90))
            for a in range(8):
                import math
                ex = vx + (r + 5) * math.cos(a * math.pi / 4)
                ey = vy + (r + 5) * math.sin(a * math.pi / 4)
                draw.line([vx, vy, ex, ey], fill=(200, 90, 90), width=2)
                draw.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=(230, 150, 150))
    elif kind == "oil":
        _sky(draw, x, y, w, h, top=(200, 170, 120), bottom=(220, 195, 150), ground=(180, 150, 105))
        draw.line([cx - 16, y + h - 10, cx, y + 10], fill=(60, 60, 60), width=3)
        draw.line([cx + 16, y + h - 10, cx, y + 10], fill=(60, 60, 60), width=3)
        draw.line([cx - 10, y + h - 26, cx + 10, y + h - 26], fill=(60, 60, 60), width=2)
        draw.polygon([(cx, y + 10), (cx + 26, y + 20), (cx, y + 26)], fill=(60, 60, 60))
        draw.rectangle([cx - 4, y + h - 16, cx + 4, y + h - 8], fill=(30, 30, 30))
    elif kind == "bars":
        draw.rectangle([x, y, x + w, y + h], fill=(250, 248, 240))
        vals = [0.85, 0.55, 0.7, 0.35, 0.5]
        cols = [NAVY, RED, (120, 160, 90), (220, 170, 60), (130, 130, 140)]
        bw = (w - 30) / 5
        for i, (v, c) in enumerate(zip(vals, cols)):
            bx = x + 15 + i * bw
            bh = v * (h - 18)
            draw.rectangle([bx + 2, y + h - 8 - bh, bx + bw - 4, y + h - 8], fill=c)
        draw.line([x + 10, y + h - 8, x + w - 10, y + h - 8], fill=INK, width=1)
    elif kind == "plane":
        _sky(draw, x, y, w, h)
        _cloud(draw, x + 14, y + h - 22, 0.9)
        _cloud(draw, x + w - 52, y + 10, 0.8)
        draw.polygon([(cx - 34, cy + 6), (cx + 20, cy - 4), (cx + 36, cy - 2), (cx + 20, cy + 6),
                      (cx - 6, cy + 8), (cx - 2, cy + 18), (cx - 12, cy + 18), (cx - 16, cy + 9),
                      (cx - 30, cy + 12)], fill=(240, 240, 240), outline=(120, 120, 120))
        draw.polygon([(cx - 4, cy + 2), (cx - 18, cy - 12), (cx - 8, cy - 12), (cx + 4, cy + 1)],
                     fill=(200, 60, 50))
    elif kind == "fire":
        _sky(draw, x, y, w, h, top=(90, 80, 85), bottom=(150, 120, 100), ground=(70, 60, 50))
        for fx, fh in [(cx - 30, 26), (cx - 6, 38), (cx + 18, 30)]:
            draw.polygon([(fx, y + h - 10), (fx + 8, y + h - 10 - fh), (fx + 16, y + h - 10)],
                         fill=(235, 110, 30))
            draw.polygon([(fx + 4, y + h - 10), (fx + 8, y + h - 10 - fh * 0.55), (fx + 12, y + h - 10)],
                         fill=(250, 190, 60))
        _cloud(draw, cx - 24, y + 8, 1.2, color=(70, 65, 70))
    elif kind == "court":
        _sky(draw, x, y, w, h, ground=GROUND)
        draw.polygon([(cx - 40, y + 18), (cx, y + 6), (cx + 40, y + 18)], fill=(200, 195, 180))
        draw.rectangle([cx - 36, y + 18, cx + 36, y + 22], fill=(180, 175, 160))
        for i in range(4):
            px = cx - 30 + i * 17
            draw.rectangle([px, y + 24, px + 7, y + h - 16], fill=(235, 230, 215))
        draw.rectangle([cx - 38, y + h - 16, cx + 38, y + h - 10], fill=(180, 175, 160))
    elif kind == "ball":
        _sky(draw, x, y, w, h, top=(240, 200, 150), bottom=(220, 160, 110), ground=(180, 120, 70))
        draw.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(230, 120, 40))
        draw.arc([cx - 15, cy - 15, cx + 15, cy + 15], 90, 270, fill=(120, 60, 20), width=2)
        draw.arc([cx - 15, cy - 15, cx + 15, cy + 15], 270, 90, fill=(120, 60, 20), width=2)
        draw.line([cx - 15, cy, cx + 15, cy], fill=(120, 60, 20), width=2)
    elif kind == "road":
        _sky(draw, x, y, w, h, ground=(150, 170, 130))
        draw.polygon([(cx - 8, y + h), (cx - 26, y + 14), (cx - 2, y + 14), (cx + 22, y + h)],
                     fill=(80, 80, 85))
        for i in range(3):
            yy = y + 20 + i * (h - 26) / 3
            draw.line([cx - 6 + i * 3, yy, cx - 3 + i * 3, yy + 6], fill=(250, 230, 120), width=2)
        draw.polygon([(x + 8, y + h), (x + 26, y + 16), (x + 44, y + h)], fill=(120, 150, 110))
        draw.polygon([(x + w - 44, y + h), (x + w - 26, y + 20), (x + w - 8, y + h)], fill=(120, 150, 110))
    elif kind == "parliament":
        _sky(draw, x, y, w, h, ground=GROUND)
        draw.rectangle([cx - 42, y + h - 30, cx + 42, y + h - 10], fill=(230, 220, 195))
        draw.polygon([(cx - 46, y + h - 30), (cx, y + 12), (cx + 46, y + h - 30)], fill=(190, 175, 145))
        draw.rectangle([cx - 3, y + 8, cx + 3, y + 16], fill=RED)
        for i in range(5):
            px = cx - 34 + i * 15
            draw.rectangle([px, y + h - 26, px + 6, y + h - 14], fill=(90, 100, 120))
    elif kind == "chart":
        draw.rectangle([x, y, x + w, y + h], fill=(250, 248, 240))
        pts = [(x + 12, y + h - 16), (x + w * 0.3, y + h - 26), (x + w * 0.5, y + h - 20),
               (x + w * 0.7, y + 22), (x + w - 14, y + 12)]
        draw.line(pts, fill=GREEN, width=3)
        for px, py in pts:
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=GREEN)
        draw.line([x + 10, y + h - 10, x + w - 10, y + h - 10], fill=INK, width=1)
    elif kind == "gavel":
        draw.rectangle([x, y, x + w, y + h], fill=(240, 230, 210))
        draw.line([cx - 24, cy + 18, cx + 16, cy - 18], fill=(140, 95, 50), width=6)
        draw.rectangle([cx + 4, cy - 26, cx + 30, cy - 12], fill=(110, 70, 35))
        draw.rectangle([cx - 32, cy + 20, cx + 2, cy + 26], fill=(90, 60, 30))
    elif kind == "ship":
        _sky(draw, x, y, w, h, top=(150, 195, 225), bottom=(90, 150, 195))
        draw.rectangle([x, y + h - 14, x + w, y + h], fill=(50, 110, 165))
        draw.polygon([(cx - 40, y + h - 24), (cx + 40, y + h - 24), (cx + 30, y + h - 12),
                      (cx - 30, y + h - 12)], fill=(45, 60, 80))
        for i, c in enumerate([(200, 80, 60), (60, 140, 90), (230, 170, 60), (80, 110, 190)]):
            draw.rectangle([cx - 36 + i * 17, y + h - 34, cx - 21 + i * 17, y + h - 24], fill=c)
        draw.rectangle([cx + 26, y + h - 40, cx + 34, y + h - 24], fill=(240, 240, 240))
    elif kind == "globe":
        _sky(draw, x, y, w, h, top=(200, 225, 240), bottom=(210, 230, 245))
        draw.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=(90, 150, 200))
        draw.ellipse([cx - 18, cy - 14, cx - 2, cy + 2], fill=(110, 175, 110))
        draw.ellipse([cx + 4, cy + 2, cx + 18, cy + 16], fill=(110, 175, 110))
        draw.ellipse([cx - 8, cy + 8, cx + 6, cy + 20], fill=(110, 175, 110))
    else:  # generic: skyline
        _sky(draw, x, y, w, h, ground=(120, 120, 125))
        for i, bh in enumerate([0.45, 0.7, 0.55, 0.8, 0.5]):
            bx = x + 10 + i * (w - 20) / 5
            draw.rectangle([bx, y + h - 12 - bh * (h - 20), bx + (w - 20) / 5 - 4, y + h - 12],
                           fill=(90, 105, 130))
        _sun(draw, x + w - 24, y + 15)


# ---------------------------------------------------------------------------
# Story cards
# ---------------------------------------------------------------------------

def draw_card(draw, story, x, y, w, h, lead=False):
    draw.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=HAIRLINE, width=1)
    scene_h = 74 if lead else 54
    scene(draw, story.get("scene", "city"), x + 1, y + 1, w - 2, scene_h)
    if story.get("scene_label"):
        lfnt = font(COND_B, 11 if lead else 10)
        lw = text_w(draw, story["scene_label"], lfnt) + 10
        chip(draw, x + w - lw - 4, y + 4, story["scene_label"], RED, fnt=lfnt)
    number_badge(draw, x + 13, y + 13, story["n"], r=11 if lead else 10)

    ty = y + scene_h + 5
    kfnt = font(COND_B, 11 if lead else 10)
    kicker = story["kicker"]
    draw.text((x + 7, ty), kicker, font=kfnt, fill=NAVY)
    tag = story["tag"]
    tfnt = font(COND_B, 9)
    tw = text_w(draw, tag, tfnt) + 8
    chip(draw, x + w - tw - 5, ty - 1, tag, TAG_COLORS[tag], fnt=tfnt, pad_x=4, pad_y=1)
    ty += 15

    hfnt = font(SERIF_B, 19 if lead else 15)
    hlines = wrap(draw, story["headline"], hfnt, w - 14, max_lines=2)
    ty = draw_lines(draw, x + 7, ty, hlines, hfnt, INK, 20 if lead else 17)

    bfnt = font(SCOND, 11.5 if lead else 10.5)
    blines = wrap(draw, story["body"], bfnt, w - 14, max_lines=3)
    ty = draw_lines(draw, x + 7, ty + 1, blines, bfnt, (45, 45, 45), 12 if lead else 12)

    if lead and story.get("why"):
        ty += 2
        wfnt = font(SANS_I, 10)
        wlines = wrap(draw, "WHY IT MATTERS  " + story["why"], wfnt, w - 24, max_lines=2)
        draw.rectangle([x + 7, ty, x + 10, ty + len(wlines) * 11], fill=RED)
        draw_lines(draw, x + 15, ty, wlines, wfnt, (70, 60, 55), 11)

    ffnt = font(f"{FDIR}/dejavu/DejaVuSans.ttf", 9.5 if lead else 9)
    footer = story["footer"]
    ffnt = fit_font(draw, footer, f"{FDIR}/dejavu/DejaVuSans.ttf", 9.5 if lead else 9, w - 14)
    draw.text((x + 7, y + h - 14), footer, font=ffnt, fill=GRAY)


# ---------------------------------------------------------------------------
# World map with numbered pins
# ---------------------------------------------------------------------------

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-65, 50), (-60, 46), (-70, 44), (-74, 40), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18),
     (-90, 21), (-87, 21), (-86, 16), (-83, 9), (-79, 9), (-81, 13), (-84, 16),
     (-88, 14), (-92, 15), (-97, 16), (-102, 18), (-105, 20), (-110, 23), (-114, 29),
     (-117, 33), (-122, 37), (-124, 43), (-124, 48), (-130, 54), (-140, 60),
     (-152, 60), (-162, 61), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-39, -18), (-41, -23), (-48, -26), (-52, -33), (-57, -38),
     (-62, -39), (-65, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54),
     (-74, -50), (-74, -44), (-73, -37), (-71, -30), (-70, -23), (-70, -18),
     (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4), (-79, 9)],
    # Africa
    [(-17, 15), (-16, 21), (-13, 27), (-9, 31), (-5, 35), (0, 36), (10, 37),
     (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (39, 15),
     (43, 12), (48, 11), (51, 12), (44, 11), (41, 2), (40, -6), (39, -12),
     (37, -18), (35, -24), (33, -27), (29, -31), (26, -34), (20, -35), (17, -32),
     (15, -27), (13, -20), (12, -15), (13, -10), (9, -1), (9, 4), (6, 4), (-2, 5),
     (-8, 5), (-13, 8), (-17, 12), (-17, 15)],
    # Europe
    [(-9, 43), (-2, 44), (0, 46), (-2, 49), (2, 50), (5, 53), (8, 55), (8, 57),
     (10, 59), (5, 60), (5, 62), (10, 64), (14, 67), (18, 69), (25, 71), (30, 70),
     (35, 67), (40, 65), (45, 64), (50, 60), (45, 55), (40, 52), (35, 50), (30, 46),
     (28, 45), (23, 40), (22, 37), (19, 40), (15, 38), (16, 40), (12, 44), (8, 44),
     (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-5, 50)],
    # Asia (mainland mass, rough)
    [(28, 41), (30, 46), (28, 50), (33, 52), (35, 55), (40, 58), (45, 60), (50, 62),
     (55, 65), (60, 68), (68, 70), (75, 72), (85, 73), (95, 76), (105, 77),
     (115, 73), (125, 72), (135, 71), (145, 72), (155, 70), (165, 69), (175, 67),
     (178, 65), (170, 64), (162, 60), (158, 52), (150, 59), (142, 54), (141, 46),
     (138, 40), (135, 35), (130, 33), (127, 34), (122, 31), (120, 26), (114, 22),
     (108, 15), (106, 9), (103, 2), (100, 6), (98, 10), (97, 16), (94, 17),
     (92, 21), (89, 22), (86, 20), (80, 15), (77, 8), (72, 19), (68, 23), (66, 25),
     (61, 25), (57, 26), (52, 26), (50, 29), (48, 30), (44, 29), (43, 12), (40, 15),
     (35, 28), (34, 31), (36, 36), (30, 36), (28, 41)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 44),
     (139, 38), (136, 34), (131, 32), (130, 31)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -30), (153, -25), (151, -20), (146, -19), (142, -11), (142, -14),
     (141, -17), (140, -18), (136, -15), (135, -12), (132, -11), (126, -14),
     (122, -17), (118, -20), (113, -22)],
]


def draw_map_card(draw, stories, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=HAIRLINE, width=1)
    draw.text((x + 7, y + 5), "WHERE IT HAPPENED", font=font(COND_B, 12), fill=NAVY_DARK)
    note = "pins = picture numbers"
    nfnt = font(COND_I, 9)
    draw.text((x + w - 7 - text_w(draw, note, nfnt), y + 7), note, font=nfnt, fill=GRAY)

    mx, my = x + 6, y + 24
    mw, mh = w - 12, 100
    draw.rectangle([mx, my, mx + mw, my + mh], fill=(205, 225, 238))

    def proj(lon, lat):
        px = mx + (lon + 170) / 360 * mw
        py = my + (78 - lat) / 136 * mh
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=(222, 206, 165), outline=(180, 165, 125))

    for s in stories:
        if "lonlat" not in s:
            continue
        px, py = proj(*s["lonlat"])
        r = 7
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255))
        pfnt = font(SANS_B, 8)
        t = str(s["n"])
        draw.text((px - text_w(draw, t, pfnt) / 2, py - 5), t, font=pfnt, fill=(255, 255, 255))

    ly = my + mh + 5
    lfnt = font(SCOND, 9)
    col_w = (w - 14) / 2
    names = [(s["n"], s.get("place", "")) for s in stories if s.get("place")]
    half = (len(names) + 1) // 2
    for i, (n, place) in enumerate(names):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        lx = x + 7 + col * col_w
        yy = ly + row * 10.5
        draw.text((lx, yy), f"{n}", font=font(SANS_B, 8.5), fill=RED)
        draw.text((lx + 13, yy), place, font=lfnt, fill=INK)
    draw.text((x + 7, y + h - 12), "Pins match the picture numbers.",
              font=font(COND_I, 9), fill=GRAY)


# ---------------------------------------------------------------------------
# Briefs, date-check box, legend
# ---------------------------------------------------------------------------

def draw_briefs(draw, briefs, y, start_n):
    draw.text((MARGIN, y), "ALSO ON SUNDAY 29 NOVEMBER", font=font(SANS_B, 13), fill=NAVY_DARK)
    note = f"{len(briefs)} more stories, each with its source"
    nfnt = font(SANS_I, 11)
    draw.text((MARGIN + 268, y + 2), note, font=nfnt, fill=GRAY)
    y += 20
    col_w = (W - MARGIN * 2 - 16) / 3
    per_col = (len(briefs) + 2) // 3
    row_h = 12.5
    nfnt2 = font(SANS_B, 10)
    bfnt = font(COND_B, 10)
    tfnt = font(COND, 10)
    sfnt = font(COND_I, 9)
    for i, (lead, text, source, tag) in enumerate(briefs):
        col = i // per_col
        row = i % per_col
        x = MARGIN + col * (col_w + 8)
        yy = y + row * row_h
        n = start_n + i
        draw.text((x, yy), str(n), font=nfnt2, fill=RED)
        cx = x + 20
        if tag:
            cx += chip(draw, cx, yy, tag, TAG_COLORS[tag], fnt=font(COND_B, 7.5),
                       pad_x=3, pad_y=0) + 3
        draw.text((cx, yy), lead, font=bfnt, fill=INK)
        cx += text_w(draw, lead, bfnt) + 4
        avail = x + col_w - cx - text_w(draw, source, sfnt) - 4
        t = text
        while t and text_w(draw, t, tfnt) > avail:
            t = t.rsplit(" ", 1)[0] if " " in t else t[:-1]
        if t != text:
            t = t.rstrip(" ,;:") + "…"
        draw.text((cx, yy), t, font=tfnt, fill=(45, 45, 45))
        draw.text((x + col_w - text_w(draw, source, sfnt), yy + 1), source, font=sfnt, fill=GRAY)
    return y + per_col * row_h


def draw_date_check(draw, excluded, y):
    draw.rectangle([MARGIN, y, W - MARGIN, y + 40], outline=RED, width=1)
    draw.rectangle([MARGIN, y, MARGIN + 92, y + 15], fill=RED)
    draw.text((MARGIN + 5, y + 2), "DATE CHECK", font=font(COND_B, 11), fill=(255, 255, 255))
    text = ("Every story above happened or was first reported on Sun 29 Nov 2026 (any time zone). "
            "Left out as other days' news: " +
            " · ".join(f"{s} ({d})" for s, d in excluded) + ".")
    fnt = font(SCOND, 10.5)
    lines = wrap(draw, text, fnt, W - MARGIN * 2 - 14, max_lines=2)
    draw_lines(draw, MARGIN + 7, y + 17, lines, fnt, (60, 40, 40), 11.5)
    return y + 40


def draw_legend(draw, y):
    draw.text((MARGIN, y), "HOW SURE:", font=font(COND_B, 10.5), fill=INK)
    x = MARGIN + 62
    defs = [
        ("OFFICIAL", "an authority's own record"),
        ("CONFIRMED", "2+ outlets"),
        ("REPORTED", "one outlet or witnesses"),
        ("CLAIM", "one side, unverified"),
    ]
    dfnt = font(COND, 10)
    for tag, d in defs:
        x += chip(draw, x, y, tag, TAG_COLORS[tag], fnt=font(COND_B, 9), pad_x=4, pad_y=1) + 4
        draw.text((x, y + 1), d, font=dfnt, fill=(60, 60, 60))
        x += text_w(draw, d, dfnt) + 12
    note = "≈ approx. time · all scenes drawn, not photos"
    nfnt = font(f"{FDIR}/dejavu/DejaVuSans.ttf", 9.5)
    draw.text((W - MARGIN - text_w(draw, note, nfnt), y + 1), note, font=nfnt, fill=GRAY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    n_stories = len(STORIES) + len(BRIEFS)
    draw_top_strip(draw, n_stories, N_REGIONS, N_FIELDS)
    y = draw_masthead(draw)
    draw.line([MARGIN, y, W - MARGIN, y], fill=INK, width=2)
    y = draw_stat_band(draw, y + 6)
    draw.line([MARGIN, y, W - MARGIN, y], fill=HAIRLINE, width=1)
    y = draw_timeline(draw, y + 5)

    # Card grid
    gap = 8
    lead_w = (W - MARGIN * 2 - 3 * gap) // 4
    small_w = (W - MARGIN * 2 - 4 * gap) // 5
    cy = y + 8
    lead_h, small_h = 216, 168
    for i in range(3):
        draw_card(draw, STORIES[i], MARGIN + i * (lead_w + gap), cy, lead_w, lead_h, lead=True)
    draw_map_card(draw, STORIES, MARGIN + 3 * (lead_w + gap), cy, lead_w, lead_h)
    cy += lead_h + gap
    for r in range(2):
        for c in range(5):
            idx = 3 + r * 5 + c
            draw_card(draw, STORIES[idx], MARGIN + c * (small_w + gap), cy, small_w, small_h)
        cy += small_h + gap

    by = draw_briefs(draw, BRIEFS, cy + 2, start_n=len(STORIES) + 1)
    dy = draw_date_check(draw, EXCLUDED, by + 6)
    draw_legend(draw, dy + 6)

    img.save(OUT_PATH, "PNG")
    print(f"wrote {OUT_PATH}; cards end y={cy}, briefs end y={by}, datecheck end y={dy}")


if __name__ == "__main__":
    main()
