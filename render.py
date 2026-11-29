#!/usr/bin/env python3
"""Build script for the news-image-20261128 entry.

Renders entry.png (1024x1024) with Pillow from the six verified stories of
Saturday 28 November 2026. Run locally:  python3 render.py
Requires Pillow only on the build machine; the submitted main.py does not
need it -- it just copies the finished entry.png to the output directory.

All artwork is drawn here from shapes, colours and type: no downloaded
images, no photographs, no network access. The output is deterministic:
same input, same bytes.
"""

import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28

# --- palette: newsprint paper, deep navy, restrained accents ----------------
PAPER = (246, 241, 231)
NAVY = (22, 40, 63)
NAVY_DARK = (14, 27, 44)
TEAL = (15, 118, 110)
TEAL_DARK = (10, 84, 78)
RED = (180, 35, 24)
GOLD = (196, 144, 2)
INK = (26, 32, 40)
GREY = (90, 96, 104)
CARD = (255, 253, 247)
LINE = (214, 205, 188)
WHITE = (255, 255, 255)
CREAM = (238, 231, 214)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap of `text` to lines no wider than max_width pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_width, fill, leading=None):
    """Draw wrapped text; return the y just below the last line."""
    leading = leading if leading is not None else int(fnt.size * 1.32)
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def tag_chip(draw, x, y, label, bg, fg=WHITE):
    """Small coloured tag; returns its width."""
    fnt = font(SANS_BOLD, 15)
    pad = 10
    w = int(draw.textlength(label, font=fnt)) + 2 * pad
    h = 26
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=bg)
    draw.text((x + pad, y + 5), label, font=fnt, fill=fg)
    return w


def card(draw, x, y, w, h, outline=LINE):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10,
                           fill=CARD, outline=outline, width=2)


def icon_starburst(draw, cx, cy, r, colour):
    """Explosion / impact starburst: 12 spikes from a centre."""
    import math
    outer = [(cx + r * math.cos(a), cy + r * math.sin(a))
             for a in [i * math.pi / 6 for i in range(12)]]
    inner = [(cx + r * 0.45 * math.cos(a + math.pi / 12),
              cy + r * 0.45 * math.sin(a + math.pi / 12))
             for a in [i * math.pi / 6 for i in range(12)]]
    pts = []
    for o, i in zip(outer, inner):
        pts += [o, i]
    draw.polygon(pts, fill=colour)
    draw.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28],
                 fill=WHITE)


def icon_school(draw, x, y, s, colour):
    """Little schoolhouse: square body, triangular roof, door."""
    draw.polygon([(x, y + s * 0.45), (x + s / 2, y), (x + s, y + s * 0.45)],
                 fill=colour)
    draw.rectangle([x + s * 0.12, y + s * 0.45, x + s * 0.88, y + s * 0.95],
                   fill=colour)
    draw.rectangle([x + s * 0.42, y + s * 0.62, x + s * 0.58, y + s * 0.95],
                   fill=WHITE)


def icon_ballot(draw, x, y, s, colour):
    """Ballot box with a ticked slip."""
    draw.rectangle([x + s * 0.1, y + s * 0.45, x + s * 0.9, y + s * 0.95],
                   fill=colour)
    draw.rectangle([x + s * 0.3, y + s * 0.32, x + s * 0.7, y + s * 0.5],
                   fill=WHITE, outline=colour, width=3)
    draw.line([(x + s * 0.32, y + s * 0.72), (x + s * 0.46, y + s * 0.86),
               (x + s * 0.72, y + s * 0.58)], fill=WHITE, width=5)


def icon_missile(draw, x, y, s, colour):
    """Two crossing arcs with arrowheads: missiles in flight."""
    draw.arc([x, y + s * 0.1, x + s, y + s * 0.7], start=200, end=340,
             fill=colour, width=5)
    draw.arc([x, y + s * 0.3, x + s, y + s * 0.9], start=200, end=340,
             fill=colour, width=5)
    draw.polygon([(x + s * 0.92, y + s * 0.28), (x + s * 0.78, y + s * 0.22),
                  (x + s * 0.82, y + s * 0.42)], fill=colour)
    draw.polygon([(x + s * 0.92, y + s * 0.48), (x + s * 0.78, y + s * 0.42),
                  (x + s * 0.82, y + s * 0.62)], fill=colour)


