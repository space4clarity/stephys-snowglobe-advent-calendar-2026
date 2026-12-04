"""
12 Unique Pixel Diorama Snow Globes — Advent Calendar Generator
Generates 12 distinct 64x64 pixel-art snow globe dioramas, each with:
- 8 seamless looping animation frames
- Animated 4x nearest-neighbor GIF (256x256)
- Native 4x2 transparent sprite sheet PNG (256x128)
- Master 4x3 preview contact sheet of all 12 globes
- manifest.json for the interactive Advent Calendar
"""

import json
import math
import os
from PIL import Image, ImageDraw

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
GIF_DIR = os.path.join(OUT_DIR, "gifs")
SHEET_DIR = os.path.join(OUT_DIR, "sheets")

FRAME_W = 64
FRAME_H = 64
NUM_FRAMES = 8
CX = 31.5
CY = 27.5
R_INNER = 21.6
R_RIM = 22.8
R_OUTLINE = 23.9

# Base palette colors (RGBA)
C = {
    "transparent": (0, 0, 0, 0),
    "ink": (22, 21, 34, 255),
    "snow_bright": (245, 249, 255, 255),
    "snow_mid": (212, 229, 247, 255),
    "snow_shadow": (156, 184, 217, 255),
    "snow_deep": (112, 142, 181, 255),
    "pine_dark": (24, 58, 52, 255),
    "pine_mid": (38, 90, 74, 255),
    "pine_light": (60, 124, 96, 255),
    "wood_dark": (62, 31, 23, 255),
    "wood_mid": (106, 56, 38, 255),
    "wood_light": (148, 85, 56, 255),
    "wood_hi": (176, 108, 72, 255),
    "stone_dark": (68, 73, 92, 255),
    "stone_mid": (98, 104, 126, 255),
    "stone_light": (134, 142, 166, 255),
    "win_hot": (255, 246, 188, 255),
    "win_warm": (255, 204, 84, 255),
    "win_orange": (235, 138, 48, 255),
    "brass_hi": (255, 240, 174, 255),
    "brass_mid": (232, 186, 84, 255),
    "brass_dark": (166, 118, 42, 255),
    "brass_deep": (110, 72, 26, 255),
    "silver_hi": (236, 244, 255, 255),
    "silver_mid": (176, 194, 218, 255),
    "silver_dark": (118, 136, 164, 255),
    "silver_deep": (74, 88, 114, 255),
    "red_hi": (244, 96, 108, 255),
    "red_mid": (208, 48, 64, 255),
    "red_dark": (146, 28, 44, 255),
    "red_deep": (96, 18, 30, 255),
    "green_hi": (88, 168, 116, 255),
    "green_mid": (46, 118, 78, 255),
    "green_dark": (26, 76, 52, 255),
    "green_deep": (16, 48, 34, 255),
    "navy_hi": (92, 122, 172, 255),
    "navy_mid": (52, 74, 118, 255),
    "navy_dark": (32, 46, 82, 255),
    "navy_deep": (20, 28, 54, 255),
    "ice_hi": (210, 242, 255, 255),
    "ice_mid": (142, 206, 242, 255),
    "ice_dark": (84, 148, 198, 255),
    "ice_deep": (52, 98, 146, 255),
    "gold_star": (255, 232, 118, 255),
    "carrot": (245, 128, 44, 255),
    "glass_rim": (164, 208, 240, 255),
    "glass_hi": (236, 248, 255, 255),
    "glass_tint": (186, 224, 255, 40),
    "glass_shadow": (20, 32, 64, 46),
    "flake_fg": (255, 255, 255, 255),
    "flake_bg": (196, 220, 245, 205),
    "shadow_base": (16, 16, 28, 72),
}


# ---------- Core Pixel Drawing Primitives ----------

def inside_globe(x, y, radius=R_INNER):
    dx = x - CX
    dy = y - CY
    return (dx * dx + dy * dy) <= (radius * radius)


def put_px(img, x, y, color, clip_globe=False):
    ix, iy = int(round(x)), int(round(y))
    if not (0 <= ix < FRAME_W and 0 <= iy < FRAME_H):
        return
    if clip_globe and not inside_globe(ix, iy):
        return
    if color[3] == 255:
        img.putpixel((ix, iy), color)
    elif color[3] > 0:
        bg = img.getpixel((ix, iy))
        a = color[3] / 255.0
        inv = 1.0 - a
        bga = bg[3] / 255.0
        out_a = a + bga * inv
        if out_a <= 0:
            return
        r = int((color[0] * a + bg[0] * bga * inv) / out_a)
        g = int((color[1] * a + bg[1] * bga * inv) / out_a)
        b = int((color[2] * a + bg[2] * bga * inv) / out_a)
        img.putpixel((ix, iy), (r, g, b, int(out_a * 255)))


def draw_rect(img, x0, y0, x1, y1, color, clip_globe=False):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            put_px(img, x, y, color, clip_globe)


def draw_line(img, x0, y0, x1, y1, color, clip_globe=False):
    steps = max(abs(int(x1) - int(x0)), abs(int(y1) - int(y0)), 1)
    for i in range(steps + 1):
        t = i / steps
        put_px(img, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, color, clip_globe)


def draw_circle_filled(img, cx, cy, r, color, clip_globe=False):
    ri = int(math.ceil(r))
    for dy in range(-ri, ri + 1):
        for dx in range(-ri, ri + 1):
            if dx * dx + dy * dy <= r * r:
                put_px(img, cx + dx, cy + dy, color, clip_globe)


def draw_sky(img, top_col, mid_col, low_col, split1=16, split2=26):
    for y in range(4, 48):
        for x in range(8, 56):
            if not inside_globe(x, y):
                continue
            if y < split1:
                col = top_col
            elif y == split1:
                col = mid_col if (x + y) % 2 == 0 else top_col
            elif y == split1 + 1:
                col = top_col if (x % 4 == 0) else mid_col
            elif y < split2:
                col = mid_col
            elif y == split2:
                col = low_col if (x + y) % 2 == 0 else mid_col
            else:
                col = low_col
            put_px(img, x, y, col)


def draw_stars(img, frame_idx, star_list, bright=(255, 248, 214, 255), dim=(152, 184, 224, 255)):
    for sx, sy, offset in star_list:
        phase = (frame_idx + offset) % NUM_FRAMES
        if phase in (0, 1):
            put_px(img, sx, sy, bright, True)
        elif phase in (2, 7):
            put_px(img, sx, sy, dim, True)


def draw_moon(img, cx, cy, radius=3, crescent=True, color=(255, 244, 196, 255)):
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= radius * radius + 0.4:
                if not crescent or (dx - 1.8) ** 2 + (dy + 0.8) ** 2 > (radius * 0.85) ** 2:
                    put_px(img, cx + dx, cy + dy, color, True)


