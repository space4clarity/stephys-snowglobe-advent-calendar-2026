"""Generate crisp pixel-art PWA icons from the Day 1 Cozy Cabin snow globe sprite."""

import os
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(BASE_DIR, "icons")
SHEET_PATH = os.path.join(BASE_DIR, "sheets", "day01_cozy_cabin_sheet.png")

BG_DEEP = (17, 21, 36, 255)
BG_GLOW = (34, 46, 82, 255)
BRASS = (232, 186, 84, 255)


def make_icon(sprite_64, size, pad_ratio=0.10, border=True):
    canvas = Image.new("RGBA", (size, size), BG_DEEP)
    draw = ImageDraw.Draw(canvas)
    # Subtle circular winter glow behind globe
    r = int(size * 0.42)
    cx = cy = size // 2
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BG_GLOW)
    if border:
        b = max(2, size // 48)
        draw.rectangle((b, b, size - b - 1, size - b - 1), outline=BRASS, width=b)

    # Fit 64x64 sprite at crisp integer/nearest-neighbor scale
    target = int(size * (1.0 - 2.0 * pad_ratio))
    # Snap to nearest multiple of 64 if >= 64 for ultra-sharp pixels, else direct nearest
    if target >= 128:
        mult = max(1, target // 64)
        spr_size = mult * 64
    else:
        spr_size = target
    spr = sprite_64.resize((spr_size, spr_size), Image.NEAREST)
    ox = (size - spr_size) // 2
    oy = (size - spr_size) // 2
    canvas.alpha_composite(spr, (ox, oy))
    return canvas


def main():
    os.makedirs(ICON_DIR, exist_ok=True)
    sheet = Image.open(SHEET_PATH).convert("RGBA")
    # Frame 1 (x=64..128, y=0..64) has bright window glow + glass glint
    sprite = sheet.crop((64, 0, 128, 64))

    make_icon(sprite, 192, pad_ratio=0.06, border=True).save(os.path.join(ICON_DIR, "icon-192.png"))
    make_icon(sprite, 512, pad_ratio=0.06, border=True).save(os.path.join(ICON_DIR, "icon-512.png"))
    # Maskable icon uses generous safe-zone padding (20%) with no outer border
    make_icon(sprite, 512, pad_ratio=0.18, border=False).save(os.path.join(ICON_DIR, "icon-maskable-512.png"))
    make_icon(sprite, 180, pad_ratio=0.08, border=False).save(os.path.join(ICON_DIR, "apple-touch-icon.png"))

    fav = make_icon(sprite, 64, pad_ratio=0.0, border=False)
    fav.save(os.path.join(BASE_DIR, "favicon.ico"), format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print("Generated PWA icons in:", ICON_DIR)


if __name__ == "__main__":
    main()
