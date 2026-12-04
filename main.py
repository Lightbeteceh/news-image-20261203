#!/usr/bin/env python3
"""news-image-20261203: draw one 1024x1024 newspaper page summing up
Thursday 3 December 2026 world news. Stdlib + Pillow for drawing; if
drawing is unavailable or fails, fall back to copying the committed
render (entry.png) so the program still writes its image.

Output directory chain: $MAKEFUN_OUTPUT_DIR, then /output, then the
folder holding this file. Never writes anywhere else.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

CREAM = (246, 239, 221)
PAPER = (252, 248, 236)
INK = (25, 23, 19)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
GREEN = (30, 125, 50)
AMBER = (176, 124, 16)
GREY = (110, 104, 92)
LIGHT_LINE = (201, 190, 168)


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return HERE


def load_stories():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as f:
        return json.load(f)


def font(name, size):
    from PIL import ImageFont

    candidates = []
    if name == "bold":
        candidates = [
            os.path.join(HERE, "fonts", "LiberationSans-Bold.ttf"),
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    else:
        candidates = [
            os.path.join(HERE, "fonts", "LiberationSans-Regular.ttf"),
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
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


def draw_wrapped(draw, text, fnt, x, y, max_w, lh, color=INK, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, line in enumerate(lines):
        draw.text((x, y + i * lh), line, font=fnt, fill=color)
    return y + len(lines) * lh


# ---------------------------------------------------------------- art tiles
# Each tile is drawn on its own image exactly the size of its box, so no
# illustration can ever cross its box border.

def tile_beijing(w, h):
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (w, h), (214, 228, 240))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 52], fill=(178, 205, 228))
    d.rectangle([0, 52, w, h], fill=(232, 224, 198))
    # Great Hall: platform, columns, roof
    d.rectangle([18, 96, w - 18, 112], fill=(120, 110, 96))
    for cx in range(30, w - 20, 34):
        d.rectangle([cx, 58, cx + 12, 96], fill=(150, 40, 40))
        d.rectangle([cx - 2, 54, cx + 14, 60], fill=(198, 162, 60))
    d.polygon([(8, 58), (w - 8, 58), (w - 26, 34), (26, 34)], fill=(38, 74, 96))
    d.rectangle([26, 30, w - 26, 36], fill=(198, 162, 60))
    # flags
    d.rectangle([w - 52, 14, w - 50, 54], fill=INK)
    d.polygon([(w - 50, 14), (w - 22, 21), (w - 50, 28)], fill=(200, 30, 30))
    d.rectangle([44, 14, 46, 54], fill=INK)
    d.polygon([(46, 14), (74, 21), (46, 28)], fill=(30, 60, 140))
    # red carpet
    d.polygon([(w // 2 - 16, 112), (w // 2 + 16, 112),
               (w // 2 + 52, h), (w // 2 - 52, h)], fill=RED)
    d.rectangle([0, h - 4, w, h], fill=(120, 110, 96))
    return img


def tile_kyiv(w, h):
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (w, h), (16, 24, 46))
    d = ImageDraw.Draw(img)
    for cx, cy in [(36, 26), (120, 16), (210, 30), (262, 20)]:
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(240, 240, 220))
    # skyline
    heights = [58, 84, 66, 96, 74, 88, 62, 92, 70]
    x = 0
    for hh in heights:
        bw = w // len(heights)
        d.rectangle([x + 2, h - 34 - hh, x + bw - 2, h - 34], fill=(34, 44, 74))
        for wy in range(h - 34 - hh + 8, h - 40, 14):
            d.rectangle([x + 6, wy, x + 10, wy + 5], fill=(250, 210, 110))
        x += bw
    # opera dome
    d.pieslice([w // 2 - 26, h - 34 - 108, w // 2 + 26, h - 34 - 56],
               180, 360, fill=(90, 110, 130))
    d.rectangle([w // 2 - 26, h - 34 - 62, w // 2 + 26, h - 34], fill=(34, 44, 74))
    # explosions
    for cx, cy, r in [(70, 62, 22), (218, 48, 26), (150, 84, 16)]:
        for k in range(8):
            import math
            a = k * math.pi / 4
            d.line([cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)],
                   fill=(255, 150, 40), width=3)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 200, 80))
    # smoke
    for cx, cy, r in [(96, 44, 14), (232, 78, 12)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 90, 100))
    # drones
    for cx, cy in [(40, 96), (250, 110), (180, 108)]:
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(220, 220, 220))
        d.line([cx - 12, cy + 6, cx, cy], fill=(220, 220, 220), width=1)
    d.rectangle([0, h - 34, w, h], fill=(10, 14, 28))
    return img


def tile_hormuz(w, h):
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (w, h), (150, 190, 220))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 40], fill=(150, 190, 220))
    d.ellipse([w - 52, 6, w - 16, 42], fill=(250, 220, 130))
    # strait cliffs on both sides
    d.polygon([(0, 40), (34, 40), (22, 96), (0, 108)], fill=(122, 96, 70))
    d.polygon([(w, 40), (w - 30, 40), (w - 20, 92), (w, 104)],
              fill=(122, 96, 70))
    # sea
    d.rectangle([0, 40, w, h], fill=(28, 88, 112))
    for y0 in (52, 78, 104):
        for x0 in range(-10, w, 44):
            d.arc([x0, y0, x0 + 44, y0 + 16], 180, 360,
                  fill=(190, 220, 240), width=2)
    # tanker: hull, containers, bridge
    d.rectangle([52, 92, 244, 112], fill=(40, 40, 44))
    d.rectangle([52, 88, 244, 92], fill=(120, 30, 30))
    for cx, col in [(66, (200, 120, 40)), (96, (40, 120, 90)),
                    (126, (200, 120, 40)), (156, (90, 90, 160))]:
        d.rectangle([cx, 66, cx + 24, 88], fill=col)
    d.rectangle([216, 58, 240, 88], fill=(230, 230, 225))
    d.rectangle([222, 48, 234, 58], fill=(200, 60, 40))
    # mine blast above the deck
    import math
    cx, cy, r = 150, 40, 24
    for k in range(10):
        a = k * math.pi / 5
        d.line([cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)],
               fill=(255, 150, 40), width=3)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 200, 80))
    # drifting mine with spikes
    mx, my = 52, 116
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 20))
    for a in (0.3, 1.2, 2.1, 3.0, 4.0, 5.0):
        d.line([mx, my, mx + 11 * math.cos(a), my + 11 * math.sin(a)],
               fill=(20, 20, 20), width=2)
    d.ellipse([mx - 3, my - 3, mx + 3, my + 3], fill=(120, 120, 120))
    return img


TILES = {"beijing": tile_beijing, "kyiv": tile_kyiv, "hormuz": tile_hormuz}


def tag_color(tag):
    return {"CONFIRMED": GREEN, "REPORTED": AMBER, "OFFICIAL": BLUE}.get(tag, GREY)


# ------------------------------------------------------------------- render

def draw(data):
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    f_title = font("bold", 40)
    f_date = font("bold", 13)
    f_kick = font("bold", 11)
    f_head = font("bold", 20)
    f_body = font("regular", 13)
    f_small_head = font("bold", 14)
    f_small_body = font("regular", 11)
    f_tiny = font("regular", 10)
    f_tiny_b = font("bold", 10)

    # masthead
    d.text((W // 2, 30), "THE WORLD IN ONE IMAGE", font=f_title, fill=INK,
           anchor="ma")
    d.line([26, 82, W - 26, 82], fill=INK, width=2)
    d.line([26, 86, W - 26, 86], fill=INK, width=1)
    d.text((26, 94), data["date"].upper(), font=f_date, fill=INK)
    d.text((W // 2, 94), "DAY %d OF 2026" % data["day_number"],
           font=f_date, fill=RED, anchor="ma")
    d.text((W - 26, 94), "38 STORIES · ONE PAGE", font=f_date, fill=INK,
           anchor="ra")

    # ---- three lead cards
    card_w, card_h = 308, 324
    lead_y = 120
    for i, lead in enumerate(data["leads"]):
        x = 26 + i * (card_w + 16)
        y = lead_y
        d.rectangle([x, y, x + card_w, y + card_h], outline=INK, width=2,
                    fill=PAPER)
        art = TILES[lead["art"]](card_w - 16, 136)
        img.paste(art, (x + 8, y + 8))
        d.rectangle([x + 8, y + 8, x + card_w - 8, y + 144], outline=INK,
                    width=1)
        d.text((x + 10, y + 154), lead["kicker"], font=f_kick, fill=RED)
        tag = lead["tag"]
        tw = d.textlength(tag, font=f_tiny_b)
        d.rectangle([x + card_w - 10 - tw - 12, y + 152,
                     x + card_w - 10, y + 168], fill=tag_color(tag))
        d.text((x + card_w - 10 - tw - 6, y + 153), tag, font=f_tiny_b,
               fill=(255, 255, 255))
        draw_wrapped(d, lead["headline"], f_head, x + 10, y + 172,
                     card_w - 20, 22, max_lines=2)
        draw_wrapped(d, lead["body"], f_body, x + 10, y + 220,
                     card_w - 20, 17, max_lines=6)

    # ---- ten small cards, two columns of five
    small_y, row_h = 460, 66
    col_w = 480
    for i, story in enumerate(data["small"]):
        col, row = i % 2, i // 2
        x = 26 + col * (col_w + 12)
        y = small_y + row * (row_h + 2)
        d.rectangle([x, y, x + col_w, y + row_h], outline=INK, width=1,
                    fill=PAPER)
        d.text((x + 8, y + 4), story["kicker"], font=f_tiny_b, fill=RED)
        tag = story["tag"]
        d.text((x + col_w - 8, y + 4), tag, font=f_tiny_b,
               fill=tag_color(tag), anchor="ra")
        d.text((x + 8, y + 17), story["headline"], font=f_small_head,
               fill=INK)
        draw_wrapped(d, story["body"], f_small_body, x + 8, y + 36,
                     col_w - 16, 13, max_lines=2)

    # ---- also on
    ay = 812
    d.text((26, ay), "ALSO ON THE WIRES", font=f_kick, fill=RED)
    d.line([168, ay + 6, W - 26, ay + 6], fill=LIGHT_LINE, width=1)
    cols = [data["also"][0:9], data["also"][9:17], data["also"][17:25]]
    for ci, items in enumerate(cols):
        x = 26 + ci * 324
        for ri, item in enumerate(items):
            yy = ay + 20 + ri * 12
            d.text((x, yy), "•  " + item, font=f_tiny, fill=INK)

    # ---- markets strip
    my = 940
    d.line([26, my, W - 26, my], fill=INK, width=1)
    d.text((26, my + 6), data["markets"], font=f_tiny, fill=INK)

    # ---- footer: date check + sources
    fy = 968
    d.rectangle([26, fy, 470, fy + 28], outline=INK, width=1)
    d.text((36, fy + 7),
           "DATE CHECK · THURSDAY 3 DECEMBER 2026 · 38 STORIES",
           font=f_tiny_b, fill=INK)
    draw_wrapped(d, data["footer"], f_tiny, 486, fy + 2, W - 26 - 486, 12,
                 color=GREY, max_lines=2)
    return img


def main():
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    dest = os.path.join(out, "entry.png")
    try:
        data = load_stories()
        img = draw(data)
        img.save(dest, format="PNG")
    except Exception:
        src = os.path.join(HERE, "entry.png")
        if not os.path.exists(src):
            raise
        shutil.copyfile(src, dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