def draw_pine(img, cx, base_y, height, width_half, snow=True):
    for y in range(base_y - 2, base_y + 1):
        put_px(img, cx, y, C["wood_dark"], True)
        put_px(img, cx - 1, y, C["wood_dark"], True)
    tiers = 3
    tier_h = max(3, height // tiers)
    for t in range(tiers):
        top_y = base_y - height + t * (tier_h - 1)
        bot_y = min(base_y - 1, top_y + tier_h + 1)
        max_w = max(2, int(width_half * (0.55 + 0.25 * t)))
        for y in range(top_y, bot_y + 1):
            frac = (y - top_y) / max(1, (bot_y - top_y))
            hw = int(round(frac * max_w))
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if snow and (y == top_y or (y == top_y + 1 and abs(dx) <= max(1, hw - 1))):
                    col = C["snow_bright"] if dx <= 0 else C["snow_mid"]
                elif snow and y == bot_y and (dx + t) % 2 == 0 and abs(dx) == hw:
                    col = C["snow_mid"]
                elif dx < -hw // 3:
                    col = C["pine_light"]
                elif dx > hw // 3:
                    col = C["pine_dark"]
                else:
                    col = C["pine_mid"]
                put_px(img, x, y, col, True)


def draw_snow_ground(img, base_y=39, amp=1.5, freq=0.14, phase=12):
    for x in range(9, 55):
        hill_y = int(round(base_y + math.sin((x - phase) * freq) * amp))
        for y in range(hill_y, 48):
            if not inside_globe(x, y):
                continue
            if y <= hill_y + 1:
                col = C["snow_bright"]
            elif y < 44:
                col = C["snow_mid"]
            elif y < 46:
                col = C["snow_shadow"]
            else:
                col = C["snow_deep"]
            put_px(img, x, y, col, True)


def draw_snowfall(img, frame_idx, seed=0, layer="fg", wind_x=0, count=10, color=None):
    """Seamless 8-frame looping snowfall (40px vertical span, 5px/frame)."""
    y_min = 6
    y_span = 40
    col = color or (C["flake_fg"] if layer == "fg" else C["flake_bg"])
    for i in range(count):
        # Deterministic pseudo-random spread
        h = (i * 37 + seed * 101 + (17 if layer == "fg" else 53)) % 997
        bx = 12 + (h % 40)
        by = y_min + ((h * 7) % y_span)
        sway_phase = (i + seed) % NUM_FRAMES
        y = y_min + ((by - y_min + frame_idx * 5) % y_span)
        angle = 2.0 * math.pi * ((frame_idx + sway_phase) % NUM_FRAMES) / NUM_FRAMES
        x = bx + int(round(math.sin(angle) * 1.4)) + ((frame_idx * wind_x) % 40)
        if wind_x != 0:
            x = 12 + ((x - 12) % 40)
        if y < 45:
            put_px(img, x, y, col, True)


def draw_pedestal(img, body_pal, trim_pal, accent_dot=None):
    """Draw themed wooden/marble/metal pedestal with brass or silver trim & nameplate."""
    b_hi, b_light, b_mid, b_dark = body_pal
    t_hi, t_mid, t_dark, t_deep = trim_pal

    # Drop shadow
    for x in range(13, 51):
        put_px(img, x, 61, C["shadow_base"])
    for x in range(16, 48):
        put_px(img, x, 62, C["shadow_base"])

    # Upper collar (y=46..48)
    for y in range(46, 49):
        hw = 17 if y == 46 else 18
        for x in range(32 - hw, 32 + hw):
            if x == 32 - hw or x == 32 + hw - 1:
                col = C["ink"]
            elif y == 46:
                col = t_hi if x < 28 else t_mid
            elif y == 47:
                col = t_mid if x < 36 else t_dark
            else:
                col = t_deep
            put_px(img, x, y, col)

    # Flared pedestal body (y=49..58)
    for y in range(49, 59):
        t = (y - 49) / 9.0
        hw = int(round(17 + t * 3.5))
        for x in range(32 - hw, 32 + hw):
            if x == 32 - hw or x == 32 + hw - 1:
                col = C["ink"]
            elif y == 49:
                col = b_dark
            elif x < 21:
                col = b_hi if x > 32 - hw + 1 else b_light
            elif x < 27:
                col = b_light
            elif x < 41:
                col = b_mid
            else:
                col = b_dark
            put_px(img, x, y, col)

    # Bottom stepped rim (y=58..60)
    for y in range(58, 61):
        hw = 21 if y < 60 else 20
        for x in range(32 - hw, 32 + hw):
            if x == 32 - hw or x == 32 + hw - 1 or y == 60:
                col = C["ink"]
            elif y == 58:
                col = b_hi if x < 26 else b_light if x < 42 else b_mid
            else:
                col = b_dark
            put_px(img, x, y, col)

    # Plaque in center (x=25..38, y=51..55)
    for y in range(51, 56):
        for x in range(25, 39):
            if y in (51, 55) or x in (25, 38):
                col = t_deep
            elif y == 52 and x < 33:
                col = t_hi
            elif y == 54:
                col = t_dark
            else:
                col = t_mid
            put_px(img, x, y, col)
    put_px(img, 26, 53, t_deep)
    put_px(img, 37, 53, t_deep)
    for x in range(29, 35):
        put_px(img, x, 53, accent_dot if (accent_dot and x in (31, 32)) else t_dark)


def draw_glass_overlay(img, frame_idx):
    for y in range(0, 47):
        for x in range(0, FRAME_W):
            dx = x - CX
            dy = y - CY
            d = math.hypot(dx, dy)
            if R_RIM < d <= R_OUTLINE:
                put_px(img, x, y, C["ink"])
            elif R_INNER < d <= R_RIM:
                put_px(img, x, y, C["glass_hi"] if dx + dy < -6 else C["glass_rim"])
            elif R_INNER - 2.2 < d <= R_INNER:
                if dx < 0 and dy < 0:
                    put_px(img, x, y, C["glass_tint"])
                elif dx > 4 and dy > 0:
                    put_px(img, x, y, C["glass_shadow"])

    arc = [
        (16, 17), (17, 15), (17, 16), (18, 14), (19, 13), (20, 12),
        (21, 11), (22, 11), (23, 10), (15, 19), (15, 20),
    ]
    for px, py in arc:
        put_px(img, px, py, C["glass_hi"])
    for px, py in [(18, 15), (19, 14), (20, 13), (16, 18)]:
        put_px(img, px, py, (235, 248, 255, 140))

    glint_map = {1: (17, 16), 2: (19, 13), 3: (22, 11)}
    if frame_idx in glint_map:
        gx, gy = glint_map[frame_idx]
        put_px(img, gx, gy, (255, 255, 255, 255))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            put_px(img, gx + ox, gy + oy, (255, 255, 255, 165))

    put_px(img, 48, 35, (235, 248, 255, 180))
    put_px(img, 47, 36, (235, 248, 255, 120))


# ---------- Pedestal Themes ----------
PAL_WALNUT = (C["wood_hi"], C["wood_light"], C["wood_mid"], C["wood_dark"])
PAL_BRASS = (C["brass_hi"], C["brass_mid"], C["brass_dark"], C["brass_deep"])
PAL_SILVER = (C["silver_hi"], C["silver_mid"], C["silver_dark"], C["silver_deep"])
PAL_CRIMSON = (C["red_hi"], C["red_mid"], C["red_dark"], C["red_deep"])
PAL_EVERGREEN = (C["green_hi"], C["green_mid"], C["green_dark"], C["green_deep"])
PAL_NAVY = (C["navy_hi"], C["navy_mid"], C["navy_dark"], C["navy_deep"])
PAL_ICE = (C["ice_hi"], C["ice_mid"], C["ice_dark"], C["ice_deep"])
PAL_SLATE = (C["stone_light"], C["stone_mid"], C["stone_dark"], (44, 48, 62, 255))
PAL_CREAM = ((250, 240, 224, 255), (232, 212, 186, 255), (194, 164, 134, 255), (138, 108, 82, 255))
PAL_COPPER = ((232, 146, 98, 255), (196, 106, 64, 255), (144, 72, 42, 255), (92, 44, 26, 255))


# ==============================================================================
# 12 UNIQUE SNOW GLOBE DIORAMA SCENES
# ==============================================================================

def scene_01_cozy_cabin(img, f):
    draw_sky(img, (28, 34, 62, 255), (42, 54, 92, 255), (64, 84, 128, 255))
    draw_moon(img, 42, 14, 3, True)
    draw_stars(img, f, [(22, 12, 0), (29, 10, 3), (35, 15, 5), (19, 19, 2), (46, 20, 6)])

    for x in range(9, 55):
        mf = int(round(31 - 6 * math.exp(-((x - 19) / 8.0) ** 2) - 7 * math.exp(-((x - 41) / 9.0) ** 2)))
        for y in range(mf, 42):
            put_px(img, x, y, C["snow_shadow"] if y <= mf + 1 else (52, 68, 106, 255), True)
    draw_snowfall(img, f, seed=1, layer="bg", count=10)
    draw_snow_ground(img, 39, 1.5)

    draw_pine(img, 16, 40, 13, 4)
    draw_pine(img, 38, 39, 10, 3)
    draw_pine(img, 49, 41, 12, 4)

    # Chimney smoke
    for offset in (0, 4):
        step = (f + offset) % NUM_FRAMES
        px = 32 + int(round(math.sin(step * 0.7) * 1.2 + step * 0.35))
        py = 21 - step * 1.5
        col = (224, 236, 250, 195) if step <= 2 else (178, 198, 224, 145) if step <= 5 else (146, 170, 204, 90)
        put_px(img, px, py, col, True)
        put_px(img, px + 1, py, col, True)
        if step <= 5:
            put_px(img, px, py - 1, col, True)

    # Cabin
    for y in range(23, 30):
        for x in range(31, 34):
            put_px(img, x, y, C["stone_light"] if (x + y) % 2 == 0 else C["stone_dark"], True)
    draw_rect(img, 30, 22, 33, 22, C["snow_bright"], True)
    for y in range(31, 41):
        for x in range(21, 36):
            col = C["wood_dark"] if x in (21, 35) else (C["wood_mid"] if y % 2 == 0 else C["wood_light"])
            put_px(img, x, y, col, True)
    for row in range(8):
        y = 24 + row
        hw = row + 2
        for dx in range(-hw, hw + 1):
            col = C["wood_dark"] if row == 7 else (C["snow_bright"] if dx < 2 else C["snow_mid"])
            put_px(img, 28 + dx, y, col, True)
    draw_rect(img, 21, 31, 35, 31, C["wood_dark"], True)
    flicker = [0, 1, 2, 1, 0, 2, 1, 0][f]
    wc = [C["win_warm"], C["win_hot"], C["win_hot"]][flicker]
    we = [C["win_orange"], C["win_warm"], C["win_orange"]][flicker]
    draw_rect(img, 27, 35, 29, 40, C["wood_dark"], True)
    draw_rect(img, 28, 36, 28, 39, C["wood_mid"], True)
    put_px(img, 29, 38, C["brass_mid"], True)
    for wx in (23, 31):
        draw_rect(img, wx, 34, wx + 2, 36, we, True)
        put_px(img, wx + 1, 35, wc, True)
        draw_rect(img, wx, 37, wx + 2, 37, C["snow_bright"], True)
        draw_rect(img, wx, 41, wx + 2, 41, (255, 232, 173, 255) if flicker else (242, 214, 158, 255), True)
    put_px(img, 28, 28, wc, True)

    # Snowman
    draw_pine(img, 14, 43, 9, 3)
    sx, sy = 43, 41
    draw_rect(img, sx - 2, sy - 2, sx + 2, sy, C["snow_mid"], True)
    draw_rect(img, sx - 1, sy - 3, sx + 1, sy - 1, C["snow_bright"], True)
    draw_rect(img, sx - 1, sy - 6, sx + 1, sy - 4, C["snow_bright"], True)
    put_px(img, sx - 1, sy - 5, C["ink"], True)
    put_px(img, sx + 1, sy - 5, C["ink"], True)
    put_px(img, sx, sy - 4, C["carrot"], True)
    draw_rect(img, sx - 1, sy - 3, sx + 1, sy - 3, C["red_mid"], True)
    lift = 1 if f in (2, 3, 6) else 0
    put_px(img, sx + 2, sy - 3 - lift, C["red_mid"], True)
    draw_rect(img, sx - 2, sy - 7, sx + 2, sy - 7, (38, 36, 54, 255), True)
    draw_rect(img, sx - 1, sy - 9, sx + 1, sy - 8, (38, 36, 54, 255), True)
    draw_rect(img, sx - 1, sy - 8, sx + 1, sy - 8, C["red_mid"], True)

    draw_snowfall(img, f, seed=1, layer="fg", count=10)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_WALNUT, PAL_BRASS)


