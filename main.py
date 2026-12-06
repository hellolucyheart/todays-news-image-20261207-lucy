#!/usr/bin/env python3
"""Today's News in One Image — Monday 7 December 2026.

Draws a one-page newspaper front page (1024x1024 PNG) summing up the
day's world news: a Formula 1 finale lead, six more sourced stories,
and a ticker of the day's other news. Pure Pillow drawing — no photos,
no network, no timestamps — so every run writes a byte-identical PNG.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   ->  out/entry.png
The grader reads /output/entry.png by default (MAKEFUN_OUTPUT_DIR unset).
"""

import glob
import os
import sys
import tempfile
import zipfile

# ---------------------------------------------------------------- bootstrap
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # plain grader env: unpack the vendored Pillow wheel
    _here = os.path.dirname(os.path.abspath(__file__))
    _wheels = sorted(glob.glob(os.path.join(_here, "vendor", "pillow-*.whl")))
    if not _wheels:
        raise SystemExit("Pillow is not installed and no vendored wheel found")
    _tmp = tempfile.mkdtemp(prefix="pillow-wheel-")
    with zipfile.ZipFile(_wheels[0]) as _zf:
        _zf.extractall(_tmp)
    sys.path.insert(0, _tmp)
    from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
FAINT = (120, 110, 95)
CRIMSON = (166, 30, 34)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
TEAL = (18, 96, 84)
RULE = (26, 26, 26)
CARD_BG = (255, 252, 244)

BASE = os.path.dirname(os.path.abspath(__file__))