def icon_vote(draw, x, y, s, colour):
    """Circle with a bold tick: an election called."""
    draw.ellipse([x, y, x + s, y + s], outline=colour, width=5)
    draw.line([(x + s * 0.22, y + s * 0.52), (x + s * 0.42, y + s * 0.72),
               (x + s * 0.8, y + s * 0.28)], fill=colour, width=6)


# --- the day's stories (verified 28 Nov 2026; see SOURCES.md) --------------
LEAD = {
    "tag": "UNITED STATES  •  EARTHQUAKE",
    "headline": "Los Angeles shaken by magnitude 5.0 quake",
    "body": ("A quake struck off Manhattan Beach on Saturday morning, shattering "
             "glass at LAX and rattling homes across the city. Dozens of "
             "aftershocks followed; no major damage was reported."),
}

STORIES = [
    {
        "tag": "MYANMAR  •  CONFLICT", "accent": RED,
        "headline": "Airstrikes kill 49 in Rakhine and Kayah",
        "body": ("Jets and artillery hit rebel-held areas on Saturday, killing "
                 "49 and wounding more than 90."),
        "icon": "burst",
    },
    {
        "tag": "AFGHANISTAN  •  DISASTER", "accent": RED,
        "headline": "Blast at school kills 10, wounds 110",
        "body": ("A blast beside a school in Asadabad killed 10 people, most of "
                 "them children; 110 were wounded."),
        "icon": "school",
    },
    {
        "tag": "TAIWAN  •  VOTE", "accent": TEAL,
        "headline": "Taiwan votes in local polls and nuclear referendum",
        "body": ("Voters chose mayors and county chiefs and decided whether to "
                 "restart nuclear power."),
        "icon": "ballot",
    },
    {
        "tag": "RED SEA  •  CONFLICT", "accent": RED,
        "headline": "Houthis and Saudi Arabia trade strikes",
        "body": ("Saudi Arabia said it shot down missiles aimed at Riyadh; the "
                 "Houthis claimed strikes in return."),
        "icon": "missile",
    },
]

BOTTOM = {
    "tag": "DIPLOMACY", "accent": TEAL,
    "headline": "Eight nations urge Palestinian elections by early 2027",
    "body": ("Australia, Belgium, Canada, France, Luxembourg, Norway, Poland "
             "and the UK."),
}

TICKER = ("ALSO TODAY  •  Peru: helicopter crash kills 8  •  France: 44,500 "
          "march  •  New York: Macy's parade do-over")


def draw_icon(draw, kind, x, y, s, colour):
    if kind == "burst":
        icon_starburst(draw, x + s / 2, y + s / 2, s * 0.42, colour)
    elif kind == "school":
        icon_school(draw, x, y, s, colour)
    elif kind == "ballot":
        icon_ballot(draw, x, y, s, colour)
    elif kind == "missile":
        icon_missile(draw, x, y, s, colour)
    elif kind == "vote":
        icon_vote(draw, x, y, s, colour)


def draw_header(draw):
    draw.rectangle([0, 0, W, 150], fill=NAVY)
    draw.rectangle([0, 150, W, 154], fill=GOLD)
    kicker = font(SANS_BOLD, 19)
    draw.text((MARGIN, 22), "THE WORLD IN ONE DAY", font=kicker, fill=GOLD)
    draw.text((W - MARGIN - draw.textlength("WORLD NEWS  •  ONE PICTURE", font=kicker),
               22), "WORLD NEWS  •  ONE PICTURE", font=kicker, fill=CREAM)
    title = font(SERIF, 47)
    draw.text((MARGIN, 52), "SATURDAY, 28 NOVEMBER 2026", font=title, fill=WHITE)
    sub = font(SANS, 21)
    draw.text((MARGIN, 112), "Six stories from one day around the globe",
              font=sub, fill=CREAM)