def scene_02_aurora_igloo(img, f):
    draw_sky(img, (12, 20, 44, 255), (18, 34, 66, 255), (28, 52, 88, 255))
    draw_stars(img, f, [(18, 12, 1), (26, 9, 4), (39, 11, 2), (46, 17, 6), (22, 22, 0)])

    # Undulating Northern Lights ribbons
    phase = 2.0 * math.pi * f / NUM_FRAMES
    for x in range(11, 53):
        wave1 = 16 + math.sin(x * 0.22 + phase) * 3.0
        wave2 = 21 + math.cos(x * 0.18 - phase) * 2.5
        for dy in range(-4, 5):
            y1 = int(round(wave1 + dy))
            if abs(dy) <= 1:
                put_px(img, x, y1, (82, 245, 178, 175), True)
            elif dy == -2:
                put_px(img, x, y1, (148, 112, 245, 120), True)
            elif dy == 2:
                put_px(img, x, y1, (56, 212, 198, 110), True)
            y2 = int(round(wave2 + dy))
            if abs(dy) <= 1:
                put_px(img, x, y2, (64, 224, 196, 110), True)

    # Distant Arctic ice peaks
    for x in range(10, 54):
        peak = int(round(34 - 7 * math.exp(-((x - 18) / 5.5) ** 2) - 8 * math.exp(-((x - 45) / 6.0) ** 2)))
        for y in range(peak, 40):
            col = C["ice_hi"] if y <= peak + 1 else (C["ice_dark"] if x % 3 == 0 else (68, 112, 158, 255))
            put_px(img, x, y, col, True)

    draw_snowfall(img, f, seed=2, layer="bg", count=8)
    draw_snow_ground(img, 38, 1.2)

    # Cozy Igloo (center)
    icx, icy = 31, 39
    for dy in range(-10, 1):
        for dx in range(-10, 11):
            d = math.hypot(dx, dy * 1.15)
            if d <= 9.5:
                x, y = icx + dx, icy + dy
                if d > 8.4:
                    col = C["ice_dark"]
                elif dy % 3 == 0 or (dx + (dy // 3) * 2) % 4 == 0:
                    col = C["snow_shadow"]
                elif dx < -2:
                    col = C["snow_bright"]
                else:
                    col = C["snow_mid"]
                put_px(img, x, y, col, True)

    # Igloo tunnel & warm glowing entrance
    glow = [C["win_warm"], C["win_hot"], C["win_hot"], C["win_warm"]][f % 4]
    draw_rect(img, 28, 34, 34, 39, C["snow_mid"], True)
    draw_rect(img, 29, 35, 33, 39, C["win_orange"], True)
    draw_rect(img, 30, 36, 32, 39, glow, True)
    # Warm reflection on snow
    draw_rect(img, 29, 40, 33, 41, (255, 224, 154, 190), True)
    # Little penguin standing on right
    px, py = 44, 39
    draw_rect(img, px - 1, py - 4, px + 1, py, C["ink"], True)
    draw_rect(img, px, py - 3, px, py - 1, C["snow_bright"], True)
    put_px(img, px - 2, py - 3, C["carrot"], True)
    put_px(img, px - 1, py, C["carrot"], True)
    put_px(img, px + 1, py, C["carrot"], True)

    draw_snowfall(img, f, seed=2, layer="fg", count=9)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_ICE, PAL_SILVER)


def scene_03_winter_train(img, f):
    draw_sky(img, (24, 28, 56, 255), (42, 48, 86, 255), (72, 78, 118, 255))
    draw_moon(img, 21, 14, 3, False, (255, 246, 206, 255))
    draw_stars(img, f, [(32, 10, 0), (42, 13, 3), (48, 20, 5), (15, 20, 2)])

    # Distant snow hills & pines
    draw_snow_ground(img, 40, 2.0, 0.16, 8)
    draw_pine(img, 16, 41, 11, 3)
    draw_pine(img, 47, 41, 12, 4)

    # Stone viaduct bridge across y=32..44
    draw_rect(img, 10, 32, 53, 34, C["stone_mid"], True)
    draw_rect(img, 10, 31, 53, 31, C["snow_bright"], True)
    # Arches
    for ax in (18, 32, 46):
        draw_rect(img, ax - 3, 35, ax + 3, 44, C["stone_dark"], True)
        for dy in range(0, 7):
            for dx in range(-2, 3):
                if dy >= 2 or dx * dx + (dy - 2) ** 2 <= 4:
                    put_px(img, ax + dx, 36 + dy, (32, 42, 72, 255), True)
    # Pillars
    for px in (11, 24, 38, 51):
        draw_rect(img, px, 34, px + 2, 44, C["stone_light"], True)

    draw_snowfall(img, f, seed=3, layer="bg", count=8)

    # Steam train looping left-to-right across bridge (offset wraps smoothly)
    # Actually let's keep the train centered chugging with animated wheels, headlight, and drifting steam!
    bob = 1 if f % 2 == 0 else 0
    tx, ty = 22, 30
    # Passenger car behind (left)
    draw_rect(img, 13, 25, 22, 29, C["red_mid"], True)
    draw_rect(img, 12, 24, 23, 24, C["snow_bright"], True)
    for wx in (15, 18, 20):
        draw_rect(img, wx, 26, wx + 1, 27, C["win_hot"], True)
    # Locomotive (center-right)
    draw_rect(img, 24, 24, 30, 29, C["red_dark"], True)  # cab
    draw_rect(img, 23, 23, 31, 23, C["snow_bright"], True)
    draw_rect(img, 26, 25, 28, 27, C["win_warm"], True)
    draw_rect(img, 30, 25, 39, 29, C["ink"], True)  # boiler
    draw_rect(img, 30, 25, 39, 26, C["stone_dark"], True)
    draw_rect(img, 34, 26, 34, 29, C["brass_mid"], True)  # brass band
    draw_rect(img, 37, 21, 38, 24, C["ink"], True)  # smokestack
    draw_rect(img, 36, 21, 39, 21, C["brass_mid"], True)
    # Cowcatcher
    draw_line(img, 40, 27, 42, 30, C["brass_dark"], True)
    draw_line(img, 40, 29, 41, 30, C["brass_mid"], True)
    # Wheels with animated spoke highlight
    for wx in (15, 20, 26, 32, 36):
        draw_rect(img, wx - 1, 29, wx + 1, 31, C["ink"], True)
        put_px(img, wx + (1 if f % 2 == 0 else 0), 30, C["brass_hi"], True)
    # Headlight beam glowing forward
    put_px(img, 40, 26, C["win_hot"], True)
    for dx in range(1, 10):
        spread = dx // 3
        for dy in range(-spread, spread + 1):
            put_px(img, 40 + dx, 26 + dy, (255, 236, 150, max(25, 120 - dx * 10)), True)

    # Billowing steam puffs drifting up-left seamlessly
    for offset in (0, 3, 6):
        step = (f + offset) % NUM_FRAMES
        sx = 37 - step * 2.2
        sy = 20 - step * 1.1 - math.sin(step * 0.8)
        r = 1.4 if step < 3 else 2.0 if step < 6 else 1.2
        alpha = 215 if step < 3 else 150 if step < 6 else 85
        draw_circle_filled(img, sx, sy, r, (234, 242, 252, alpha), True)

    draw_snowfall(img, f, seed=3, layer="fg", count=9)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_CRIMSON, PAL_BRASS)