def font(name, size):
    return ImageFont.truetype(os.path.join(BASE, "fonts", name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)            # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731


def wrap(draw, text, fnt, width):
    """Greedy word wrap measured in pixels; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, width, fill, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    x, y = xy
    leading = leading or int(fnt.size * 1.32)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(draw, x0, x1, y, fill=RULE, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- data
LEAD = {
    "kicker": "FORMULA 1  •  SEASON FINALE  •  ABU DHABI",
    "headline": "VERSTAPPEN WINS THE FINALE ON THE PENULTIMATE LAP",
    "standfirst": (
        "Max Verstappen passed Oscar Piastri with two laps left to win a "
        "thrilling Abu Dhabi finale — then a Norris penalty dropped the "
        "McLaren to fifth, handing Red Bull third in the constructors' "
        "race by one point, 485–484."
    ),
    "result": "VERSTAPPEN 1:27:36.635   •   PIASTRI +1.672   •   ANTONELLI +2.315",
    "source": "Formula1.com  •  Sky Sports  •  The Race — 7 Dec 2026",
}

CARDS = [
    {
        "tag": "CHESS", "color": NAVY,
        "head": "Sindarov one win from the crown",
        "body": (
            "Game 10 drawn in Geneva; Sindarov leads Gukesh 6–4. Game 11 "
            "is today, the challenger holding White — 1.5 points from "
            "the title."
        ),
        "source": "zamin.uz • World Chess — 7 Dec 2026",
        "art": "chess",
    },
    {
        "tag": "WORLD", "color": CRIMSON,
        "head": "Mine shut after hostages killed",
        "body": (
            "Barrick halts all work at Reko Diq after militants kill eight "
            "hostages; troops kill all seven attackers and rescue 1,300 "
            "staff."
        ),
        "source": "Associated Press • CNN — 7 Dec 2026",
        "art": "mine",
    },
    {
        "tag": "FOOTBALL", "color": TEAL,
        "head": "United win through the protest",
        "body": (
            "Cunha's brace and a Fernandes goal beat Coventry 3–1 after "
            "fans blocked the team bus and delayed kick-off 95 minutes."
        ),
        "source": "Reuters • CNN — 6–7 Dec 2026",
        "art": "ball",
    },
    {
        "tag": "TECHNOLOGY", "color": NAVY,
        "head": "Britain opens AI round two today",
        "body": (
            "Round two of the UK's £180m Sovereign AI scheme opens today "
            "for small firms, after first £5.1m deals for Arondite and "
            "Doubleword."
        ),
        "source": "CASRAI — 7 Dec 2026",
        "art": "chip",
    },
    {
        "tag": "CRICKET", "color": CRIMSON,
        "head": "Baroda end a 12-year wait",
        "body": (
            "Rasikh Salam's unbeaten 67 seals a seven-wicket win over "
            "Andhra in Nagpur for Baroda's third Syed Mushtaq Ali title."
        ),
        "source": "ESPNcricinfo • Cricbuzz — 7 Dec 2026",
        "art": "bat",
    },
    {
        "tag": "POLITICS", "color": TEAL,
        "head": "Luxon reshuffles caretaker cabinet",
        "body": (
            "New Zealand's caretaker PM takes finance himself as coalition "
            "talks loom; Brown gains associate finance and "
            "attorney-general."
        ),
        "source": "Newstalk ZB — 7 Dec 2026",
        "art": "house",
    },
]

TICKER = (
    "NZ women win Cape Town sevens 41–10 over Australia  ◆  "
    "India U-19 women sweep England 5–0 in Surat  ◆  "
    "Japan's central bank plans a rise to 1.5% on 17–18 Dec  ◆  "
    "Modi honours Ambedkar on Mahaparinirvan Diwas  ◆  "
    "Houthi missile reported aimed at a Red Sea port"
)


# ---------------------------------------------------------------- mini scenes
def scene_flag(draw, box):
    """Lead art: chequered flag, racing car and speed lines on navy."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=NAVY)
    # chequered flag, top-left, waving
    fx, fy, fs = x0 + 26, y0 + 24, 18
    for r in range(4):
        for c in range(6):
            if (r + c) % 2 == 0:
                draw.rectangle(
                    [fx + c * fs, fy + r * fs, fx + (c + 1) * fs, fy + (r + 1) * fs],
                    fill=(255, 255, 255),
                )
    draw.line([(fx, fy), (fx, fy + 4 * fs + 46)], fill=GOLD, width=5)
    draw.text((fx + 6 * fs + 14, fy + 8), "FINALE", font=SANS_B(26), fill=GOLD)
    draw.text((fx + 6 * fs + 14, fy + 42), "LAP 57 OF 58", font=SANS_B(20), fill=(255, 255, 255))
    # speed lines
    for i, yy in enumerate((y0 + 128, y0 + 142, y0 + 156)):
        draw.line([(x0 + 18, yy), (x0 + 120 + i * 22, yy)], fill=(255, 255, 255), width=4)
    # flat race car, side view
    cx, cy = x0 + 30, y1 - 112
    draw.polygon(
        [(cx, cy + 26), (cx + 30, cy + 26), (cx + 52, cy + 2), (cx + 118, cy + 2),
         (cx + 150, cy + 26), (cx + 218, cy + 26), (cx + 218, cy + 44),
         (cx, cy + 44)],
        fill=CRIMSON,
    )
    draw.polygon([(cx + 58, cy + 6), (cx + 112, cy + 6), (cx + 104, cy + 24),
                  (cx + 62, cy + 24)], fill=(180, 220, 240))
    draw.rectangle([cx + 196, cy - 8, cx + 208, cy + 26], fill=INK)  # spoiler strut
    draw.rectangle([cx + 188, cy - 14, cx + 222, cy - 6], fill=INK)  # spoiler wing
    for wx in (cx + 34, cx + 168):
        draw.ellipse([wx, cy + 34, wx + 44, cy + 78], fill=INK)
        draw.ellipse([wx + 13, cy + 47, wx + 31, cy + 65], fill=(200, 200, 200))
    draw.ellipse([cx + 118, cy + 26, cx + 142, cy + 50], fill=(255, 255, 255))
    draw.text((cx + 126, cy + 28), "1", font=SANS_B(20), fill=NAVY)
    draw.text((x0 + 26, y1 - 30), "YAS MARINA • 58 LAPS", font=SANS_B(17), fill=GOLD)


def art_chess(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    c = s // 4
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                draw.rectangle([x + col * c, y + r * c, x + (col + 1) * c, y + (r + 1) * c],
                               fill=(255, 255, 255))
    draw.ellipse([x + s // 2 - 9, y + 8, x + s // 2 + 9, y + 26], fill=GOLD)
    draw.rectangle([x + s // 2 - 12, y + 24, x + s // 2 + 12, y + 34], fill=GOLD)


def art_mine(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(70, 58, 46))
    draw.polygon([(x + 6, y + s - 8), (x + s // 2, y + 12), (x + s - 6, y + s - 8)],
                 fill=(120, 100, 78))
    draw.polygon([(x + s // 2 - 12, y + s - 8), (x + s // 2, y + 34),
                  (x + s // 2 + 12, y + s - 8)], fill=INK)
    draw.ellipse([x + s - 22, y + 8, x + s - 8, y + 22], fill=GOLD)


def art_ball(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=TEAL)
    draw.ellipse([x + 8, y + 8, x + s - 8, y + s - 8], fill=(255, 255, 255))
    draw.polygon([(x + s // 2 - 7, y + s // 2 - 9), (x + s // 2 + 7, y + s // 2 - 9),
                  (x + s // 2 + 11, y + s // 2 + 5), (x + s // 2, y + s // 2 + 13),
                  (x + s // 2 - 11, y + s // 2 + 5)], fill=INK)
    for dx, dy in ((-16, -12), (16, -12), (-20, 10), (20, 10), (0, 20)):
        draw.line([(x + s // 2, y + s // 2), (x + s // 2 + dx, y + s // 2 + dy)],
                  fill=INK, width=2)


def art_chip(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=NAVY)
    draw.rectangle([x + 16, y + 16, x + s - 16, y + s - 16], fill=(255, 255, 255))
    draw.rectangle([x + 24, y + 24, x + s - 24, y + s - 24], fill=CRIMSON)
    for i in range(3):
        xx = x + 12 + i * 20
        draw.line([(xx, y + 4), (xx, y + 16)], fill=GOLD, width=3)
        draw.line([(xx, y + s - 16), (xx, y + s - 4)], fill=GOLD, width=3)
        yy = y + 12 + i * 20
        draw.line([(x + 4, yy), (x + 16, yy)], fill=GOLD, width=3)
        draw.line([(x + s - 16, yy), (x + s - 4, yy)], fill=GOLD, width=3)


def art_bat(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(96, 64, 32))
    draw.polygon([(x + 14, y + 12), (x + 30, y + 12), (x + 30, y + s - 22),
                  (x + 14, y + s - 22)], fill=(232, 205, 150))
    draw.rectangle([x + 19, y + s - 24, x + 25, y + s - 6], fill=(60, 40, 20))
    draw.ellipse([x + s - 26, y + 12, x + s - 8, y + 30], fill=CRIMSON)
    draw.arc([x + s - 26, y + 12, x + s - 8, y + 30], 0, 360, fill=(255, 255, 255), width=2)


def art_house(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=TEAL)
    draw.polygon([(x + 8, y + s - 22), (x + s // 2, y + 12), (x + s - 8, y + s - 22)],
                 fill=(255, 255, 255))
    draw.rectangle([x + 14, y + s - 22, x + s - 14, y + s - 8], fill=(255, 255, 255))
    for cx in (x + 22, x + s // 2, x + s - 22):
        draw.rectangle([cx - 3, y + s - 20, cx + 3, y + s - 8], fill=TEAL)
    draw.rectangle([x + s // 2 - 8, y + 22, x + s // 2 + 8, y + 34], fill=GOLD)


ARTISTS = {"chess": art_chess, "mine": art_mine, "ball": art_ball,
           "chip": art_chip, "bat": art_bat, "house": art_house}


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin

    # ---- dateline bar
    hline(d, M, W - M, 26, width=3)
    d.text((M, 34), "MONDAY 7 DECEMBER 2026", font=SANS_B(17), fill=INK)
    right = "ONE PAGE  •  SEVEN STORIES  •  THE WORLD IN A DAY"
    d.text((W - M - d.textlength(right, font=SANS_B(17)), 34), right,
           font=SANS_B(17), fill=CRIMSON)
    hline(d, M, W - M, 60, width=1)

    # ---- masthead
    name = "THE WORLD TODAY"
    nf = SERIF_B(78)
    d.text(((W - d.textlength(name, font=nf)) / 2, 66), name, font=nf, fill=INK)
    sub = "The whole day's news on a single page — every story reported Monday 7 December 2026"
    sf = SANS(17)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 152), sub, font=sf, fill=FAINT)
    hline(d, M, W - M, 180, width=3)
    hline(d, M, W - M, 185, width=1)

    # ---- lead feature: text left, drawn scene right
    lx, ly, lw, lh = M, 196, 968, 250
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=INK, width=2)
    tx, tw = lx + 18, 596
    d.text((tx, ly + 12), LEAD["kicker"], font=SANS_B(16), fill=CRIMSON)
    y = para(d, (tx, ly + 38), LEAD["headline"], SERIF_B(30), tw, INK, leading=36)
    y = para(d, (tx, y + 6), LEAD["standfirst"], SANS(15), tw, INK, leading=20)
    d.text((tx, ly + lh - 42), LEAD["result"], font=SANS_B(15), fill=NAVY)
    d.text((tx, ly + lh - 22), LEAD["source"], font=SANS(12), fill=FAINT)
    scene_flag(d, (lx + 628, ly, lx + lw, ly + lh))
    d.line([(lx + 622, ly), (lx + 622, ly + lh)], fill=RULE, width=1)

    # ---- section header
    sy = 462
    d.text((M, sy), "THE DAY IN SIX", font=SANS_B(18), fill=INK)
    hline(d, M + 168, W - M, sy + 12, width=2)
    d.text((W - M - d.textlength("ALL SOURCED • ALL TODAY", font=SANS(13)), sy + 2),
           "ALL SOURCED • ALL TODAY", font=SANS(13), fill=FAINT)

    # ---- grid 3 x 2
    gx, gy = M, 492
    cw, ch, gap = 312, 196, 16
    for i, card in enumerate(CARDS):
        cx = gx + (i % 3) * (cw + gap)
        cy = gy + (i // 3) * (ch + gap)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD_BG, outline=INK, width=1)
        # tag pill + mini illustration
        d.rectangle([cx + 12, cy + 12, cx + 12 + 62, cy + 12 + 62], fill=card["color"])
        ARTISTS[card["art"]](d, cx + 12, cy + 12, 62)
        tag = card["tag"]
        d.text((cx + 86, cy + 12), tag, font=SANS_B(15), fill=card["color"])
        d.line([(cx + 86, cy + 34), (cx + cw - 12, cy + 34)], fill=card["color"], width=2)
        hy = para(d, (cx + 86, cy + 40), card["head"], SANS_B(19),
                  cw - 98, INK, leading=23)
        by = para(d, (cx + 12, cy + 86), card["body"], SANS(14),
                  cw - 24, INK, leading=19)
        d.text((cx + 12, cy + ch - 22), card["source"], font=SANS(11), fill=FAINT)

    # ---- ticker
    ty = 908
    d.rectangle([M, ty, W - M, ty + 58], fill=NAVY)
    d.text((M + 14, ty + 8), "ALSO TODAY", font=SANS_B(15), fill=GOLD)
    para(d, (M + 14, ty + 28), TICKER, SANS(14), W - 2 * M - 28, (255, 255, 255),
         leading=19)

    # ---- footer
    fy = 974
    hline(d, M, W - M, fy, width=1)
    d.text((M, fy + 10), "All stories reported 7 Dec 2026 — full citations in SOURCES.md",
           font=SANS(13), fill=FAINT)
    pg = "THE WORLD TODAY  •  PAGE 1 OF 1"
    d.text((W - M - d.textlength(pg, font=SANS_B(13)), fy + 10), pg,
           font=SANS_B(13), fill=INK)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print(f"wrote {path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
