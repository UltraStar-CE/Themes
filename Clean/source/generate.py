#!/usr/bin/env python3
"""Generate the Clean footer bar, rounded buttons, info card and score column.

The engine stretches a button texture to the button's W x H, so a single
square texture gives oval corners on wide buttons. Each button size used by
Clean therefore gets its own texture, drawn at that size so that every corner
has the same radius on screen.

Usage (needs Pillow), from the Themes repository root:
    python3 Clean/source/generate.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent

# Supersampling factor used before downscaling, for smooth edges.
SUPERSAMPLE = 4
# Texture pixels per canvas pixel (the canvas is 1067x600).
TEXTURE_SCALE = 3
MAX_TEXTURE_WIDTH = 2048

# Corner radius and border width in canvas pixels.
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
    "[main]mainBar.png": (230, 40),
    "[main]mainBar330x35.png": (330, 35),
    "[main]mainBar200x40.png": (200, 40),
    "[main]mainBar250x35.png": (250, 35),
    "[main]mainBar948x35.png": (948, 35),
    "[main]selectbg.png": (400, 40),
    "[main]selectbg606x35.png": (606, 35),
    "[main]selectbg400x35.png": (400, 35),
    "[main]selectbg360x35.png": (360, 35),
    "[main]selectbg230x20.png": (230, 20),
}

# Footer bar: dark, mostly opaque, with a thin light top edge. Leiste1 is
# colorized with the skin color, which only tints the accent stripe on its
# right edge (the fill is almost neutral).
BAR_FILL = (12, 13, 16, 205)
BAR_EDGE = (255, 255, 255, 46)
BAR_ACCENT = (40, 120, 230, 255)


ALL_CORNERS = (True, True, True, True)
TOP_CORNERS = (True, True, False, False)
BOTTOM_CORNERS = (False, False, True, True)

# Info card under the selected cover (Chessboard and Roulette). The engine
# reloads SongSelection2 as a colorized texture every frame, which only
# replaces the hue, so the card color is baked into the texture (GrayDark).
CARD_COLOR = (44, 50, 62)

# Score screen column: glass box with the player-colored end cap below it,
# both as wide as the bars plus a 4 px margin on each side.
SCORE_COLUMN = (103, 330)
SCORE_ENDCAP = (103, 30)
SCORE_BAR = (95, 8)
SCORE_COLORS = {
    "levelRound": (45, 130, 235),
    "level_dark_round": (25, 80, 180),
    "level_light_round": (45, 130, 235),
    "level_lightest_round": (110, 185, 255),
}


def rounded(width, height, radius=None, corners=ALL_CORNERS,
            color=(255, 255, 255), fill_alpha=FILL_ALPHA,
            border_alpha=255, border=BORDER):
    scale = TEXTURE_SCALE
    if width * scale > MAX_TEXTURE_WIDTH:
        scale = MAX_TEXTURE_WIDTH // width
    if radius is None:
        radius = min(RADIUS, height / 4)
    ss = scale * SUPERSAMPLE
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
    base = Image.new("RGB", image.size, color)
    rgb = Image.merge("RGB", (r, g, b))
    rgb.paste(base, mask=mask)
    return Image.merge("RGBA", (*rgb.split(), a))


def bar(width, height, stripe=0):
    image = Image.new("RGBA", (width, height), BAR_FILL)
    edge = Image.new("RGBA", (width, 2), BAR_EDGE)
    image.alpha_composite(edge, (0, 0))
    if stripe:
        image.paste(Image.new("RGBA", (stripe, height), BAR_ACCENT),
                    (width - stripe, 0))
    return image


def main():
    for name, (width, height) in BUTTONS.items():
        rounded(width, height).save(OUT / name)
    rounded(260, 150, corners=BOTTOM_CORNERS, color=CARD_COLOR,
            border=0).save(OUT / "[main]songSelection2.png")
    rounded(*SCORE_COLUMN, corners=TOP_CORNERS, fill_alpha=18,
            border_alpha=60).save(OUT / "[score]glass_box.png")
    rounded(*SCORE_ENDCAP, corners=BOTTOM_CORNERS, color=(45, 130, 235),
            border=0).save(OUT / "[score]endcap.png")
    for name, color in SCORE_COLORS.items():
        rounded(*SCORE_BAR, radius=4, corners=TOP_CORNERS, color=color,
                border=0).save(OUT / f"[score]{name}.png")
    bar(256, 64, stripe=3).save(OUT / "[special]bar1.png")
    bar(64, 64).save(OUT / "[special]bar2.png")


if __name__ == "__main__":
    main()
