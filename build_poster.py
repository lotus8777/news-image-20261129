#!/usr/bin/env python3
"""Draw the 29 November 2026 front-page poster (deterministic, PIL only).

Layout: cherry-red masthead with the date, one lead story (Spain's
election) with a ballot-box illustration, then a 2x2 grid of cards
(Shenzhou-23 return, Hormuz tanker mines, Kyiv's ceasefire offer,
France's rugby win). Fixed coordinates only — same output every run.

Usage: python3 build_poster.py [output.png]   (default: entry.png)
"""

import sys
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

CREAM = (253, 246, 236)
PAPER = (255, 253, 248)
INK = (32, 28, 26)
RED = (200, 16, 46)       # cherry-red masthead
RED_DARK = (150, 10, 34)
GOLD = (255, 209, 102)
NAVY = (27, 42, 82)
TEAL = (14, 116, 144)
GREEN = (22, 101, 52)
GREY = (105, 100, 94)
LINE = (214, 204, 188)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap against a pixel width."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_width, leading):
    x, y = xy
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, cx, cy, r, number, fill):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    fnt = font(F_BOLD, int(r * 1.15))
    draw.text((cx, cy), str(number), font=fnt, fill=(255, 255, 255),
              anchor="mm")


def card(draw, box, fill=PAPER):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], 14,
                           fill=(232, 222, 204))
    draw.rounded_rectangle(box, 14, fill=fill, outline=LINE, width=2)


# ---------- pictograms (flat shapes, drawn inside a box) ----------

def pic_ballot(draw, x, y, s):
    """Ballot box with a paper going in and a tick."""
    draw.rounded_rectangle([x + s * 0.12, y + s * 0.42, x + s * 0.88,
                            y + s * 0.95], 8, fill=NAVY)
    draw.rectangle([x + s * 0.30, y + s * 0.40, x + s * 0.70,
                    y + s * 0.46], fill=(255, 255, 255))
    draw.polygon([(x + s * 0.38, y + s * 0.42), (x + s * 0.62, y + s * 0.42),
                  (x + s * 0.58, y + s * 0.06), (x + s * 0.42, y + s * 0.06)],
                 fill=(255, 255, 255), outline=INK)
    draw.line([(x + s * 0.45, y + s * 0.22), (x + s * 0.49, y + s * 0.28),
               (x + s * 0.56, y + s * 0.15)], fill=RED, width=4)
    draw.rectangle([x + s * 0.12, y + s * 0.56, x + s * 0.88,
                    y + s * 0.60], fill=(255, 255, 255))


def pic_capsule(draw, x, y, s):
    """Return capsule under a parachute."""
    draw.pieslice([x + s * 0.08, y - s * 0.05, x + s * 0.92, y + s * 0.55],
                  180, 360, fill=RED)
    draw.line([(x + s * 0.16, y + s * 0.24), (x + s * 0.42, y + s * 0.58)],
              fill=INK, width=3)
    draw.line([(x + s * 0.50, y + s * 0.20), (x + s * 0.50, y + s * 0.58)],
              fill=INK, width=3)
    draw.line([(x + s * 0.84, y + s * 0.24), (x + s * 0.58, y + s * 0.58)],
              fill=INK, width=3)
    draw.polygon([(x + s * 0.34, y + s * 0.58), (x + s * 0.66, y + s * 0.58),
                  (x + s * 0.78, y + s * 0.92), (x + s * 0.22, y + s * 0.92)],
                 fill=TEAL)
    draw.ellipse([x + s * 0.44, y + s * 0.68, x + s * 0.56, y + s * 0.80],
                 fill=(255, 255, 255))


def pic_tanker(draw, x, y, s):
    """Oil tanker over waves, with a naval mine."""
    draw.polygon([(x + s * 0.04, y + s * 0.62), (x + s * 0.96, y + s * 0.62),
                  (x + s * 0.86, y + s * 0.82), (x + s * 0.14, y + s * 0.82)],
                 fill=NAVY)
    draw.rectangle([x + s * 0.70, y + s * 0.38, x + s * 0.88, y + s * 0.62],
                   fill=RED)
    draw.rectangle([x + s * 0.20, y + s * 0.50, x + s * 0.62, y + s * 0.62],
                   fill=(70, 90, 120))
    for i in range(4):
        wx = x + s * (0.06 + i * 0.24)
        draw.arc([wx, y + s * 0.84, wx + s * 0.20, y + s * 0.98], 180, 360,
                 fill=TEAL, width=3)
    mx, my, mr = x + s * 0.20, y + s * 0.22, s * 0.10
    for ang in range(0, 360, 45):
        import math
        dx = mr * 1.5 * math.cos(math.radians(ang))
        dy = mr * 1.5 * math.sin(math.radians(ang))
        draw.line([(mx, my), (mx + dx, my + dy)], fill=INK, width=4)
    draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=INK)