def scene_04_lighthouse(img, f):
    draw_sky(img, (18, 26, 48, 255), (30, 44, 74, 255), (46, 66, 102, 255))
    draw_stars(img, f, [(17, 13, 0), (25, 10, 4), (44, 14, 2), (48, 22, 6)])

    # Sweeping lighthouse lantern beam (rotates smoothly over 8 frames)
    lx, ly = 32, 19
    beam_dir = math.cos(2.0 * math.pi * f / NUM_FRAMES)  # -1 (left) to +1 (right)
    if abs(beam_dir) > 0.15:
        sign = 1 if beam_dir > 0 else -1
        length = int(abs(beam_dir) * 20)
        for d in range(2, length + 1):
            spread = int(1 + d * 0.22)
            for dy in range(-spread, spread + 1):
                put_px(img, lx + sign * d, ly + dy, (255, 240, 156, max(22, 135 - d * 5)), True)
    else:
        # Facing viewer: bright starburst glow!
        draw_circle_filled(img, lx, ly, 4.5, (255, 244, 178, 125), True)

    # Stormy icy ocean waves (bottom)
    for x in range(9, 55):
        wy = 39 + int(round(math.sin(x * 0.35 + f * math.pi / 4) * 1.0))
        for y in range(wy, 48):
            col = C["ice_hi"] if y == wy and (x + f) % 4 == 0 else ((24, 54, 92, 255) if y < 43 else (18, 38, 70, 255))
            put_px(img, x, y, col, True)

    # Snowy rocky cliff
    for y in range(34, 46):
        hw = 5 + (y - 34)
        for x in range(32 - hw, 32 + hw + 1):
            if y <= 36:
                col = C["snow_bright"] if x < 33 else C["snow_mid"]
            else:
                col = C["stone_light"] if (x + y) % 5 == 0 else C["stone_dark"]
            put_px(img, x, y, col, True)

    # Red-and-white striped lighthouse tower (y=21..35)
    for y in range(21, 36):
        hw = 2 if y < 26 else 3 if y < 32 else 4
        stripe = ((y - 21) // 3) % 2 == 0
        for x in range(32 - hw, 32 + hw + 1):
            if stripe:
                col = C["red_hi"] if x < 31 else C["red_mid"] if x < 34 else C["red_dark"]
            else:
                col = C["snow_bright"] if x < 32 else C["snow_mid"]
            put_px(img, x, y, col, True)
    # Lantern gallery & dome
    draw_rect(img, 28, 20, 36, 21, C["ink"], True)
    draw_rect(img, 30, 17, 34, 19, C["win_hot"], True)
    draw_rect(img, 29, 16, 35, 16, C["red_mid"], True)
    draw_rect(img, 30, 15, 34, 15, C["snow_bright"], True)
    put_px(img, 32, 14, C["brass_hi"], True)
    # Small keeper's cottage beside lighthouse
    draw_rect(img, 22, 32, 27, 36, C["snow_mid"], True)
    draw_rect(img, 21, 31, 28, 31, C["red_mid"], True)
    draw_rect(img, 22, 30, 27, 30, C["snow_bright"], True)
    put_px(img, 24, 34, C["win_warm"], True)

    # Diagonal blizzard snow
    draw_snowfall(img, f, seed=4, layer="fg", wind_x=2, count=14)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_NAVY, PAL_BRASS)


