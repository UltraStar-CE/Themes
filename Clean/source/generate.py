#!/usr/bin/env python3
"""Generate every texture of the Clean theme.

Clean derives from Modern (BaseTheme = Modern in Clean.ini) and only replaces
the textures that define its look: backgrounds, buttons, bars, panels, notes
and the score screen. All of them are drawn here from simple shapes; no
external image is used. The skin files (Midnight.ini, Aurora.ini, Ember.ini,
Forest.ini) are maintained by hand.

The engine stretches a texture to the widget's W x H, so a single square
button texture gives oval corners on wide buttons. Each button size used by
Clean therefore gets its own texture, drawn at that size so that every corner
has the same radius on screen.

Usage (needs Pillow), from the Themes repository root:
    python3 Clean/source/generate.py [output folder, default: Clean]
"""

import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

# Supersampling factor used before downscaling, for smooth edges.
SS = 4

# Skin name -> colors of the two soft glows of its background.
BACKGROUNDS = {
    "midnight": [(40, 110, 220), (20, 170, 190)],
    "aurora": [(140, 60, 220), (220, 60, 150)],
    "forest": [(30, 150, 90), (20, 140, 160)],
    "ember": [(220, 100, 40), (200, 50, 70)],
}
BG_BASE_TOP = (13, 16, 24)
BG_BASE_BOTTOM = (20, 24, 36)

# Buttons: texture pixels per canvas pixel (the canvas is 1067x600), corner
# radius and border width in canvas pixels.
TEXTURE_SCALE = 3
MAX_TEXTURE_WIDTH = 2048
RADIUS = 8
BORDER = 1
FILL_ALPHA = 225

# File name -> button size (W, H) in canvas pixels. The generic textures
# (Button, MainBar, SelectBG) keep their skin names and are drawn for their
# most common size.
BUTTONS = {
    "[main]button.png": (150, 50),
    "[main]button228x50.png": (228, 50),
    "[main]button228x62.png": (228, 62),
    "[main]button190x50.png": (190, 50),
    "[main]button154x40.png": (154, 40),
    "[main]button144x40.png": (144, 40),
    "[main]button120x30.png": (120, 30),
    "[main]button110x32.png": (110, 32),
    "[main]button160x25.png": (160, 25),
    "[main]button270x35.png": (270, 35),
    "[main]button290x28.png": (290, 28),
    "[main]button28x28.png": (28, 28),
    "[main]button300x40.png": (300, 40),
    "[main]button400x50.png": (400, 50),
    "[main]button520x78.png": (520, 78),
    "[main]button550x65.png": (550, 65),
    "[main]mainBar.png": (230, 40),
    "[main]mainBar330x35.png": (330, 35),
    "[main]mainBar200x40.png": (200, 40),
    "[main]mainBar250x35.png": (250, 35),
    "[main]mainBar948x35.png": (948, 35),
    "[main]selectbg.png": (400, 40),
    "[main]selectbg606x35.png": (606, 35),
    "[main]selectbg400x35.png": (400, 35),
    "[main]selectbg270x35.png": (270, 35),
    "[main]selectbg190x40.png": (190, 40),
    "[main]selectbg230x20.png": (230, 20),
}

ALL_CORNERS = (True, True, True, True)
TOP_CORNERS = (True, True, False, False)
BOTTOM_CORNERS = (False, False, True, True)

# Footer bar: dark, mostly opaque, with a thin light top edge. Leiste1 is
# colorized with the skin color, which only tints the accent stripe on its
# right edge (the fill is almost neutral).
BAR_FILL = (12, 13, 16, 205)
BAR_EDGE = (255, 255, 255, 46)
BAR_ACCENT = (40, 120, 230, 255)

# Info card under the selected cover (Chessboard and Roulette). The engine
# reloads SongSelection2 as a colorized texture every frame, which only
# replaces the hue, so the card color is baked into the texture (GrayDark).
CARD_COLOR = (44, 50, 62)