def pic_dove(draw, x, y, s):
    """Peace dove with an olive sprig."""
    draw.ellipse([x + s * 0.12, y + s * 0.42, x + s * 0.72, y + s * 0.78],
                 fill=(255, 255, 255), outline=INK, width=3)
    draw.ellipse([x + s * 0.60, y + s * 0.28, x + s * 0.82, y + s * 0.50],
                 fill=(255, 255, 255), outline=INK, width=3)
    draw.polygon([(x + s * 0.80, y + s * 0.36), (x + s * 0.94, y + s * 0.42),
                  (x + s * 0.79, y + s * 0.46)], fill=GOLD, outline=INK)
    draw.polygon([(x + s * 0.14, y + s * 0.55), (x + s * 0.02, y + s * 0.40),
                  (x + s * 0.04, y + s * 0.66), (x + s * 0.20, y + s * 0.68)],
                 fill=(255, 255, 255), outline=INK, width=3)
    draw.arc([x + s * 0.28, y + s * 0.30, x + s * 0.62, y + s * 0.62],
             300, 60, fill=TEAL, width=4)
    draw.ellipse([x + s * 0.68, y + s * 0.36, x + s * 0.73, y + s * 0.41],
                 fill=INK)
    draw.line([(x + s * 0.86, y + s * 0.48), (x + s * 0.96, y + s * 0.60)],
              fill=GREEN, width=3)
    draw.ellipse([x + s * 0.88, y + s * 0.50, x + s * 0.98, y + s * 0.58],
                 fill=GREEN)