def scene_05_gingerbread(img, f):
    draw_sky(img, (48, 28, 58, 255), (76, 44, 82, 255), (112, 66, 104, 255))
    draw_stars(img, f, [(19, 13, 0), (28, 10, 2), (38, 12, 4), (45, 17, 6), (22, 20, 5)])
    draw_snowfall(img, f, seed=5, layer="bg", count=8)
    draw_snow_ground(img, 39, 1.2)

    # Candy cane posts on left and right
    for cx in (16, 46):
        for y in range(30, 41):
            col = C["red_mid"] if y % 2 == 0 else C["snow_bright"]
            put_px(img, cx, y, col, True)
            put_px(img, cx + 1, y, col, True)
        put_px(img, cx + (2 if cx < 30 else -1), 29, C["red_mid"], True)
        put_px(img, cx + (3 if cx < 30 else -2), 30, C["snow_bright"], True)

    # Gingerbread house body (x=21..41, y=29..40)
    gb_mid = (168, 102, 54, 255)
    gb_dark = (128, 72, 36, 255)
    gb_hi = (196, 128, 74, 255)
    for y in range(29, 41):
        for x in range(22, 41):
            col = gb_dark if x in (22, 40) else (gb_hi if x < 31 else gb_mid)
            put_px(img, x, y, col, True)
    # White icing corner trim
    for y in range(30, 41, 2):
        put_px(img, 22, y, C["snow_bright"], True)
        put_px(img, 40, y, C["snow_bright"], True)

    # Frosting roof with colorful gumdrops!
    gumdrops = [C["red_hi"], (92, 220, 132, 255), (255, 214, 78, 255), (116, 200, 255, 255)]
    for row in range(9):
        y = 21 + row
        hw = row + 3
        for dx in range(-hw, hw + 1):
            x = 31 + dx
            if row == 8:
                col = C["snow_bright"] if dx % 2 == 0 else C["snow_mid"]
            elif abs(dx) >= hw - 1:
                col = C["snow_bright"]
            else:
                col = C["snow_bright"] if (row < 3 or dx < 0) else C["snow_mid"]
            put_px(img, x, y, col, True)
    # Twinkling gumdrops along roof
    for i, (gx, gy) in enumerate([(31, 23), (27, 26), (35, 26), (24, 28), (31, 27), (38, 28)]):
        col = gumdrops[(i + (1 if f % 4 == i % 4 else 0)) % len(gumdrops)]
        put_px(img, gx, gy, col, True)

    # Heart/arch door & glowing candy windows
    draw_rect(img, 29, 34, 33, 40, gb_dark, True)
    draw_rect(img, 30, 35, 32, 40, C["red_mid"], True)
    put_px(img, 32, 37, C["gold_star"], True)
    wc = C["win_hot"] if f % 2 == 0 else C["win_warm"]
    for wx in (24, 36):
        draw_rect(img, wx, 33, wx + 2, 35, C["snow_bright"], True)
        put_px(img, wx + 1, 34, wc, True)
    # Peppermint swirl in gable
    draw_circle_filled(img, 31, 26, 1.5, C["red_mid"], True)
    put_px(img, 31, 26, C["snow_bright"], True)

    draw_snowfall(img, f, seed=5, layer="fg", count=11)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_CRIMSON, PAL_CREAM)


def scene_06_observatory(img, f):
    draw_sky(img, (10, 12, 34, 255), (18, 22, 54, 255), (34, 42, 82, 255))
    draw_stars(img, f, [
        (16, 14, 0), (22, 10, 2), (31, 9, 4), (41, 11, 1), (47, 16, 5),
        (26, 16, 3), (37, 18, 6), (19, 22, 7), (45, 24, 2),
    ])

    # Shooting star streaking across upper sky on frames 1..5
    if 1 <= f <= 5:
        sx = 17 + (f - 1) * 6
        sy = 11 + (f - 1) * 2
        put_px(img, sx, sy, (255, 255, 230, 255), True)
        put_px(img, sx - 1, sy, (255, 232, 130, 210), True)
        put_px(img, sx - 2, sy - 1, (200, 220, 255, 140), True)
        put_px(img, sx - 3, sy - 1, (150, 180, 240, 75), True)

    # Steep snowy mountain peak
    for y in range(31, 47):
        hw = 7 + int((y - 31) * 1.4)
        for x in range(32 - hw, 32 + hw + 1):
            col = C["snow_bright"] if y < 35 else (C["snow_mid"] if x < 34 else C["snow_shadow"])
            put_px(img, x, y, col, True)

    # Observatory stone base (y=29..37)
    for y in range(29, 38):
        for x in range(24, 40):
            col = C["stone_dark"] if x in (24, 39) else (C["stone_light"] if x < 31 else C["stone_mid"])
            put_px(img, x, y, col, True)
    # Lit arched window
    draw_rect(img, 30, 32, 33, 35, C["win_warm"], True)
    put_px(img, 31, 33, C["win_hot"], True)

    # Brass dome (solid rounded hemisphere, center 31.5, 29)
    for y in range(21, 30):
        for x in range(24, 40):
            dx = x - 31.5
            dy = y - 29.0
            d = math.hypot(dx, dy)
            if d <= 7.8:
                if d > 6.9:
                    col = C["brass_deep"]
                elif dx < -2.0:
                    col = C["brass_hi"]
                elif dx < 2.5:
                    col = C["brass_mid"]
                else:
                    col = C["brass_dark"]
                put_px(img, x, y, col, True)
    # Dark dome slit for telescope
    draw_line(img, 32, 22, 35, 26, C["ink"], True)
    # Telescope poking out upper-right
    draw_line(img, 34, 24, 40, 19, C["ink"], True)
    draw_line(img, 34, 25, 40, 20, C["brass_hi"], True)
    put_px(img, 41, 18, C["glass_hi"], True)

    draw_pine(img, 18, 41, 9, 3)
    draw_pine(img, 46, 41, 9, 3)

    draw_snowfall(img, f, seed=6, layer="fg", count=8, color=(220, 236, 255, 210))
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_NAVY, PAL_BRASS, accent_dot=C["gold_star"])