# Score screen bars (Colorized: the player color replaces the hue, the three
# shades are kept through saturation and value). The column is a glass box
# with the player-colored end cap below it, both as wide as the bars plus a
# 4 px margin on each side.
SHADES = {"dark": (25, 80, 180), "light": (45, 130, 235),
          "lightest": (110, 185, 255)}
SCORE_COLUMN = (103, 330)
SCORE_ENDCAP = (103, 30)
SCORE_BAR = (95, 8)


def rounded_rect(size, radius, fill=(255, 255, 255, 255), outline=None, width=0):
    """Anti-aliased RGBA rounded rectangle, at the size of the texture."""
    w, h = size
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle(
        (0, 0, w * SS - 1, h * SS - 1), radius=radius * SS, fill=fill,
        outline=outline, width=width * SS)
    return big.resize((w, h), Image.LANCZOS)


def rounded(width, height, radius=None, corners=ALL_CORNERS,
            color=(255, 255, 255), fill_alpha=FILL_ALPHA,
            border_alpha=255, border=BORDER):
    """Rounded rectangle for a widget of width x height canvas pixels, drawn
    at TEXTURE_SCALE so that its corners keep their radius on screen."""
    scale = TEXTURE_SCALE
    if width * scale > MAX_TEXTURE_WIDTH:
        scale = MAX_TEXTURE_WIDTH // width
    if radius is None:
        radius = min(RADIUS, height / 4)
    ss = scale * SS
    w, h = width * ss, height * ss
    image = Image.new("RGBA", (w, h), color + (0,))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius * ss,
                           fill=color + (border_alpha,), corners=corners)
    if border:
        inset = border * ss
        draw.rounded_rectangle((inset, inset, w - 1 - inset, h - 1 - inset),
                               radius=max(0, (radius - border) * ss),
                               fill=color + (fill_alpha,), corners=corners)
    image = image.resize((width * scale, height * scale), Image.LANCZOS)
    return keep_color(image, color)


def keep_color(image, color):
    """Give fully transparent pixels the shape's color: bilinear filtering in
    the game would otherwise blend a dark fringe into the edges."""
    r, g, b, a = image.split()
    mask = a.point(lambda v: 255 if v == 0 else 0)
    rgb = Image.merge("RGB", (r, g, b))
    rgb.paste(Image.new("RGB", image.size, color), mask=mask)
    return Image.merge("RGBA", (*rgb.split(), a))


def vertical_gradient(size, top, bottom):
    w, h = size
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        col.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return col.resize((w, h))