def draw_lead(draw):
    x, y, w, h = MARGIN, 166, W - 2 * MARGIN, 216
    card(draw, x, y, w, h)
    # Left panel: dark teal with a seismograph trace and the big number.
    px, pw = x, 296
    draw.rounded_rectangle([x, y, x + pw, y + h], radius=10, fill=TEAL_DARK)
    draw.rectangle([x + pw - 10, y, x + pw, y + h], fill=TEAL_DARK)
    trace = [(x + 18 + i * 9, y + 168 + ((i * 37) % 17 - 8))
             for i in range(30)]
    trace[8] = (trace[8][0], y + 128)
    trace[9] = (trace[9][0], y + 196)
    trace[10] = (trace[10][0], y + 136)
    trace[11] = (trace[11][0], y + 190)
    trace[20] = (trace[20][0], y + 134)
    trace[21] = (trace[21][0], y + 192)
    draw.line(trace, fill=(120, 220, 205), width=3, joint="curve")
    big = font(SANS_BOLD, 64)
    draw.text((x + 22, y + 22), "M 5.0", font=big, fill=WHITE)
    small = font(SANS_BOLD, 16)
    draw.text((x + 22, y + 98), "MAGNITUDE", font=small, fill=(150, 225, 210))
    tx = x + pw + 24
    tw = x + w - 24 - tx
    tag_chip(draw, tx, y + 18, LEAD["tag"], RED)
    head = font(SERIF, 30)
    yy = draw_wrapped(draw, tx, y + 54, LEAD["headline"], head, tw, INK, 38)
    body = font(SANS, 19)
    draw_wrapped(draw, tx, yy + 6, LEAD["body"], body, tw, (52, 58, 66), 25)


def draw_grid(draw):
    gx, gy = MARGIN, 398
    cw, ch = (W - 2 * MARGIN - 16) // 2, 192
    for i, story in enumerate(STORIES):
        x = gx + (i % 2) * (cw + 16)
        y = gy + (i // 2) * (ch + 16)
        card(draw, x, y, cw, ch)
        tag_chip(draw, x + 18, y + 16, story["tag"], story["accent"])
        draw_icon(draw, story["icon"], x + cw - 62, y + 14, 44,
                  story["accent"])
        head = font(SERIF, 24)
        yy = draw_wrapped(draw, x + 18, y + 52, story["headline"], head,
                          cw - 36, INK, 30)
        body = font(SANS, 17)
        draw_wrapped(draw, x + 18, yy + 4, story["body"], body,
                     cw - 36, (52, 58, 66), 23)


def draw_bottom(draw):
    x, y, w, h = MARGIN, 814, W - 2 * MARGIN, 104
    card(draw, x, y, w, h)
    draw_icon(draw, "vote", x + 20, y + 28, 48, BOTTOM["accent"])
    tx = x + 88
    tag_chip(draw, tx, y + 14, BOTTOM["tag"], BOTTOM["accent"])
    head = font(SERIF, 24)
    draw.text((tx, y + 46), BOTTOM["headline"], font=head, fill=INK)
    body = font(SANS, 17)
    draw.text((tx, y + 78), BOTTOM["body"], font=body, fill=(52, 58, 66))


def draw_ticker(draw):
    y, h = 934, 52
    draw.rectangle([0, y, W, y + h], fill=NAVY_DARK)
    fnt = font(SANS, 17)
    draw.text((MARGIN, y + 16), TICKER, font=fnt, fill=CREAM)
    src = font(SANS, 14)
    note = "Sources: Reuters, AP, CNN, USGS  •  All events of 28 November 2026"
    draw.text(((W - draw.textlength(note, font=src)) / 2, 996), note,
              font=src, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    draw_lead(draw)
    draw_grid(draw)
    draw_bottom(draw)
    draw_ticker(draw)
    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