def scene_07_ice_skater(img, f):
    draw_sky(img, (26, 42, 74, 255), (46, 70, 112, 255), (82, 110, 152, 255))
    draw_stars(img, f, [(20, 12, 0), (31, 10, 3), (42, 13, 5), (25, 17, 1)])
    draw_snowfall(img, f, seed=7, layer="bg", count=8)
    draw_snow_ground(img, 37, 1.0)

    # Reflective frozen pond oval in center-bottom
    for dy in range(-4, 5):
        for dx in range(-14, 15):
            if (dx / 14.0) ** 2 + (dy / 4.2) ** 2 <= 1.0:
                x, y = 32 + dx, 41 + dy
                col = C["ice_hi"] if (dx + dy) % 7 == 0 else (C["ice_mid"] if dy < 1 else C["ice_dark"])
                put_px(img, x, y, col, True)

    # Two snowy pines framing the pond
    draw_pine(img, 16, 39, 14, 4)
    draw_pine(img, 47, 39, 14, 4)

    # String of warm festive fairy lights sagging between the pines
    for x in range(18, 46):
        sag = int(round(4.0 * (1.0 - ((x - 32) / 14.0) ** 2)))
        y = 26 + sag
        put_px(img, x, y, C["ink"], True)
        if x % 4 == 0:
            lit = ((x // 4 + f) % 2 == 0)
            put_px(img, x, y + 1, C["win_hot"] if lit else C["win_orange"], True)

    # Tiny ice skater gliding in a smooth figure-8 / oval across the pond!
    ang = 2.0 * math.pi * f / NUM_FRAMES
    skx = int(round(32 + math.sin(ang) * 8.5))
    sky = int(round(40 + math.cos(ang) * 1.6))
    # Skater reflection on ice
    put_px(img, skx, sky + 2, (200, 230, 255, 120), True)
    # Skates & body
    put_px(img, skx - 1, sky, C["ink"], True)
    put_px(img, skx + 1, sky, C["ink"], True)
    draw_rect(img, skx - 1, sky - 3, skx + 1, sky - 1, C["red_mid"], True)  # coat
    put_px(img, skx, sky - 4, (252, 214, 186, 255), True)  # head
    put_px(img, skx, sky - 5, C["snow_bright"], True)  # pom-pom hat
    # Trailing ice sparkle
    prev_ang = 2.0 * math.pi * ((f - 1) % NUM_FRAMES) / NUM_FRAMES
    put_px(img, int(round(32 + math.sin(prev_ang) * 8.5)), int(round(40 + math.cos(prev_ang) * 1.6)), C["snow_bright"], True)

    draw_snowfall(img, f, seed=7, layer="fg", count=9)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_ICE, PAL_SILVER)


def scene_08_town_square(img, f):
    draw_sky(img, (22, 30, 56, 255), (38, 48, 84, 255), (62, 74, 112, 255))
    draw_stars(img, f, [(18, 12, 1), (27, 10, 4), (44, 13, 2), (38, 16, 6)])
    draw_snowfall(img, f, seed=8, layer="bg", count=8)
    draw_snow_ground(img, 40, 0.8)

    # Cozy toy shop building on left
    draw_rect(img, 12, 29, 24, 41, C["wood_mid"], True)
    draw_rect(img, 11, 28, 25, 29, C["red_mid"], True)
    draw_rect(img, 12, 27, 24, 27, C["snow_bright"], True)
    draw_rect(img, 15, 33, 21, 37, C["win_warm"], True)
    draw_rect(img, 16, 34, 20, 36, C["win_hot"], True)
    # Shop awning stripes
    for x in range(14, 23):
        put_px(img, x, 32, C["red_mid"] if x % 2 == 0 else C["snow_bright"], True)

    # Giant decorated Christmas Tree in town square (center-right x=35)
    tx, ty = 36, 41
    draw_rect(img, tx - 1, ty - 2, tx + 1, ty, C["wood_dark"], True)
    for row in range(18):
        y = 21 + row
        hw = int(row * 0.48) + (1 if row % 4 == 3 else 0)
        for dx in range(-hw, hw + 1):
            col = C["pine_light"] if dx < 0 else C["pine_mid"] if dx < hw - 1 else C["pine_dark"]
            put_px(img, tx + dx, y, col, True)
    # Blinking multi-colored ornaments
    ornaments = [
        (36, 24, C["red_hi"]), (34, 27, C["gold_star"]), (38, 28, (96, 196, 255, 255)),
        (33, 31, C["red_hi"]), (36, 32, C["gold_star"]), (39, 33, C["red_hi"]),
        (31, 36, (96, 196, 255, 255)), (35, 36, C["red_hi"]), (40, 37, C["gold_star"]),
    ]
    for i, (ox, oy, col) in enumerate(ornaments):
        if (i + f) % 3 != 0:
            put_px(img, ox, oy, col, True)
    # Glowing Star Topper
    star_col = C["win_hot"] if f % 2 == 0 else C["gold_star"]
    put_px(img, tx, 19, star_col, True)
    put_px(img, tx - 1, 19, C["gold_star"], True)
    put_px(img, tx + 1, 19, C["gold_star"], True)
    put_px(img, tx, 18, C["gold_star"], True)
    put_px(img, tx, 20, C["gold_star"], True)

    # Street lamp on far right
    draw_rect(img, 48, 30, 48, 41, C["ink"], True)
    draw_rect(img, 47, 28, 49, 29, C["win_hot"], True)
    draw_circle_filled(img, 48, 29, 3, (255, 224, 128, 65), True)

    draw_snowfall(img, f, seed=8, layer="fg", count=9)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_EVERGREEN, PAL_BRASS)


def scene_09_windmill(img, f):
    draw_sky(img, (34, 42, 72, 255), (58, 68, 108, 255), (96, 98, 134, 255))
    draw_moon(img, 44, 15, 3, True)
    draw_stars(img, f, [(18, 13, 0), (26, 10, 3), (35, 13, 5)])
    draw_snowfall(img, f, seed=9, layer="bg", count=8)

    # Snowy hill rising toward center
    for x in range(9, 55):
        hy = int(round(40 - 4.5 * math.exp(-((x - 32) / 13.0) ** 2)))
        for y in range(hy, 48):
            col = C["snow_bright"] if y <= hy + 1 else (C["snow_mid"] if y < 44 else C["snow_shadow"])
            put_px(img, x, y, col, True)

    draw_pine(img, 16, 40, 10, 3)
    draw_pine(img, 48, 40, 11, 3)

    # Windmill tower (tapered body x=26..37, y=22..38)
    for y in range(22, 39):
        hw = 3 + int((y - 22) * 0.22)
        for x in range(32 - hw, 32 + hw + 1):
            col = C["wood_dark"] if x in (32 - hw, 32 + hw) else (C["wood_light"] if x < 32 else C["wood_mid"])
            put_px(img, x, y, col, True)
    # Snowy domed cap
    for dy in range(-3, 1):
        hw = 3 + dy
        for dx in range(-max(1, 3 + dy), max(1, 3 + dy) + 1):
            put_px(img, 32 + dx, 22 + dy, C["snow_bright"] if dx <= 0 else C["snow_mid"], True)
    # Warm lit miller's window & door
    draw_rect(img, 31, 30, 33, 32, C["win_hot"] if f % 3 != 0 else C["win_warm"], True)
    draw_rect(img, 31, 35, 33, 38, C["wood_dark"], True)

    # Rotating 4-blade windmill sails (rotates 90 degrees cleanly over 8 frames -> seamless loop!)
    hub_x, hub_y = 32, 24
    base_ang = (math.pi / 2.0) * (f / NUM_FRAMES)
    for blade in range(4):
        ang = base_ang + blade * (math.pi / 2.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Main spar
        for r in range(1, 12):
            put_px(img, hub_x + ca * r, hub_y + sa * r, C["wood_dark"], True)
        # Sail lattice offset perpendicular
        px, py = -sa, ca
        for r in range(3, 11):
            for w in (1, 2):
                col = C["snow_bright"] if r % 2 == 0 else (228, 206, 172, 255)
                put_px(img, hub_x + ca * r + px * w, hub_y + sa * r + py * w, col, True)
    draw_rect(img, hub_x - 1, hub_y - 1, hub_x + 1, hub_y + 1, C["brass_mid"], True)

    draw_snowfall(img, f, seed=9, layer="fg", count=9)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_COPPER, PAL_BRASS)