def background(glows, size=(1920, 1080), seed=1):
    """Dark background with two large, very soft colored glows and fine grain."""
    w, h = size
    img = vertical_gradient(size, BG_BASE_TOP, BG_BASE_BOTTOM).convert("RGBA")

    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    spots = [(0.05, -0.05, 0.28, 60), (0.98, 1.08, 0.32, 45)]
    for (cx, cy, r, alpha), color in zip(spots, glows):
        rr = int(r * w)
        d.ellipse((int(cx * w) - rr, int(cy * h) - rr, int(cx * w) + rr, int(cy * h) + rr),
                  fill=color + (alpha,))
    glow = glow.filter(ImageFilter.GaussianBlur(w // 10))
    img = Image.alpha_composite(img, glow)

    # Grain prevents visible banding of the gradients once JPEG-compressed.
    rnd = random.Random(seed)
    noise = Image.new("L", (w // 2, h // 2))
    noise.putdata([rnd.randint(118, 138) for _ in range((w // 2) * (h // 2))])
    noise = noise.resize(size).convert("RGBA")
    noise.putalpha(10)
    img = Image.alpha_composite(img, noise)
    return img.convert("RGB")


def bar(width, height, stripe=0):
    image = Image.new("RGBA", (width, height), BAR_FILL)
    image.alpha_composite(Image.new("RGBA", (width, 2), BAR_EDGE), (0, 0))
    if stripe:
        image.paste(Image.new("RGBA", (stripe, height), BAR_ACCENT), (width - stripe, 0))
    return image


def write_backgrounds():
    for name, glows in BACKGROUNDS.items():
        background(glows).save(OUT / f"[bg-main]{name}.jpg", quality=92)


def write_menus():
    for name, (width, height) in BUTTONS.items():
        rounded(width, height).save(OUT / name)
    # Fading highlight of buttons (unused while Fade = 0): slightly
    # translucent fill with an opaque rim, multiplied by the button color.
    rounded_rect((64, 64), 16, fill=(255, 255, 255, 225), outline=(255, 255, 255, 255),
                 width=2).save(OUT / "[helper]buttonFade.png")

    bar(256, 64, stripe=3).save(OUT / "[special]bar1.png")
    bar(64, 64).save(OUT / "[special]bar2.png")

    # Song selection: info card (rounded bottom corners only, so it joins the
    # square cover), Roulette arrows, and List rows (Colorized: selected row
    # opaque, other rows faint).
    rounded(260, 150, corners=BOTTOM_CORNERS, color=CARD_COLOR,
            border=0).save(OUT / "[main]songSelection2.png")
    arrows = Image.new("RGBA", (488, 400), (0, 0, 0, 0))
    for x0, pts in [(0, [(26, 14), (14, 0), (26, -14)]), (440, [(22, 14), (34, 0), (22, -14)])]:
        knob = rounded_rect((48, 72), 24, fill=(40, 120, 230, 255))
        ImageDraw.Draw(knob).polygon([(px, 36 + py) for px, py in pts], fill=(255, 255, 255, 255))
        arrows.alpha_composite(knob, (x0, 164))
    arrows.save(OUT / "[main]songSelection1.png")
    rounded_rect((64, 64), 16, fill=(40, 120, 230, 255)).save(OUT / "[main]songSelection5.png")
    rounded_rect((64, 64), 16, fill=(40, 120, 230, 70)).save(OUT / "[main]songSelection4.png")

    # Popup menus (song menu, jump-to): dark panel and rounded highlight.
    # rectangle.png replaces Modern's rectangle.jpg (saturated so that the
    # Colorized type turns it into the accent color). It is drawn for the
    # 220x25 rows of the song menu, so its corners are not stretched there.
    rounded(220, 25, radius=6, color=(40, 120, 230), fill_alpha=255,
            border=0).save(OUT / "[helper]rectangle.png")

    # Party round screen (Colorized: the skin color sets the hue, the texture
    # keeps its saturation and brightness). Round table header and round
    # title in the accent color, table rows and round description as dark
    # panels (GrayDark).
    for fname, (width, height), color in [
            ("[party]roundBG1.png", (330, 24), (40, 120, 230)),
            ("[party]roundBG2.png", (330, 20), (44, 50, 62)),
            ("[party]roundBG3.png", (300, 50), (40, 120, 230)),
            ("[party]roundBG4.png", (700, 30), (44, 50, 62))]:
        rounded(width, height, color=color, fill_alpha=255,
                border=0).save(OUT / fname)
    for fname, size in [("[interface]dialog_backgroundtop.png", (800, 400)),
                        ("[interface]dialog_backgroundtop2.png", (800, 320))]:
        rounded_rect(size, 24, fill=(24, 28, 38, 245), outline=(70, 80, 100, 255),
                     width=2).save(OUT / fname)

    # Dialogs and popups: dark panels with a thin border. They are drawn with
    # Color = White / Type = Transparent, so the baked-in color is what shows.
    for fname, size in [("[interface]dialog_background.png", (800, 400)),
                        ("[interface]dialog_background2.png", (800, 400)),
                        ("[menu]popUpFG.png", (600, 400))]:
        rounded_rect(size, 28, fill=(24, 28, 38, 245), outline=(70, 80, 100, 255),
                     width=2).save(OUT / fname)


def capsule_parts(fill, outline, size=64):
    """Left cap, middle and right cap of a flat capsule (notes are drawn as
    left + stretched middle + right). Saturated colors are needed because
    note textures are Colorized (the hue is replaced by the player color)."""
    big = rounded_rect((size * 2, size), size // 2 - 4, fill=fill, outline=outline, width=3)
    # leave a small transparent margin above and below the note
    full = Image.new("RGBA", (size * 2, size), (0, 0, 0, 0))
    full.alpha_composite(big.resize((size * 2, size - 8)), (0, 4))
    half = size // 2
    return (full.crop((0, 0, half, size)), full.crop((size - half, 0, size + half, size)),
            full.crop((size * 2 - half, 0, size * 2, size)))


def write_sing():
    # Dark translucent lyrics bars and time bar.
    for fname in ["[sing]textBar.png", "[sing]textBarDuet.png"]:
        rounded_rect((1560, 170), 22, fill=(14, 17, 24, 200)).save(OUT / fname)
    rounded_rect((1560, 40), 20, fill=(38, 44, 58, 255)).save(OUT / "[sing]timeBarBG.png")

    # notes to sing (player color) and already sung notes (lighter)
    for prefix, fill, outline in [
        ("notes", (40, 120, 230, 255), (20, 70, 160, 255)),
        ("notesPlain", (170, 180, 200, 255), (110, 120, 140, 255)),
    ]:
        left, mid, right = capsule_parts(fill, outline)
        left.save(OUT / f"[sing]{prefix}Left.png")
        mid.save(OUT / f"[sing]{prefix}Mid.png")
        right.save(OUT / f"[sing]{prefix}Right.png")

    # soft glow behind sung notes
    glow = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((16, 14, 112, 50), radius=18, fill=(40, 120, 230, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    glow.crop((0, 0, 32, 64)).save(OUT / "[sing]notesBgLeft.png")
    glow.crop((48, 0, 80, 64)).save(OUT / "[sing]notesBgMid.png")
    glow.crop((96, 0, 128, 64)).save(OUT / "[sing]notesBgRight.png")

    # score box and line rating popup ("great!", "awful!"): Colorized
    rounded_rect((256, 96), 16, fill=(40, 120, 230, 255)).save(OUT / "[sing]scoreBg.png")
    rounded_rect((256, 90), 22, fill=(40, 190, 90, 255)).save(OUT / "[sing]lineBonusPopUp.png")

    # rating meter under the score (drawn as is): dark track, thin frame
    rounded_rect((256, 32), 8, fill=(30, 35, 46, 255)).save(OUT / "[sing]singBarBack.png")
    rounded_rect((256, 32), 8, fill=(0, 0, 0, 0), outline=(255, 255, 255, 70),
                 width=2).save(OUT / "[sing]singBarFront.png")

    # player badge behind "P1".."P6" (Colorized)
    rounded_rect((64, 64), 14, fill=(40, 120, 230, 255)).save(OUT / "[sing]p.png")


def write_score():
    for name, color in SHADES.items():
        Image.new("RGBA", (128, 32), color + (255,)).save(OUT / f"[score]level_{name}.png")
        rounded(*SCORE_BAR, radius=4, corners=TOP_CORNERS, color=color,
                border=0).save(OUT / f"[score]level_{name}_round.png")
        rounded_rect((64, 64), 14, fill=color + (255,)).save(OUT / f"[score]bar_box_{name}.png")
    Image.new("RGBA", (128, 32), SHADES["light"] + (255,)).save(OUT / "[score]level.png")
    rounded(*SCORE_BAR, radius=4, corners=TOP_CORNERS, color=SHADES["light"],
            border=0).save(OUT / "[score]levelRound.png")

    rounded(*SCORE_COLUMN, corners=TOP_CORNERS, fill_alpha=18,
            border_alpha=60).save(OUT / "[score]glass_box.png")
    rounded(*SCORE_ENDCAP, corners=BOTTOM_CORNERS, color=SHADES["light"],
            border=0).save(OUT / "[score]endcap.png")

    # Separator lines. Modern's skin refers to "[score]line.png" while the file
    # is "Line.png", which only works on case-insensitive file systems.
    line = Image.new("RGBA", (256, 8), (255, 255, 255, 0))
    line.paste(Image.new("RGBA", (256, 2), (255, 255, 255, 200)), (0, 3))
    line.save(OUT / "[score]line.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    write_backgrounds()
    write_menus()
    write_sing()
    write_score()
    print(f"Clean textures written to {OUT}")