def pic_rugby(img, draw, x, y, s):
    """Rugby ball in front of goal posts."""
    draw.line([(x + s * 0.28, y + s * 0.08), (x + s * 0.28, y + s * 0.78)],
              fill=INK, width=5)
    draw.line([(x + s * 0.72, y + s * 0.08), (x + s * 0.72, y + s * 0.78)],
              fill=INK, width=5)
    draw.line([(x + s * 0.28, y + s * 0.48), (x + s * 0.72, y + s * 0.48)],
              fill=INK, width=5)
    ball = Image.new("RGBA", (int(s), int(s)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(ball)
    bd.ellipse([s * 0.16, s * 0.34, s * 0.84, s * 0.66], fill=(146, 64, 14))
    bd.line([(s * 0.42, s * 0.50), (s * 0.58, s * 0.50)],
            fill=(255, 255, 255), width=4)
    for t in (0.46, 0.50, 0.54):
        bd.line([(s * t, s * 0.46), (s * t, s * 0.54)],
                fill=(255, 255, 255), width=3)
    ball = ball.rotate(-24, resample=Image.BICUBIC, expand=False)
    img.paste(ball, (int(x), int(y + s * 0.10)), ball)


# ---------- story content (all verified 29 November 2026) ----------

LEAD = {
    "kicker": "SPAIN · ELECTION · 29 NOV",
    "headline": "SPAIN TURNS RIGHT",
    "sub": "Sánchez concedes as PP + Vox win a majority",
    "body": ("Conservatives and the far right clear the 176-seat majority "
             "in Sunday's snap election. PM Pedro Sánchez conceded after "
             "eight years in power; Alberto Núñez Feijóo is set to govern, "
             "with Vox sharing national power for the first time since "
             "Franco."),
    "chips": ["PP 134", "VOX 52", "PSOE 115"],
}

CARDS = [
    {
        "n": 2, "pic": "capsule",
        "kicker": "SPACE · CHINA–PAKISTAN · 29 NOV",
        "headline": "FIRST PAKISTANI IN ORBIT COMES HOME",
        "body": ("Zeeshan Ali, the first Pakistani in orbit and first "
                 "foreign astronaut on China's Tiangong, undocked Sunday "
                 "night aboard Shenzhou-23 with two Chinese crewmates, "
                 "bound for a landing in Inner Mongolia."),
    },
    {
        "n": 3, "pic": "tanker",
        "kicker": "HORMUZ · SHIPPING · 29 NOV",
        "headline": "TWO TANKERS HIT MINES, IRAN SAYS",
        "body": ("Iran's IRGC says two oil tankers struck naval mines "
                 "early Sunday in the Strait of Hormuz — a supertanker "
                 "carrying 2M+ barrels north of Khasab, a second exiting "
                 "the strait. Both caught fire."),
    },
    {
        "n": 4, "pic": "dove",
        "kicker": "UKRAINE · DIPLOMACY · 29 NOV",
        "headline": "KYIV OFFERS FRONT-LINE CEASEFIRE",
        "body": ("Zelenskyy told Al Jazeera Ukraine is ready to freeze "
                 "fighting along the current front line — 'a very big "
                 "compromise' — after US-led Abu Dhabi talks with Russia "
                 "stalled over territory."),
    },
    {
        "n": 5, "pic": "rugby",
        "kicker": "RUGBY · TWICKENHAM · 29 NOV",
        "headline": "FRANCE STEAL IT AT THE DEATH",
        "body": ("France beat world champions South Africa 40–34 to win "
                 "the first Nations Championship, Théo Attissogbe "
                 "scoring the winning try with the last play."),
    },
]


# ---------- layout ----------

def draw_masthead(draw):
    draw.rectangle([0, 0, W, 150], fill=RED)
    draw.rectangle([0, 150, W, 156], fill=RED_DARK)
    title_f = font(F_BOLD, 56)
    draw.text((W // 2, 52), "THE WORLD IN ONE IMAGE", font=title_f,
              fill=(255, 255, 255), anchor="mm")
    date_f = font(F_BOLD, 30)
    draw.text((W // 2, 112), "SUNDAY · 29 NOVEMBER 2026", font=date_f,
              fill=GOLD, anchor="mm")
    draw.text((28, 112), "No. 29", font=font(F_REG, 20),
              fill=(255, 255, 255), anchor="lm")
    draw.text((W - 28, 112), "5 STORIES", font=font(F_REG, 20),
              fill=(255, 255, 255), anchor="rm")


def draw_lead(img, draw):
    box = (24, 176, W - 24, 486)
    card(draw, box)
    # hero panel on the left
    draw.rounded_rectangle([44, 196, 364, 466], 12, fill=(219, 234, 254))
    draw.text((204, 218), "BALLOT DAY", font=font(F_BOLD, 20),
              fill=NAVY, anchor="mm")
    pic_ballot(draw, 84, 246, 240)
    badge(draw, 48, 200, 24, 1, RED)
    x = 392
    draw.text((x, 204), LEAD["kicker"], font=font(F_BOLD, 19), fill=RED)
    draw.text((x, 230), LEAD["headline"], font=font(F_BOLD, 46), fill=INK)
    y = text_block(draw, (x, 288), LEAD["sub"], font(F_BOLD, 23), NAVY,
                   W - 24 - x - 20, 28)
    y = text_block(draw, (x, y + 4), LEAD["body"], font(F_REG, 18), INK,
                   W - 24 - x - 20, 23)
    # seat chips
    cx = x
    for chip in LEAD["chips"]:
        fnt = font(F_BOLD, 18)
        tw = draw.textlength(chip, font=fnt)
        draw.rounded_rectangle([cx, y + 8, cx + tw + 24, y + 40], 8,
                               fill=NAVY)
        draw.text((cx + 12, y + 24), chip, font=fnt,
                  fill=(255, 255, 255), anchor="lm")
        cx += tw + 36


def draw_card(img, draw, spec, box):
    x0, y0, x1, y1 = box
    card(draw, box)
    badge(draw, x0 + 26, y0 + 26, 20, spec["n"], NAVY)
    pic = spec["pic"]
    px, py, ps = x1 - 108, y0 + 16, 88
    if pic == "capsule":
        pic_capsule(draw, px, py, ps)
    elif pic == "tanker":
        pic_tanker(draw, px, py, ps)
    elif pic == "dove":
        pic_dove(draw, px, py, ps)
    elif pic == "rugby":
        pic_rugby(img, draw, px, py, ps)
    draw.text((x0 + 58, y0 + 16), spec["kicker"],
              font=font(F_BOLD, 16), fill=RED)
    y = text_block(draw, (x0 + 20, y0 + 48), spec["headline"],
                   font(F_BOLD, 25), INK, (x1 - x0) - 140, 30)
    text_block(draw, (x0 + 20, y + 6), spec["body"], font(F_REG, 17),
               INK, (x1 - x0) - 40, 21)


def draw_footer(draw):
    draw.line([(24, 962), (W - 24, 962)], fill=LINE, width=2)
    draw.text((W // 2, 984),
              "Five stories from Sunday 29 November 2026 · Sources: "
              "Reuters · Al Jazeera · AP · dpa · IRNA",
              font=font(F_REG, 17), fill=GREY, anchor="mm")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_lead(img, draw)
    boxes = [(24, 496, 502, 718), (522, 496, W - 24, 718),
             (24, 728, 502, 950), (522, 728, W - 24, 950)]
    for spec, box in zip(CARDS, boxes):
        draw_card(img, draw, spec, box)
    draw_footer(draw)
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