def scene_10_reindeer_forest(img, f):
    draw_sky(img, (16, 26, 48, 255), (28, 48, 76, 255), (48, 76, 108, 255))
    draw_moon(img, 32, 16, 5, False, (255, 248, 214, 255))
    # Subtle moon halo
    draw_circle_filled(img, 32, 16, 8, (255, 246, 200, 32), True)
    draw_stars(img, f, [(16, 14, 0), (22, 11, 2), (43, 12, 4), (48, 19, 6)])

    draw_snowfall(img, f, seed=10, layer="bg", count=8)
    draw_snow_ground(img, 39, 1.3)

    # Tall enchanted snowy pines in clearing
    draw_pine(img, 15, 41, 15, 4)
    draw_pine(img, 22, 39, 11, 3)
    draw_pine(img, 42, 39, 11, 3)
    draw_pine(img, 49, 41, 15, 4)

    # Majestic Reindeer / Stag in center clearing (x=27..37, y=27..41)
    deer_mid = (138, 86, 52, 255)
    deer_hi = (176, 118, 76, 255)
    deer_dark = (88, 52, 32, 255)
    # Legs
    for lx in (28, 30, 34, 36):
        draw_rect(img, lx, 36, lx, 40, deer_dark, True)
    # Body
    draw_rect(img, 27, 32, 36, 36, deer_mid, True)
    draw_rect(img, 28, 32, 35, 33, deer_hi, True)
    put_px(img, 26, 32, C["snow_bright"], True)  # white tail
    # Neck & head (slight gentle nod on frames 3-5)
    nod = 1 if f in (3, 4, 5) else 0
    draw_rect(img, 34, 29 + nod, 36, 33, deer_mid, True)
    draw_rect(img, 35, 27 + nod, 39, 29 + nod, deer_hi, True)
    put_px(img, 39, 28 + nod, C["red_hi"], True)  # glowing Rudolph nose!
    put_px(img, 37, 28 + nod, C["ink"], True)  # eye
    # Antlers
    draw_line(img, 35, 26 + nod, 32, 22 + nod, C["brass_hi"], True)
    draw_line(img, 36, 26 + nod, 38, 22 + nod, C["brass_hi"], True)
    put_px(img, 34, 23 + nod, C["brass_mid"], True)
    put_px(img, 39, 23 + nod, C["brass_mid"], True)

    # Rising golden magic winter sparkles around antlers
    for i in range(5):
        sy = 33 - ((f * 2 + i * 3) % 16)
        sx = 29 + ((i * 5 + (1 if f % 2 == 0 else 0)) % 14)
        put_px(img, sx, sy, C["gold_star"], True)

    draw_snowfall(img, f, seed=10, layer="fg", count=9)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_WALNUT, PAL_BRASS, accent_dot=C["red_hi"])


def scene_11_alpine_gondola(img, f):
    draw_sky(img, (24, 38, 72, 255), (46, 72, 114, 255), (86, 116, 156, 255))
    draw_stars(img, f, [(20, 11, 0), (32, 9, 3), (44, 13, 5)])

    # Steep jagged Alpine mountain range
    for x in range(9, 55):
        p1 = 28 - abs(x - 18) * 1.0
        p2 = 25 - abs(x - 43) * 1.1
        peak_y = int(round(min(38, max(16, min(38 - max(0, 18 - abs(x - 17)), 38 - max(0, 21 - abs(x - 42)))))))
        for y in range(peak_y, 44):
            if y <= peak_y + 4:
                col = C["snow_bright"] if x < (17 if abs(x - 17) < abs(x - 42) else 42) else C["snow_mid"]
            else:
                col = C["stone_mid"] if x % 2 == 0 else C["stone_dark"]
            put_px(img, x, y, col, True)

    draw_snowfall(img, f, seed=11, layer="bg", count=8)
    draw_snow_ground(img, 40, 1.4)

    # Diagonal cable car wire from upper-right peak to lower-left ridge
    draw_line(img, 12, 33, 50, 18, C["ink"], True)

    # Tiny chalet in valley below
    draw_rect(img, 27, 36, 35, 41, C["wood_mid"], True)
    draw_rect(img, 26, 35, 36, 35, C["snow_bright"], True)
    draw_rect(img, 28, 34, 34, 34, C["snow_bright"], True)
    put_px(img, 29, 38, C["win_hot"], True)
    put_px(img, 33, 38, C["win_warm"], True)
    draw_pine(img, 19, 41, 10, 3)
    draw_pine(img, 44, 41, 11, 3)

    # Animated red Alpine Gondola gliding back-and-forth along the cable!
    t = 0.25 + 0.50 * (0.5 - 0.5 * math.cos(2.0 * math.pi * f / NUM_FRAMES))
    gx = int(round(12 + (50 - 12) * t))
    gy = int(round(33 + (18 - 33) * t))
    # Hanger arm
    draw_line(img, gx, gy, gx, gy + 3, C["ink"], True)
    # Red cabin
    draw_rect(img, gx - 3, gy + 3, gx + 3, gy + 7, C["red_mid"], True)
    draw_rect(img, gx - 3, gy + 3, gx + 3, gy + 3, C["snow_bright"], True)
    draw_rect(img, gx - 2, gy + 4, gx + 2, gy + 5, C["win_hot"], True)
    put_px(img, gx, gy + 4, C["red_dark"], True)

    draw_snowfall(img, f, seed=11, layer="fg", count=9)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_SLATE, PAL_BRASS)


def scene_12_santas_sleigh(img, f):
    draw_sky(img, (16, 18, 46, 255), (28, 34, 76, 255), (48, 56, 104, 255))
    # Huge glowing full moon in center-upper sky
    draw_moon(img, 32, 19, 8, False, (255, 246, 204, 255))
    draw_circle_filled(img, 32, 19, 10.5, (255, 240, 182, 34), True)
    draw_stars(img, f, [(16, 15, 0), (20, 11, 2), (45, 13, 4), (48, 21, 6), (15, 24, 3)])

    # Santa's Sleigh + Reindeer flying across the full moon (smoothly bobbing & trailing stardust!)
    # Seamless horizontal loop across the globe width
    sx = 14 + ((f * 5) % 40)
    sy = 19 + int(round(math.sin(2.0 * math.pi * f / NUM_FRAMES) * 1.5))
    # Golden stardust trail behind sleigh
    for k in range(1, 7):
        tx = sx - k * 2
        ty = sy + int(round(math.sin(k + f) * 1.0))
        if tx >= 11:
            put_px(img, tx, ty, (255, 234, 124, max(40, 230 - k * 32)), True)
    # Sleigh
    draw_rect(img, sx - 2, sy, sx + 2, sy + 1, C["red_mid"], True)
    draw_line(img, sx - 2, sy + 2, sx + 3, sy + 2, C["brass_hi"], True)
    put_px(img, sx, sy - 1, C["red_hi"], True)  # Santa
    put_px(img, sx - 1, sy - 1, C["snow_bright"], True)  # sack/trim
    # Reins + 2 flying reindeer ahead
    draw_line(img, sx + 3, sy, sx + 8, sy, C["brass_mid"], True)
    for rx in (sx + 5, sx + 9):
        draw_rect(img, rx, sy - 1, rx + 2, sy, (112, 68, 40, 255), True)
        put_px(img, rx + 2, sy - 2, (112, 68, 40, 255), True)
    put_px(img, sx + 12, sy - 1, C["red_hi"], True)  # Rudolph glowing nose!

    draw_snowfall(img, f, seed=12, layer="bg", count=8)
    draw_snow_ground(img, 41, 1.0)

    # Snowy midnight rooftops & clocktower silhouette below
    # Left rooftop
    draw_rect(img, 12, 35, 21, 43, (46, 52, 80, 255), True)
    draw_rect(img, 11, 34, 22, 34, C["snow_bright"], True)
    put_px(img, 15, 38, C["win_warm"], True)
    put_px(img, 18, 38, C["win_hot"], True)
    # Center Clocktower
    draw_rect(img, 27, 29, 36, 43, C["stone_dark"], True)
    for row in range(5):
        draw_rect(img, 27 + row, 28 - row, 36 - row, 28 - row, C["snow_bright"] if row < 3 else C["ink"], True)
    # Glowing clock face
    draw_rect(img, 30, 31, 33, 34, C["win_hot"], True)
    put_px(img, 31, 32, C["ink"], True)
    put_px(img, 32, 32, C["ink"], True)
    # Right rooftop
    draw_rect(img, 41, 36, 51, 43, (46, 52, 80, 255), True)
    draw_rect(img, 40, 35, 52, 35, C["snow_bright"], True)
    put_px(img, 44, 39, C["win_hot"], True)
    put_px(img, 47, 39, C["win_warm"], True)

    draw_snowfall(img, f, seed=12, layer="fg", count=10)
    draw_glass_overlay(img, f)
    draw_pedestal(img, PAL_CRIMSON, PAL_BRASS, accent_dot=C["gold_star"])


GLOBES = [
    (1, "day01_cozy_cabin", "Cozy Log Cabin", "Warm hearth glow, rising chimney smoke, and a cheerful snowman.", scene_01_cozy_cabin),
    (2, "day02_aurora_igloo", "Aurora Igloo", "Shimmering Northern Lights dancing above an Arctic igloo and penguin.", scene_02_aurora_igloo),
    (3, "day03_winter_train", "Polar Express Viaduct", "A festive steam locomotive chugging across a snowy stone bridge.", scene_03_winter_train),
    (4, "day04_lighthouse", "Blizzard Lighthouse", "A rotating golden beacon guiding ships through icy winter waves.", scene_04_lighthouse),
    (5, "day05_gingerbread", "Gingerbread Cottage", "Frosted eaves, twinkling gumdrops, and candy cane lampposts.", scene_05_gingerbread),
    (6, "day06_observatory", "Starlight Observatory", "A brass mountain dome watching a shooting star streak by.", scene_06_observatory),
    (7, "day07_ice_skater", "Frozen Pond Skater", "Gliding beneath twinkling fairy lights strung between snowy pines.", scene_07_ice_skater),
    (8, "day08_town_square", "Holiday Town Square", "A glowing toy shop beside a sparkling Christmas tree.", scene_08_town_square),
    (9, "day09_windmill", "Winter Windmill", "Turning wooden sails atop a moonlit snow-covered hillside.", scene_09_windmill),
    (10, "day10_reindeer_forest", "Enchanted Stag Clearing", "A glowing-nosed reindeer surrounded by rising golden stardust.", scene_10_reindeer_forest),
    (11, "day11_alpine_gondola", "Alpine Gondola", "A red cable car gliding smoothly over a snowy mountain chalet.", scene_11_alpine_gondola),
    (12, "day12_santas_sleigh", "Midnight Sleigh Ride", "Santa's sleigh soaring across a huge full moon above the clocktower.", scene_12_santas_sleigh),
]


def main():
    os.makedirs(GIF_DIR, exist_ok=True)
    os.makedirs(SHEET_DIR, exist_ok=True)

    scale = 4
    # Master 4x3 preview contact sheet (frame 0 of all 12 globes at 3x scale)
    prev_scale = 3
    contact = Image.new("RGBA", (4 * FRAME_W * prev_scale, 3 * FRAME_H * prev_scale), (18, 22, 34, 255))
    cdraw = ImageDraw.Draw(contact)

    manifest = []

    for idx, (day, slug, title, desc, renderer) in enumerate(GLOBES):
        frames = []
        for f in range(NUM_FRAMES):
            im = Image.new("RGBA", (FRAME_W, FRAME_H), C["transparent"])
            renderer(im, f)
            frames.append(im)

        # Save native 4x2 transparent sprite sheet (256x128)
        sheet = Image.new("RGBA", (4 * FRAME_W, 2 * FRAME_H), C["transparent"])
        for i, fr in enumerate(frames):
            sheet.paste(fr, ((i % 4) * FRAME_W, (i // 4) * FRAME_H))
        sheet_rel = f"sheets/{slug}_sheet.png"
        sheet.save(os.path.join(OUT_DIR, sheet_rel))

        # Save animated 4x GIF with clean transparency (256x256)
        gif_frames = []
        for fr in frames:
            up = fr.resize((FRAME_W * scale, FRAME_H * scale), Image.NEAREST)
            # Convert RGBA to paletted GIF preserving crisp transparency
            alpha = up.getchannel("A")
            rgb = up.convert("RGB")
            p_img = rgb.quantize(colors=255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
            mask = Image.eval(alpha, lambda a: 255 if a < 128 else 0)
            p_img.paste(255, mask)
            p_img.info["transparency"] = 255
            gif_frames.append(p_img)

        gif_rel = f"gifs/{slug}.gif"
        gif_frames[0].save(
            os.path.join(OUT_DIR, gif_rel),
            save_all=True,
            append_images=gif_frames[1:],
            duration=140,
            loop=0,
            disposal=2,
            transparency=255,
        )

        # Paste frame 1 into master contact sheet
        col = idx % 4
        row = idx // 4
        thumb = frames[1].resize((FRAME_W * prev_scale, FRAME_H * prev_scale), Image.NEAREST)
        contact.alpha_composite(thumb, (col * FRAME_W * prev_scale, row * FRAME_H * prev_scale))

        manifest.append({
            "day": day,
            "slug": slug,
            "title": title,
            "description": desc,
            "gif": gif_rel,
            "sheet": sheet_rel,
            "frame_size": FRAME_W,
            "frame_count": NUM_FRAMES,
        })

    # Subtle grid lines on master preview
    for c in range(1, 4):
        gx = c * FRAME_W * prev_scale
        cdraw.line([(gx, 0), (gx, contact.height)], fill=(48, 56, 80, 255), width=1)
    for r in range(1, 3):
        gy = r * FRAME_H * prev_scale
        cdraw.line([(0, gy), (contact.width, gy)], fill=(48, 56, 80, 255), width=1)

    contact_path = os.path.join(OUT_DIR, "all_12_snow_globes_preview.png")
    contact.save(contact_path)

    manifest_path = os.path.join(OUT_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as mf:
        json.dump(manifest, mf, indent=2)

    print(f"Generated 12 snow globe GIFs, 12 sprite sheets, preview, and manifest in: {OUT_DIR}")


if __name__ == "__main__":
    main()
