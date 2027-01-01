"""
BOUNCE RESCUE — Simple, Clean Bricks & Balls Rescue (Python + Pygame)
=====================================================================
- Clean single-board layout (no cluttered sidebars!)
- Aim & Click to shoot | Move Mouse to Supercharge balls & catch Coins
- 50 Levels (15 -> 5 -> 4 -> 3 -> 2 turns) + HARD & NIGHTMARE Campaigns
- 10 Boss Levels + 6 Twin-Rescue Bonus Levels (Save 2 buddies!)
- Approaching Killer Weapons + Speed-based 3-Star rating
- 18 Custom Ball Skins + Coin Power-Up Shop

Run with:
  python bounce_rescue.py
"""

import array
import json
import math
import os
import random
import sys
import pygame

from bounce_rescue_levels import (
    BALL_SKINS, BONUS_LEVELS, BOSS_LEVEL_IDS, BUDDY_ROSTER,
    RESCUE_LEVELS, SHOP_POWERUPS, WORLD_THEMES, calc_stars
)

# ---------------- SIMPLE CLEAN PORTRAIT LAYOUT ----------------
WIN_W, WIN_H = 580, 776
BOARD_W, BOARD_H = 540, 646
BOARD_X = (WIN_W - BOARD_W) // 2   # 20
BOARD_Y = 64

COLS = 8
ROWS = 8
MARGIN_X = 14
TOP_Y = 18
CELL_W = (BOARD_W - MARGIN_X * 2) // COLS  # 64
CELL_H = 48
LAUNCH_Y = 618
BALL_R = 7.5
BASE_SPEED = 690.0

IS_WEB = (sys.platform == "emscripten")
IS_ANDROID = ("ANDROID_ARGUMENT" in os.environ) or ("ANDROID_PRIVATE" in os.environ)


def _get_save_path():
    if IS_ANDROID:
        base = os.environ.get("ANDROID_PRIVATE") or os.environ.get("ANDROID_STORAGE") or "."
        os.makedirs(base, exist_ok=True)
        return os.path.join(base, "bounce_rescue_save.json")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "bounce_rescue_save.json")


SAVE_PATH = _get_save_path()

# ---------------- CLEAN NEON COLORS ----------------
BG_DARK = (11, 13, 28)
CARD_BG = (22, 26, 52)
CARD_BORDER = (62, 72, 118)
MINT = (46, 242, 201)
PINK = (255, 62, 157)
CRIMSON = (239, 68, 68)
VIOLET = (168, 85, 247)
GOLD = (255, 209, 84)
SKY = (56, 189, 248)
ORANGE = (251, 146, 60)
GREEN = (52, 211, 153)
WHITE = (248, 250, 252)
MUTED = (154, 165, 196)
SLATE = (148, 163, 184)


# ---------------- SIMPLE SOUND ENGINE ----------------
class SoundEngine:
    def __init__(self):
        self.enabled = True
        self.volume = 1.0
        self.ready = False
        self.sounds = {}
        self.notes = []
        self.last_hit_ms = 0
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.ready = True
            self._build()
        except Exception:
            self.ready = False

    def set_volume(self, vol):
        self.volume = clamp(float(vol), 0.0, 1.0)
        self.enabled = self.volume > 0.001
        if not self.ready:
            return
        for s in self.sounds.values():
            s.set_volume(self.volume)
        for s in self.notes:
            s.set_volume(self.volume)

    def _tone(self, f0, f1, dur, vol=0.20, wave="triangle"):
        sr = 22050
        n = max(1, int(sr * dur))
        buf = array.array("h")
        ph = 0.0
        for i in range(n):
            t = i / n
            ph += math.tau * (f0 + (f1 - f0) * t) / sr
            if wave == "sine":
                v = math.sin(ph)
            elif wave == "square":
                v = 1.0 if math.sin(ph) >= 0 else -1.0
            elif wave == "noise":
                v = random.uniform(-1.0, 1.0)
            else:
                v = (2.0 / math.pi) * math.asin(math.sin(ph))
            buf.append(int(max(-1.0, min(1.0, v * ((1.0 - t) ** 1.5) * vol)) * 32767))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _build(self):
        scale = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0]
        self.notes = [self._tone(f, f * 1.1, 0.06, 0.14, "triangle") for f in scale]
        self.sounds["armor"] = self._tone(180, 115, 0.065, 0.14, "square")
        self.sounds["break"] = self._tone(520, 880, 0.09, 0.17, "sine")
        self.sounds["launch"] = self._tone(320, 520, 0.04, 0.08, "sine")
        self.sounds["paddle"] = self._tone(480, 980, 0.11, 0.20, "triangle")
        self.sounds["boom"] = self._tone(160, 42, 0.22, 0.26, "noise")
        self.sounds["coin"] = self._tone(880, 1320, 0.08, 0.18, "sine")
        self.sounds["clank"] = self._tone(155, 85, 0.12, 0.20, "square")
        self.sounds["pickup"] = self._tone(640, 1020, 0.09, 0.17, "sine")
        self.sounds["portal"] = self._tone(320, 960, 0.14, 0.18, "sine")
        self.sounds["bumper"] = self._tone(620, 1180, 0.08, 0.15, "square")
        self.sounds["fever"] = self._tone(440, 1320, 0.28, 0.22, "triangle")
        self.sounds["win"] = self._tone(523.3, 1046.5, 0.34, 0.24, "triangle")
        self.sounds["lose"] = self._tone(320, 125, 0.34, 0.22, "square")

    def play(self, name):
        if self.enabled and self.ready and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass

    def play_hit(self, combo, armored=False):
        if not (self.enabled and self.ready):
            return
        now = pygame.time.get_ticks()
        if now - self.last_hit_ms < 24:
            return
        self.last_hit_ms = now
        try:
            if armored:
                self.sounds["armor"].play()
            else:
                self.notes[min(len(self.notes) - 1, max(0, (combo - 1) // 3))].play()
        except Exception:
            pass


# ---------------- SAVE HELPERS ----------------
def load_save():
    default = {
        "unlocked_level": 1,
        "stars": {},
        "nm_unlocked_level": 1,
        "nm_stars": {},
        "bonus_stars": {},
        "coins": 60,
        "owned_skins": ["mint"],
        "equipped_skin": "mint",
        "owned_paddles": ["classic"],
        "equipped_paddle": "classic",
        "powerups": {"extra_balls": 1},
        "defeated_bosses": [],
        "difficulty": "hard",
        "volume": 1.0,
    }
    try:
        if IS_WEB:
            import platform
            raw = platform.window.localStorage.getItem("bounce_rescue_save")
            if raw:
                default.update(json.loads(raw))
        elif os.path.exists(SAVE_PATH):
            with open(SAVE_PATH, "r", encoding="utf-8") as f:
                default.update(json.load(f))
    except Exception:
        pass
    return default


def persist_save(save):
    try:
        if IS_WEB:
            import platform
            platform.window.localStorage.setItem("bounce_rescue_save", json.dumps(save))
        else:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump(save, f, indent=2)
    except Exception:
        pass


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def rainbow_color(t):
    return (
        int(127 + 127 * math.sin(t)),
        int(127 + 127 * math.sin(t + 2.094)),
        int(127 + 127 * math.sin(t + 4.188)),
    )


def draw_card(surf, rect, bg=CARD_BG, border=CARD_BORDER, radius=14, bw=1):
    pygame.draw.rect(surf, bg, rect, border_radius=radius)
    if bw > 0:
        pygame.draw.rect(surf, border, rect, width=bw, border_radius=radius)


def _draw_glow_aura(surf, cx, cy, r, col, layers=2, max_alpha=68):
    rad = int(r * 1.9)
    if rad < 6:
        return
    ov = pygame.Surface((rad * 2 + 2, rad * 2 + 2), pygame.SRCALPHA)
    oc = rad + 1
    for k in range(layers, 0, -1):
        rk = int(r * (1.1 + 0.38 * k))
        ak = max(16, int(max_alpha / k))
        pygame.draw.circle(ov, (col[0], col[1], col[2], ak), (oc, oc), min(rad, rk))
    surf.blit(ov, (cx - oc, cy - oc))


# ---------------- CUSTOM SKIN & BUDDY ARTWORK ----------------
def draw_skinned_ball(surf, cx, cy, r, skin, t=0.0, ring_col=None):
    cx, cy, r = int(cx), int(cy), max(4, int(r))
    style = skin.get("style", "glow")
    tier = skin.get("tier", "BALL")
    base = rainbow_color(t * 4.5 + cx * 0.02) if skin["color"] == "rainbow" else skin["color"]

    # Glowing aura blooms + living pulse ring for LEGENDARY & ULTRA LEGENDARY skins!
    if tier == "ULTRA":
        ac = rainbow_color(t * 6.5 + cx * 0.02)
        _draw_glow_aura(surf, cx, cy, r, ac, layers=3, max_alpha=105)
        prad = int(r * (1.28 + 0.14 * math.sin(t * 7.0 + cx * 0.03)))
        pygame.draw.circle(surf, ac, (cx, cy), max(r + 4, prad), 1)
    elif tier == "LEGEND":
        _draw_glow_aura(surf, cx, cy, r, base, layers=2, max_alpha=68)
    elif tier == "MYTHIC" and r >= 12:
        _draw_glow_aura(surf, cx, cy, r, base, layers=1, max_alpha=44)

    if style == "soccer":
        pygame.draw.circle(surf, (245, 248, 255), (cx, cy), r)
        pygame.draw.circle(surf, (28, 32, 48), (cx, cy), r, 1)
        pygame.draw.circle(surf, (24, 28, 42), (cx, cy), max(2, int(r * 0.36)))
        for k in range(5):
            a = k * (math.tau / 5) + t * 2.0
            pygame.draw.circle(surf, (24, 28, 42), (int(cx + math.cos(a) * r * 0.78), int(cy + math.sin(a) * r * 0.78)), max(1, int(r * 0.22)))
    elif style == "basketball":
        pygame.draw.circle(surf, (251, 130, 42), (cx, cy), r)
        pygame.draw.circle(surf, (42, 22, 12), (cx, cy), r, 1)
        pygame.draw.line(surf, (42, 22, 12), (cx - r + 1, cy), (cx + r - 1, cy), 1)
        pygame.draw.line(surf, (42, 22, 12), (cx, cy - r + 1), (cx, cy + r - 1), 1)
    elif style == "eightball":
        pygame.draw.circle(surf, (24, 28, 42), (cx, cy), r)
        pygame.draw.circle(surf, (110, 120, 155), (cx, cy), r, 1)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, int(r * 0.52)))
        pygame.draw.circle(surf, (20, 22, 34), (cx, cy - max(1, r // 6)), max(1, r // 6), 1)
        pygame.draw.circle(surf, (20, 22, 34), (cx, cy + max(1, r // 6)), max(1, r // 5), 1)
    elif style == "smiley":
        pygame.draw.circle(surf, (255, 215, 65), (cx, cy), r)
        gw, gh = max(2, int(r * 0.36)), max(2, int(r * 0.28))
        pygame.draw.rect(surf, (18, 22, 38), (cx - gw - 1, cy - gh, gw, gh), border_radius=2)
        pygame.draw.rect(surf, (18, 22, 38), (cx + 1, cy - gh, gw, gh), border_radius=2)
        pygame.draw.arc(surf, (28, 22, 38), (cx - r // 2, cy, r, max(3, r // 2)), math.pi, math.tau, 2)
    elif style == "capsule":
        pygame.draw.circle(surf, (245, 248, 255), (cx, cy), r)
        pygame.draw.arc(surf, (244, 63, 94), (cx - r, cy - r, r * 2, r * 2), 0, math.pi, max(3, r // 2))
        pygame.draw.line(surf, (20, 24, 40), (cx - r, cy), (cx + r, cy), max(1, r // 5))
        pygame.draw.circle(surf, (20, 24, 40), (cx, cy), max(2, int(r * 0.34)))
        pygame.draw.circle(surf, WHITE, (cx, cy), max(1, int(r * 0.20)))
    elif style == "fireball":
        pygame.draw.circle(surf, CRIMSON, (cx, cy), r + 1)
        pygame.draw.circle(surf, ORANGE, (cx, cy), max(2, int(r * 0.78)))
        pygame.draw.circle(surf, (255, 236, 120), (cx, cy), max(2, int(r * 0.45)))
    elif style == "cybereye":
        pygame.draw.circle(surf, (230, 244, 255), (cx, cy), r)
        pygame.draw.circle(surf, SKY, (cx, cy), max(2, int(r * 0.62)))
        pygame.draw.circle(surf, (15, 20, 38), (cx, cy), max(2, int(r * 0.32)))
        pygame.draw.circle(surf, PINK, (cx, cy), max(1, int(r * 0.14)))
    elif style == "gem":
        pts = [(cx, cy - r - 1), (cx + r + 1, cy), (cx, cy + r + 1), (cx - r - 1, cy)]
        pygame.draw.polygon(surf, GREEN, pts)
        pygame.draw.polygon(surf, WHITE, pts, 1)
    elif style == "saturn":
        pygame.draw.ellipse(surf, GOLD, (cx - int(r * 1.45), cy - max(2, r // 3), int(r * 2.9), max(4, int(r * 0.68))), 2)
        pygame.draw.circle(surf, VIOLET, (cx, cy), r)
    elif style == "skull":
        pygame.draw.circle(surf, (238, 242, 255), (cx, cy), r)
        ew = max(1, int(r * 0.24))
        pygame.draw.circle(surf, (18, 20, 36), (cx - int(r * 0.34), cy - int(r * 0.12)), ew)
        pygame.draw.circle(surf, (18, 20, 36), (cx + int(r * 0.34), cy - int(r * 0.12)), ew)
        pygame.draw.rect(surf, (18, 20, 36), (cx - int(r * 0.3), cy + int(r * 0.3), int(r * 0.6), max(2, int(r * 0.24))))
    elif style == "chroma":
        pygame.draw.circle(surf, rainbow_color(t * 5.0 + cx * 0.03), (cx, cy), r)
        pygame.draw.polygon(surf, WHITE, [(cx, cy - r + 1), (cx + max(2, r // 3), cy), (cx, cy + r - 1), (cx - max(2, r // 3), cy)])
    elif style == "lightning":
        pygame.draw.circle(surf, (14, 30, 68), (cx, cy), r)
        pygame.draw.circle(surf, SKY, (cx, cy), r, 2)
        bolt = [(cx + int(r * 0.15), cy - int(r * 0.8)), (cx - int(r * 0.35), cy), (cx + int(r * 0.05), cy),
                (cx - int(r * 0.2), cy + int(r * 0.8)), (cx + int(r * 0.38), cy - int(r * 0.1)), (cx - int(r * 0.05), cy - int(r * 0.1))]
        pygame.draw.polygon(surf, GOLD if int(t * 10) % 2 == 0 else WHITE, bolt)
    elif style == "shuriken":
        spin = t * 9.0
        pts = [(cx + math.cos(spin + k * math.tau / 8) * (r + 3 if k % 2 == 0 else max(2, int(r * 0.38))),
                cy + math.sin(spin + k * math.tau / 8) * (r + 3 if k % 2 == 0 else max(2, int(r * 0.38)))) for k in range(8)]
        pygame.draw.polygon(surf, PINK, pts)
        pygame.draw.polygon(surf, MINT, pts, 2)
        pygame.draw.circle(surf, BG_DARK, (cx, cy), max(2, int(r * 0.26)))
    # --- LEGENDARY SKINS (ULTRA-LEVEL ARTWORK!) ---
    elif style == "froststar":
        spin = t * 3.2
        outer = [(cx + math.cos(spin + k * math.tau / 16) * (r + 4 if k % 2 == 0 else max(3, int(r * 0.54))),
                  cy + math.sin(spin + k * math.tau / 16) * (r + 4 if k % 2 == 0 else max(3, int(r * 0.54)))) for k in range(16)]
        pygame.draw.polygon(surf, (165, 243, 252), outer)
        pygame.draw.polygon(surf, WHITE, outer, 1)
        inner = [(cx + math.cos(-spin * 1.4 + k * math.tau / 6) * r * 0.62, cy + math.sin(-spin * 1.4 + k * math.tau / 6) * r * 0.62) for k in range(6)]
        pygame.draw.polygon(surf, SKY, inner)
        pygame.draw.polygon(surf, WHITE, inner, 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, int(r * 0.3)))
        for k in range(4):
            a = -t * 5.0 + k * (math.pi / 2.0)
            sx, sy = int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))
            pygame.draw.polygon(surf, WHITE, [(sx, sy - 3), (sx + 3, sy), (sx, sy + 3), (sx - 3, sy)])
    elif style == "blackhole":
        pygame.draw.circle(surf, ORANGE, (cx, cy), r + 3, 2)
        pygame.draw.ellipse(surf, GOLD, (cx - int(r * 1.65), cy - max(3, int(r * 0.44)), int(r * 3.3), max(6, int(r * 0.88))), 2)
        pygame.draw.ellipse(surf, VIOLET, (cx - int(r * 1.45), cy - max(2, int(r * 0.3)), int(r * 2.9), max(4, int(r * 0.6))), 2)
        pygame.draw.circle(surf, (6, 4, 16), (cx, cy), max(3, int(r * 0.85)))
        pygame.draw.circle(surf, PINK, (cx, cy), max(3, int(r * 0.85)), 2)
        for k in range(4):
            a = t * 7.5 + k * (math.pi / 2.0)
            rad_k = r + 5 - ((t * 14 + k * 3) % 6) * 0.5
            pygame.draw.circle(surf, GOLD if k % 2 == 0 else PINK, (int(cx + math.cos(a) * rad_k), int(cy + math.sin(a) * rad_k)), max(2, r // 5))
    elif style == "dragonking":
        pygame.draw.circle(surf, GOLD, (cx, cy), r)
        cr = [(cx - int(r * 0.55), cy - int(r * 0.6)), (cx - int(r * 0.5), cy - int(r * 1.25)),
              (cx, cy - int(r * 0.85)), (cx + int(r * 0.5), cy - int(r * 1.25)), (cx + int(r * 0.55), cy - int(r * 0.6))]
        pygame.draw.polygon(surf, (255, 236, 130), cr)
        pygame.draw.circle(surf, CRIMSON, (cx - max(2, int(r * 0.3)), cy), max(1, int(r * 0.2)))
        pygame.draw.circle(surf, CRIMSON, (cx + max(2, int(r * 0.3)), cy), max(1, int(r * 0.2)))
    elif style == "infinity":
        col1, col2 = rainbow_color(t * 5.0), rainbow_color(t * 5.0 + 2.2)
        pygame.draw.circle(surf, col1, (cx, cy), r + 1)
        pygame.draw.circle(surf, (14, 12, 34), (cx, cy), max(2, int(r * 0.65)))
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, int(r * 0.34)))
        for k in range(2):
            a = t * 6.0 + k * math.pi
            pygame.draw.circle(surf, col2 if k == 0 else GOLD, (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 4))
    elif style == "toxic":
        pygame.draw.circle(surf, (18, 28, 16), (cx, cy), r)
        pygame.draw.circle(surf, (132, 255, 62), (cx, cy), r, 2)
        for k in range(3):
            a = t * 3.0 + k * (math.tau / 3.0)
            px = int(cx + math.cos(a) * r * 0.48)
            py = int(cy + math.sin(a) * r * 0.48)
            pygame.draw.circle(surf, (132, 255, 62), (px, py), max(2, int(r * 0.32)))
        pygame.draw.circle(surf, (18, 28, 16), (cx, cy), max(2, int(r * 0.25)))
    elif style == "mechabot":
        pygame.draw.circle(surf, (38, 48, 72), (cx, cy), r)
        pygame.draw.circle(surf, SKY, (cx, cy), r, 2)
        pygame.draw.line(surf, MINT, (cx - r + 2, cy), (cx + r - 2, cy), 2)
        pygame.draw.line(surf, MINT, (cx, cy - r + 2), (cx, cy + r - 2), 2)
        pygame.draw.circle(surf, (18, 24, 42), (cx, cy), max(3, int(r * 0.48)))
        pygame.draw.circle(surf, PINK if int(t * 6) % 2 == 0 else MINT, (cx, cy), max(2, int(r * 0.28)))
    elif style == "phoenix":
        pygame.draw.circle(surf, (180, 32, 24), (cx, cy), r)
        for side in (-1, 1):
            wing = [(cx, cy + int(r * 0.2)), (cx + side * int(r * 1.25), cy - int(r * 0.7)), (cx + side * int(r * 0.8), cy + int(r * 0.45))]
            pygame.draw.polygon(surf, ORANGE, wing)
            pygame.draw.polygon(surf, GOLD, wing, 1)
        pygame.draw.polygon(surf, GOLD, [(cx, cy - r), (cx + int(r * 0.45), cy), (cx, cy + int(r * 0.85)), (cx - int(r * 0.45), cy)])
    elif style == "vampire":
        pygame.draw.circle(surf, (185, 18, 48), (cx, cy), r)
        pygame.draw.circle(surf, (22, 10, 26), (cx + int(r * 0.22), cy - int(r * 0.14)), max(2, int(r * 0.65)))
        pygame.draw.circle(surf, CRIMSON, (cx, cy), r, 2)
        for sx in (-1, 1):
            pygame.draw.polygon(surf, WHITE, [(cx + sx * int(r * 0.36), cy + int(r * 0.12)), (cx + sx * int(r * 0.14), cy + int(r * 0.12)), (cx + sx * int(r * 0.25), cy + int(r * 0.65))])
    elif style == "samurai":
        pygame.draw.circle(surf, (26, 22, 42), (cx, cy), r)
        pygame.draw.line(surf, WHITE, (cx - r, cy - r), (cx + r, cy + r), max(2, r // 4))
        pygame.draw.line(surf, WHITE, (cx + r, cy - r), (cx - r, cy + r), max(2, r // 4))
        pygame.draw.circle(surf, CRIMSON, (cx, cy), max(3, int(r * 0.5)), 2)
        pygame.draw.circle(surf, GOLD, (cx, cy), max(2, int(r * 0.24)))
    elif style == "prismcube":
        pygame.draw.circle(surf, (14, 18, 44), (cx, cy), r + 2)
        pygame.draw.circle(surf, GOLD, (cx, cy), r + 2, 1)
        spin = t * 3.2
        outer = [(cx + math.cos(spin + k * math.tau / 6) * (r + 1), cy + math.sin(spin + k * math.tau / 6) * (r + 1)) for k in range(6)]
        inner = [(cx + math.cos(-spin * 1.5 + k * math.tau / 6) * r * 0.52, cy + math.sin(-spin * 1.5 + k * math.tau / 6) * r * 0.52) for k in range(6)]
        pygame.draw.polygon(surf, MINT, outer, 2)
        pygame.draw.polygon(surf, PINK, inner, 2)
        for k in range(6):
            pygame.draw.line(surf, SKY if k % 2 == 0 else GOLD, outer[k], inner[k], 1)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, int(r * 0.26)))
        for k in range(4):
            a = t * 6.0 + k * (math.pi / 2.0)
            pygame.draw.circle(surf, MINT if k % 2 == 0 else PINK, (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 5))
    elif style == "kraken":
        pygame.draw.circle(surf, (14, 96, 108), (cx, cy), r)
        pygame.draw.circle(surf, MINT, (cx, cy), r, 2)
        pygame.draw.ellipse(surf, GOLD, (cx - int(r * 0.65), cy - int(r * 0.42), int(r * 1.3), int(r * 0.84)))
        pygame.draw.ellipse(surf, (14, 12, 28), (cx - max(2, int(r * 0.18)), cy - int(r * 0.36), max(4, int(r * 0.36)), int(r * 0.72)))
    elif style == "crownking":
        spin = t * 2.5
        rays = [(cx + math.cos(spin + k * math.tau / 12) * (r + 4 if k % 2 == 0 else r - 1),
                 cy + math.sin(spin + k * math.tau / 12) * (r + 4 if k % 2 == 0 else r - 1)) for k in range(12)]
        pygame.draw.polygon(surf, GOLD, rays)
        pygame.draw.circle(surf, (76, 22, 132), (cx, cy), r)
        pygame.draw.circle(surf, GOLD, (cx, cy), r, 2)
        cr = [(cx - int(r * 0.66), cy + int(r * 0.34)), (cx - int(r * 0.72), cy - int(r * 0.52)), (cx - int(r * 0.28), cy - int(r * 0.04)),
              (cx, cy - int(r * 0.72)), (cx + int(r * 0.28), cy - int(r * 0.04)), (cx + int(r * 0.72), cy - int(r * 0.52)), (cx + int(r * 0.66), cy + int(r * 0.34))]
        pygame.draw.polygon(surf, GOLD, cr)
        pygame.draw.polygon(surf, WHITE, cr, 1)
        pygame.draw.circle(surf, CRIMSON, (cx, cy + int(r * 0.08)), max(2, int(r * 0.18)))
        pygame.draw.circle(surf, MINT, (cx - int(r * 0.38), cy + int(r * 0.12)), max(1, int(r * 0.12)))
        pygame.draw.circle(surf, SKY, (cx + int(r * 0.38), cy + int(r * 0.12)), max(1, int(r * 0.12)))
        for k in range(3):
            a = -t * 5.0 + k * (math.tau / 3.0)
            pygame.draw.circle(surf, GOLD, (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 5))
    elif style == "supernova":
        spin = t * 4.0
        pts = [(cx + math.cos(spin + k * math.tau / 12) * (r + 4 if k % 2 == 0 else max(3, int(r * 0.48))),
                cy + math.sin(spin + k * math.tau / 12) * (r + 4 if k % 2 == 0 else max(3, int(r * 0.48)))) for k in range(12)]
        pygame.draw.polygon(surf, ORANGE, pts)
        pygame.draw.circle(surf, GOLD, (cx, cy), max(3, int(r * 0.66)))
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, int(r * 0.36)))
        for k in range(3):
            a = -t * 5.0 + k * (math.tau / 3.0)
            pygame.draw.circle(surf, PINK, (int(cx + math.cos(a) * (r + 4)), int(cy + math.sin(a) * (r + 4))), max(2, r // 5))
    elif style == "cyberdragon":
        pygame.draw.circle(surf, (14, 24, 52), (cx, cy), r)
        pygame.draw.circle(surf, MINT, (cx, cy), r + 1, 2)
        for sx in (-1, 1):
            pygame.draw.polygon(surf, PINK, [(cx + sx * int(r * 0.35), cy - int(r * 0.45)), (cx + sx * int(r * 0.95), cy - int(r * 1.15)), (cx + sx * int(r * 0.72), cy - int(r * 0.1))])
            pygame.draw.polygon(surf, GOLD, [(cx + sx * int(r * 0.16), cy - int(r * 0.05)), (cx + sx * int(r * 0.54), cy - int(r * 0.25)), (cx + sx * int(r * 0.42), cy + int(r * 0.16))])
        pygame.draw.polygon(surf, MINT, [(cx, cy + int(r * 0.72)), (cx - int(r * 0.26), cy + int(r * 0.28)), (cx + int(r * 0.26), cy + int(r * 0.28))])
    elif style == "celestial":
        pygame.draw.circle(surf, GOLD, (cx, cy), r + 2)
        pygame.draw.circle(surf, (10, 10, 26), (cx, cy), max(3, int(r * 0.78)))
        pygame.draw.circle(surf, ORANGE, (cx, cy), max(3, int(r * 0.78)), 2)
        for k in range(2):
            a = t * 4.5 + k * math.pi
            mx = int(cx + math.cos(a) * (r + 5))
            my = int(cy + math.sin(a) * (r + 5))
            pygame.draw.circle(surf, SKY if k == 0 else GOLD, (mx, my), max(2, r // 4))
    elif style == "omni":
        c1, c2, c3 = rainbow_color(t * 6.0), rainbow_color(t * 6.0 + 2.1), rainbow_color(t * 6.0 + 4.2)
        pygame.draw.circle(surf, (16, 12, 38), (cx, cy), r + 1)
        for off, col_d in ((0.0, c1), (math.pi / 4.0, c2)):
            pts = [(cx + math.cos(t * 4.0 + off + k * math.pi / 2) * (r + 2), cy + math.sin(t * 4.0 + off + k * math.pi / 2) * (r + 2)) for k in range(4)]
            pygame.draw.polygon(surf, col_d, pts, 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, int(r * 0.42)))
        for k in range(3):
            a = t * 7.0 + k * (math.tau / 3.0)
            pygame.draw.circle(surf, c3 if k == 2 else (c1 if k == 0 else c2), (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 4))
    # --- LEGENDARY SKINS (CONT. — ULTRA-LEVEL ART!) ---
    elif style == "thundergod":
        pygame.draw.circle(surf, (18, 28, 72), (cx, cy), r + 2)
        pygame.draw.circle(surf, GOLD, (cx, cy), r + 3, 2)
        pygame.draw.circle(surf, SKY, (cx, cy), max(3, int(r * 0.72)), 1)
        for k in range(6):
            a = t * 6.0 + k * (math.tau / 6.0)
            p1 = (cx + math.cos(a) * r * 0.3, cy + math.sin(a) * r * 0.3)
            p2 = (cx + math.cos(a + 0.32) * r * 0.75, cy + math.sin(a + 0.32) * r * 0.75)
            p3 = (cx + math.cos(a - 0.12) * (r + 6), cy + math.sin(a - 0.12) * (r + 6))
            pygame.draw.lines(surf, GOLD if k % 2 == 0 else SKY, False, [p1, p2, p3], 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(3, int(r * 0.42)))
        for k in range(4):
            a = -t * 7.5 + k * (math.pi / 2.0)
            pygame.draw.circle(surf, GOLD if k % 2 == 0 else WHITE, (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 5))
    elif style == "frostdragon":
        pygame.draw.circle(surf, (16, 54, 96), (cx, cy), r + 1)
        pygame.draw.circle(surf, (165, 243, 252), (cx, cy), r + 2, 2)
        for sx in (-1, 1):
            w_pts = [(cx + sx * int(r * 0.4), cy), (cx + sx * int(r * 1.38), cy - int(r * 0.35)), (cx + sx * int(r * 0.95), cy + int(r * 0.5))]
            pygame.draw.polygon(surf, SKY, w_pts)
            pygame.draw.polygon(surf, WHITE, w_pts, 1)
            pygame.draw.polygon(surf, (210, 250, 255), [(cx + sx * int(r * 0.25), cy - int(r * 0.48)), (cx + sx * int(r * 1.05), cy - int(r * 1.32)), (cx + sx * int(r * 0.72), cy - int(r * 0.08))])
            pygame.draw.circle(surf, WHITE, (cx + sx * int(r * 0.34), cy - int(r * 0.06)), max(2, int(r * 0.22)))
            pygame.draw.circle(surf, SKY, (cx + sx * int(r * 0.34), cy - int(r * 0.06)), max(1, int(r * 0.1)))
        for k in range(3):
            a = t * 5.0 + k * (math.tau / 3.0)
            pygame.draw.circle(surf, (200, 250, 255), (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 5))
    elif style == "solarflare":
        spin = t * 4.0
        pts = [(cx + math.cos(spin + k * math.tau / 16) * (r + 5 if k % 2 == 0 else max(3, int(r * 0.6))),
                cy + math.sin(spin + k * math.tau / 16) * (r + 5 if k % 2 == 0 else max(3, int(r * 0.6)))) for k in range(16)]
        pygame.draw.polygon(surf, ORANGE, pts)
        pygame.draw.polygon(surf, GOLD, pts, 1)
        pygame.draw.circle(surf, GOLD, (cx, cy), max(3, int(r * 0.78)))
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, int(r * 0.42)))
        pygame.draw.ellipse(surf, GOLD, (cx - int(r * 1.5), cy - max(2, int(r * 0.38)), int(r * 3.0), max(4, int(r * 0.76))), 2)
        for k in range(4):
            a = -t * 6.0 + k * (math.pi / 2.0)
            pygame.draw.circle(surf, CRIMSON if k % 2 == 0 else GOLD, (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 5))
    elif style == "shadowreaper":
        pygame.draw.circle(surf, (14, 8, 26), (cx, cy), r + 1)
        pygame.draw.circle(surf, CRIMSON, (cx, cy), r + 2, 2)
        for k in range(2):
            a = t * 7.5 + k * math.pi
            arc_r = pygame.Rect(cx - r - 5, cy - r - 5, (r + 5) * 2, (r + 5) * 2)
            pygame.draw.arc(surf, PINK if k == 0 else CRIMSON, arc_r, a, a + 1.55, 4)
            pygame.draw.arc(surf, WHITE, arc_r, a + 0.2, a + 1.1, 1)
        for sx in (-1, 1):
            pygame.draw.polygon(surf, CRIMSON, [(cx + sx * int(r * 0.16), cy - int(r * 0.06)), (cx + sx * int(r * 0.56), cy - int(r * 0.28)), (cx + sx * int(r * 0.44), cy + int(r * 0.18))])
        for k in range(4):
            a = -t * 5.5 + k * (math.pi / 2.0)
            pygame.draw.circle(surf, CRIMSON if k % 2 == 0 else VIOLET, (int(cx + math.cos(a) * (r + 6)), int(cy + math.sin(a) * (r + 6))), max(2, r // 5))
    # --- 2 MYTHIC SKINS ---
    elif style == "voidemperor":
        pygame.draw.circle(surf, (12, 8, 28), (cx, cy), r + 1)
        pygame.draw.circle(surf, VIOLET, (cx, cy), r + 2, 2)
        pygame.draw.ellipse(surf, GOLD, (cx - int(r * 1.55), cy - max(2, int(r * 0.38)), int(r * 3.1), max(4, int(r * 0.76))), 2)
        pygame.draw.circle(surf, PINK, (cx, cy), max(2, int(r * 0.42)))
        for k in range(2):
            a = -t * 6.0 + k * math.pi
            pygame.draw.circle(surf, GOLD, (int(cx + math.cos(a) * (r + 5)), int(cy + math.sin(a) * (r + 5))), max(2, r // 4))
    elif style == "starforge":
        pygame.draw.circle(surf, (58, 26, 18), (cx, cy), r + 1)
        spin = t * 3.0
        pts = [(cx + math.cos(spin + k * math.tau / 10) * (r + 3 if k % 2 == 0 else max(3, int(r * 0.46))),
                cy + math.sin(spin + k * math.tau / 10) * (r + 3 if k % 2 == 0 else max(3, int(r * 0.46)))) for k in range(10)]
        pygame.draw.polygon(surf, GOLD, pts)
        pygame.draw.polygon(surf, ORANGE, pts, 2)
        for k in range(4):
            a = t * 4.5 + k * (math.pi / 2.0)
            pygame.draw.circle(surf, SKY if k % 2 == 0 else WHITE, (int(cx + math.cos(a) * (r + 4)), int(cy + math.sin(a) * (r + 4))), max(2, r // 5))
    # --- 6 INSANE ULTRA LEGENDARY GOD-TIER SKINS!! ---
    elif style == "chronogod":
        c1 = rainbow_color(t * 5.0)
        # Outer counter-rotating cosmic gear teeth!
        gpts = [(cx + math.cos(t * 2.5 + k * math.tau / 24) * (r + 6 if k % 2 == 0 else r + 2),
                 cy + math.sin(t * 2.5 + k * math.tau / 24) * (r + 6 if k % 2 == 0 else r + 2)) for k in range(24)]
        pygame.draw.polygon(surf, GOLD, gpts)
        pygame.draw.circle(surf, (10, 18, 46), (cx, cy), r + 2)
        pygame.draw.circle(surf, SKY, (cx, cy), r + 2, 2)
        pygame.draw.circle(surf, c1, (cx, cy), max(3, int(r * 0.72)), 2)
        for k in range(12):
            a = k * (math.tau / 12.0)
            pygame.draw.circle(surf, GOLD if k % 3 == 0 else SKY, (int(cx + math.cos(a) * r * 0.85), int(cy + math.sin(a) * r * 0.85)), max(1, r // 6 if k % 3 == 0 else r // 9))
        # Triple spinning clock hands + orbiting time rings!
        pygame.draw.line(surf, GOLD, (cx, cy), (int(cx + math.cos(t * 1.5) * r * 0.52), int(cy + math.sin(t * 1.5) * r * 0.52)), 3)
        pygame.draw.line(surf, WHITE, (cx, cy), (int(cx + math.cos(t * 5.0) * r * 0.78), int(cy + math.sin(t * 5.0) * r * 0.78)), 2)
        pygame.draw.line(surf, MINT, (cx, cy), (int(cx + math.cos(-t * 11.0) * r * 0.9), int(cy + math.sin(-t * 11.0) * r * 0.9)), 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(2, r // 4))
        for k in range(4):
            a = -t * 5.5 + k * (math.pi / 2.0)
            ox, oy = int(cx + math.cos(a) * (r + 7)), int(cy + math.sin(a) * (r + 7))
            pygame.draw.circle(surf, c1 if k % 2 == 0 else GOLD, (ox, oy), max(2, r // 4), 2)
    elif style == "hyperphoenix":
        c1, c2, c3 = rainbow_color(t * 7.5), rainbow_color(t * 7.5 + 2.2), GOLD
        # 6 layered animated flaming rainbow wings + solar crown!
        for sx in (-1, 1):
            fl1 = math.sin(t * 10.0) * r * 0.3
            fl2 = math.cos(t * 10.0) * r * 0.24
            w1 = [(cx, cy), (cx + sx * int(r * 1.8), cy - int(r * 1.05) + fl1), (cx + sx * int(r * 1.1), cy + int(r * 0.15))]
            w2 = [(cx, cy + int(r * 0.1)), (cx + sx * int(r * 1.65), cy + int(r * 0.15) - fl2), (cx + sx * int(r * 0.85), cy + int(r * 0.72))]
            w3 = [(cx, cy + int(r * 0.2)), (cx + sx * int(r * 1.25), cy + int(r * 1.05) + fl1 * 0.5), (cx + sx * int(r * 0.35), cy + int(r * 0.95))]
            pygame.draw.polygon(surf, CRIMSON, w1); pygame.draw.polygon(surf, c1, w1, 2)
            pygame.draw.polygon(surf, ORANGE, w2);  pygame.draw.polygon(surf, c3, w2, 2)
            pygame.draw.polygon(surf, c3, w3);      pygame.draw.polygon(surf, WHITE, w3, 1)
        pygame.draw.circle(surf, c1, (cx, cy), r + 1, 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(3, int(r * 0.72)))
        pygame.draw.circle(surf, GOLD, (cx, cy), max(3, int(r * 0.52)))
        pygame.draw.circle(surf, CRIMSON, (cx, cy), max(2, int(r * 0.28)))
        for k in range(6):
            a = t * 7.0 + k * (math.tau / 6.0)
            pygame.draw.circle(surf, c1 if k % 2 == 0 else c2, (int(cx + math.cos(a) * (r + 7)), int(cy + math.sin(a) * (r + 7))), max(2, r // 5))
    elif style == "galaxyking":
        c1, c2 = rainbow_color(t * 5.5), GOLD
        # Swirling galaxy nebula + rings + floating jeweled crown + 6 planets!
        pygame.draw.ellipse(surf, c1, (cx - int(r * 1.85), cy - max(3, int(r * 0.52)), int(r * 3.7), max(6, int(r * 1.04))), 2)
        pygame.draw.ellipse(surf, c2, (cx - int(r * 1.55), cy - max(2, int(r * 0.36)), int(r * 3.1), max(4, int(r * 0.72))), 2)
        pygame.draw.circle(surf, (16, 10, 44), (cx, cy), r + 2)
        for k in range(4):
            a = t * 4.0 + k * (math.pi / 2.0)
            arc_r = pygame.Rect(cx - r + 2, cy - r + 2, (r - 2) * 2, (r - 2) * 2)
            pygame.draw.arc(surf, c1 if k % 2 == 0 else SKY, arc_r, a, a + 1.1, 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(3, int(r * 0.38)))
        cr = [(cx - int(r * 0.72), cy - int(r * 0.52)), (cx - int(r * 0.78), cy - int(r * 1.48)), (cx - int(r * 0.28), cy - int(r * 0.85)),
              (cx, cy - int(r * 1.65)), (cx + int(r * 0.28), cy - int(r * 0.85)), (cx + int(r * 0.78), cy - int(r * 1.48)), (cx + int(r * 0.72), cy - int(r * 0.52))]
        pygame.draw.polygon(surf, c2, cr); pygame.draw.polygon(surf, WHITE, cr, 1)
        pygame.draw.circle(surf, CRIMSON, (cx, cy - int(r * 0.85)), max(2, r // 6))
        pcols = [MINT, PINK, SKY, GOLD, ORANGE, VIOLET]
        for k in range(6):
            a = t * 5.0 + k * (math.tau / 6.0)
            rad_p = r + (8 if k % 2 == 0 else 5)
            pygame.draw.circle(surf, pcols[k], (int(cx + math.cos(a) * rad_p), int(cy + math.sin(a) * rad_p)), max(2, r // 4))
    elif style == "cyberomega":
        c1, c2 = rainbow_color(t * 7.0), MINT
        pygame.draw.circle(surf, (10, 14, 34), (cx, cy), r + 3)
        # Triple counter-rotating neon hex shields + laser cross + 4 plasma cannon pods!
        for spin_s, col_h, rad_m in ((t * 4.5, c2, 1.24), (-t * 6.0, PINK, 0.94), (t * 8.0, GOLD, 0.62)):
            pts = [(cx + math.cos(spin_s + k * math.tau / 6) * r * rad_m, cy + math.sin(spin_s + k * math.tau / 6) * r * rad_m) for k in range(6)]
            pygame.draw.polygon(surf, col_h, pts, 2)
        pygame.draw.line(surf, c1, (cx - r - 6, cy), (cx + r + 6, cy), 2)
        pygame.draw.line(surf, c1, (cx, cy - r - 6), (cx, cy + r + 6), 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(3, int(r * 0.36)))
        pygame.draw.circle(surf, c2, (cx, cy), max(2, int(r * 0.2)))
        for k in range(4):
            a = t * 4.5 + k * (math.pi / 2.0) + 0.785
            px, py = int(cx + math.cos(a) * (r + 7)), int(cy + math.sin(a) * (r + 7))
            pygame.draw.circle(surf, GOLD, (px, py), max(3, r // 4))
            pygame.draw.circle(surf, WHITE, (px, py), max(1, r // 7))
    elif style == "infinitydragon":
        c1, c2, c3 = rainbow_color(t * 7.0), rainbow_color(t * 7.0 + 2.3), GOLD
        # Giant flapping draconic wings + double curved rainbow horns + rune circle + 6 dragon pearls!
        for sx in (-1, 1):
            fl = math.sin(t * 8.0) * r * 0.28
            dw = [(cx + sx * int(r * 0.45), cy), (cx + sx * int(r * 1.75), cy - int(r * 0.75) + fl),
                  (cx + sx * int(r * 1.4), cy + int(r * 0.55) + fl * 0.5), (cx + sx * int(r * 0.6), cy + int(r * 0.35))]
            pygame.draw.polygon(surf, (42, 16, 78), dw); pygame.draw.polygon(surf, c1, dw, 2)
        pygame.draw.circle(surf, (14, 12, 38), (cx, cy), r + 2)
        pygame.draw.circle(surf, c1, (cx, cy), r + 3, 2)
        for sx in (-1, 1):
            h1 = [(cx + sx * int(r * 0.24), cy - int(r * 0.45)), (cx + sx * int(r * 1.28), cy - int(r * 1.55)), (cx + sx * int(r * 0.88), cy - int(r * 0.05))]
            pygame.draw.polygon(surf, c3, h1); pygame.draw.polygon(surf, c2, h1, 2)
            pygame.draw.polygon(surf, GOLD, [(cx + sx * int(r * 0.14), cy - int(r * 0.05)), (cx + sx * int(r * 0.62), cy - int(r * 0.3)), (cx + sx * int(r * 0.46), cy + int(r * 0.2))])
            pygame.draw.circle(surf, WHITE, (cx + sx * int(r * 0.38), cy - int(r * 0.08)), max(1, int(r * 0.1)))
        for k in range(6):
            a = -t * 6.5 + k * (math.tau / 6.0)
            pygame.draw.circle(surf, rainbow_color(t * 9.0 + k), (int(cx + math.cos(a) * (r + 7)), int(cy + math.sin(a) * (r + 7))), max(2, r // 4))
    elif style == "apexgod":
        c1, c2, c3 = rainbow_color(t * 8.0), rainbow_color(t * 8.0 + 2.1), rainbow_color(t * 8.0 + 4.2)
        # THE ULTIMATE INSANE APEX GOD BALL: starburst rays + triple counter-rotating sacred stars + floating crown + 8 rainbow gems!
        for k in range(12):
            a = t * 2.5 + k * (math.tau / 12.0)
            rl = r + (10 if k % 2 == 0 else 6)
            pygame.draw.line(surf, rainbow_color(t * 9.0 + k * 0.5), (cx, cy), (int(cx + math.cos(a) * rl), int(cy + math.sin(a) * rl)), 2)
        pygame.draw.circle(surf, (10, 8, 28), (cx, cy), r + 3)
        pygame.draw.circle(surf, GOLD, (cx, cy), r + 4, 2)
        for sp_d, col_s, sc in ((t * 5.0, c1, 1.18), (-t * 6.5, c2, 0.96), (t * 3.5 + 0.4, GOLD, 0.78)):
            pts = [(cx + math.cos(sp_d + k * math.tau / 8) * (r * sc + 3 if k % 2 == 0 else max(3, int(r * 0.44))),
                    cy + math.sin(sp_d + k * math.tau / 8) * (r * sc + 3 if k % 2 == 0 else max(3, int(r * 0.44)))) for k in range(8)]
            pygame.draw.polygon(surf, col_s, pts, 2)
        # Floating Golden Apex Crown
        cr = [(cx - int(r * 0.55), cy - int(r * 0.72)), (cx - int(r * 0.62), cy - int(r * 1.45)), (cx - int(r * 0.2), cy - int(r * 0.95)),
              (cx, cy - int(r * 1.62)), (cx + int(r * 0.2), cy - int(r * 0.95)), (cx + int(r * 0.62), cy - int(r * 1.45)), (cx + int(r * 0.55), cy - int(r * 0.72))]
        pygame.draw.polygon(surf, GOLD, cr); pygame.draw.polygon(surf, WHITE, cr, 1)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(3, int(r * 0.46)))
        pygame.draw.circle(surf, c3, (cx, cy), max(2, int(r * 0.26)))
        for k in range(8):
            a = t * 6.5 + k * (math.tau / 8.0)
            rad_g = r + (9 if k % 2 == 0 else 6)
            pygame.draw.circle(surf, rainbow_color(t * 9.0 + k * 0.8), (int(cx + math.cos(a) * rad_g), int(cy + math.sin(a) * rad_g)), max(2, r // 4))
    # --- 6 REDESIGNED INSANE GOD-TIER ULTRA LEGENDARY SKINS (PAGE 2!!) ---
    elif style == "voidreaper":
        # VOID REAPER GOD: 4 sculpted razor plasma scythe blades + obsidian eclipse + blazing crimson eyes + 4 blood diamonds!
        c_v = (168, 45, 255)
        for k in range(4):
            a = t * 5.5 + k * (math.pi / 2.0)
            b0 = (cx + math.cos(a) * (r * 0.85), cy + math.sin(a) * (r * 0.85))
            b1 = (cx + math.cos(a + 0.45) * (r + 11), cy + math.sin(a + 0.45) * (r + 11))
            b2 = (cx + math.cos(a + 1.05) * (r + 7), cy + math.sin(a + 1.05) * (r + 7))
            b3 = (cx + math.cos(a + 0.55) * (r + 2), cy + math.sin(a + 0.55) * (r + 2))
            scol = CRIMSON if k % 2 == 0 else c_v
            pygame.draw.polygon(surf, scol, [b0, b1, b2, b3])
            pygame.draw.lines(surf, WHITE, False, [b0, b1, b2], 2)
        pygame.draw.circle(surf, (10, 4, 22), (cx, cy), r + 2)
        pygame.draw.circle(surf, CRIMSON, (cx, cy), r + 2, 2)
        pygame.draw.circle(surf, c_v, (cx, cy), max(3, int(r * 0.78)), 2)
        # Sculpted glowing crimson reaper horns & fierce eyes
        for sx in (-1, 1):
            pygame.draw.polygon(surf, CRIMSON, [(cx + sx * int(r * 0.25), cy - int(r * 0.5)), (cx + sx * int(r * 0.88), cy - int(r * 1.38)), (cx + sx * int(r * 0.65), cy - int(r * 0.2))])
            pygame.draw.polygon(surf, WHITE, [(cx + sx * int(r * 0.25), cy - int(r * 0.5)), (cx + sx * int(r * 0.88), cy - int(r * 1.38)), (cx + sx * int(r * 0.65), cy - int(r * 0.2))], 1)
            pygame.draw.polygon(surf, PINK, [(cx + sx * int(r * 0.14), cy - int(r * 0.02)), (cx + sx * int(r * 0.64), cy - int(r * 0.34)), (cx + sx * int(r * 0.46), cy + int(r * 0.22))])
            pygame.draw.circle(surf, WHITE, (cx + sx * int(r * 0.38), cy - int(r * 0.08)), max(1, int(r * 0.12)))
        # Glowing violet rune diamond at chin + 4 orbiting blood gems
        pygame.draw.polygon(surf, c_v, [(cx, cy + int(r * 0.72)), (cx + int(r * 0.24), cy + int(r * 0.44)), (cx, cy + int(r * 0.22)), (cx - int(r * 0.24), cy + int(r * 0.44))])
        for k in range(4):
            a = -t * 6.5 + k * (math.pi / 2.0) + 0.4
            dx, dy = int(cx + math.cos(a) * (r + 10)), int(cy + math.sin(a) * (r + 10))
            pygame.draw.polygon(surf, CRIMSON if k % 2 == 0 else PINK, [(dx, dy - 4), (dx + 3, dy), (dx, dy + 4), (dx - 3, dy)])
    elif style == "stormtitan":
        # ZEUS TITAN: twin blazing golden lightning wings + sculpted Zeus Thunderbolt + electric Zeus Crown + 6 storm diamonds!
        for sx in (-1, 1):
            fl = math.sin(t * 11.0) * r * 0.22
            lw1 = [(cx + sx * int(r * 0.5), cy - int(r * 0.1)), (cx + sx * int(r * 1.65), cy - int(r * 0.95) + fl),
                   (cx + sx * int(r * 1.2), cy - int(r * 0.05)), (cx + sx * int(r * 1.8), cy + int(r * 0.35) - fl), (cx + sx * int(r * 0.6), cy + int(r * 0.45))]
            pygame.draw.polygon(surf, GOLD, lw1); pygame.draw.polygon(surf, SKY, lw1, 2)
        pygame.draw.circle(surf, (10, 22, 66), (cx, cy), r + 2)
        pygame.draw.circle(surf, SKY, (cx, cy), r + 3, 2)
        # Spinning electric inner star ring
        spts = [(cx + math.cos(t * 5.0 + k * math.tau / 12) * (r + 1 if k % 2 == 0 else int(r * 0.68)),
                 cy + math.sin(t * 5.0 + k * math.tau / 12) * (r + 1 if k % 2 == 0 else int(r * 0.68))) for k in range(12)]
        pygame.draw.polygon(surf, (40, 140, 255), spts, 2)
        # Giant Sculpted Filled Golden Zeus Thunderbolt in Center!
        bolt = [(cx + int(r * 0.22), cy - int(r * 0.95)), (cx - int(r * 0.52), cy + int(r * 0.05)),
                (cx - int(r * 0.04), cy + int(r * 0.05)), (cx - int(r * 0.28), cy + int(r * 0.98)),
                (cx + int(r * 0.54), cy - int(r * 0.12)), (cx + int(r * 0.06), cy - int(r * 0.12))]
        pygame.draw.polygon(surf, GOLD, bolt); pygame.draw.polygon(surf, WHITE, bolt, 2)
        # Floating Golden Storm Crown
        cr = [(cx - int(r * 0.56), cy - int(r * 0.72)), (cx - int(r * 0.66), cy - int(r * 1.48)), (cx - int(r * 0.2), cy - int(r * 0.95)),
              (cx, cy - int(r * 1.65)), (cx + int(r * 0.2), cy - int(r * 0.95)), (cx + int(r * 0.66), cy - int(r * 1.48)), (cx + int(r * 0.56), cy - int(r * 0.72))]
        pygame.draw.polygon(surf, GOLD, cr); pygame.draw.polygon(surf, WHITE, cr, 1)
        for k in range(6):
            a = -t * 7.0 + k * (math.tau / 6.0)
            dx, dy = int(cx + math.cos(a) * (r + 9)), int(cy + math.sin(a) * (r + 9))
            pygame.draw.polygon(surf, SKY if k % 2 == 0 else GOLD, [(dx, dy - 4), (dx + 3, dy), (dx, dy + 4), (dx - 3, dy)])
    elif style == "astralseraph":
        # ASTRAL SERAPH: 6 sculpted layered angelic rainbow-gold wings + floating golden double halo + gleaming 4-pt holy star core + 6 star gems!
        c1, c2 = rainbow_color(t * 6.5), GOLD
        for sx in (-1, 1):
            f1 = math.sin(t * 8.0) * r * 0.25
            f2 = math.cos(t * 8.0) * r * 0.18
            w1 = [(cx + sx * int(r * 0.25), cy - int(r * 0.05)), (cx + sx * int(r * 2.0), cy - int(r * 1.15) + f1), (cx + sx * int(r * 1.45), cy + int(r * 0.15) + f1 * 0.5), (cx + sx * int(r * 0.45), cy + int(r * 0.2))]
            w2 = [(cx + sx * int(r * 0.2), cy + int(r * 0.1)), (cx + sx * int(r * 1.8), cy + int(r * 0.15) - f2), (cx + sx * int(r * 1.15), cy + int(r * 0.75)), (cx + sx * int(r * 0.35), cy + int(r * 0.45))]
            w3 = [(cx + sx * int(r * 0.15), cy + int(r * 0.25)), (cx + sx * int(r * 1.3), cy + int(r * 1.05) + f1 * 0.4), (cx + sx * int(r * 0.45), cy + int(r * 0.95))]
            pygame.draw.polygon(surf, WHITE, w1); pygame.draw.polygon(surf, c1, w1, 2)
            pygame.draw.polygon(surf, c2, w2);    pygame.draw.polygon(surf, WHITE, w2, 1)
            pygame.draw.polygon(surf, SKY, w3);   pygame.draw.polygon(surf, c2, w3, 1)
        # Double Floating Radiant Golden Halos above head
        pygame.draw.ellipse(surf, c2, (cx - int(r * 1.18), cy - int(r * 1.62), int(r * 2.36), max(6, int(r * 0.46))), 3)
        pygame.draw.ellipse(surf, WHITE, (cx - int(r * 0.88), cy - int(r * 1.54), int(r * 1.76), max(4, int(r * 0.3))), 1)
        pygame.draw.circle(surf, (18, 26, 62), (cx, cy), r + 2)
        pygame.draw.circle(surf, c2, (cx, cy), r + 2, 2)
        # Crisp 4-point Shining Holy Star inside core
        hstar = [(cx, cy - int(r * 0.95)), (cx + int(r * 0.26), cy - int(r * 0.26)), (cx + int(r * 0.95), cy),
                 (cx + int(r * 0.26), cy + int(r * 0.26)), (cx, cy + int(r * 0.95)), (cx - int(r * 0.26), cy + int(r * 0.26)),
                 (cx - int(r * 0.95), cy), (cx - int(r * 0.26), cy - int(r * 0.26))]
        pygame.draw.polygon(surf, WHITE, hstar); pygame.draw.polygon(surf, c1, hstar, 2)
        pygame.draw.circle(surf, c2, (cx, cy), max(2, int(r * 0.28)))
        for k in range(6):
            a = t * 5.5 + k * (math.tau / 6.0)
            dx, dy = int(cx + math.cos(a) * (r + 9)), int(cy + math.sin(a) * (r + 9))
            pygame.draw.polygon(surf, c2 if k % 2 == 0 else c1, [(dx, dy - 4), (dx + 3, dy), (dx, dy + 4), (dx - 3, dy)])
    elif style == "cyberhydra":
        # CYBER HYDRA: giant sweeping neon-dragon energy horns/blades + counter-rotating octagon tech shield + triple glowing neon eyes + 6 plasma drones!
        c1 = rainbow_color(t * 7.0)
        for sx in (-1, 1):
            fl = math.sin(t * 8.5) * r * 0.18
            # Sweeping cyber-dragon energy blades (Cyan outer + Pink inner)
            b_out = [(cx + sx * int(r * 0.4), cy - int(r * 0.2)), (cx + sx * int(r * 1.85), cy - int(r * 1.05) + fl),
                     (cx + sx * int(r * 1.4), cy + int(r * 0.15)), (cx + sx * int(r * 1.75), cy + int(r * 0.72) - fl), (cx + sx * int(r * 0.5), cy + int(r * 0.4))]
            pygame.draw.polygon(surf, (18, 36, 72), b_out); pygame.draw.polygon(surf, MINT, b_out, 2)
        pygame.draw.circle(surf, (10, 12, 34), (cx, cy), r + 3)
        for sp_s, hc, rm in ((t * 4.5, MINT, 1.15), (-t * 5.5, PINK, 0.86)):
            pts = [(cx + math.cos(sp_s + k * math.tau / 8) * r * rm, cy + math.sin(sp_s + k * math.tau / 8) * r * rm) for k in range(8)]
            pygame.draw.polygon(surf, hc, pts, 2)
        # Triple Fierce Cyber-Hydra Crest Horns (Cyan, Gold, Pink)
        pygame.draw.polygon(surf, GOLD, [(cx - int(r * 0.24), cy - int(r * 0.65)), (cx, cy - int(r * 1.65)), (cx + int(r * 0.24), cy - int(r * 0.65))])
        for sx, hcol in ((-1, MINT), (1, PINK)):
            pygame.draw.polygon(surf, hcol, [(cx + sx * int(r * 0.3), cy - int(r * 0.5)), (cx + sx * int(r * 1.15), cy - int(r * 1.42)), (cx + sx * int(r * 0.78), cy - int(r * 0.15))])
            pygame.draw.polygon(surf, WHITE, [(cx + sx * int(r * 0.3), cy - int(r * 0.5)), (cx + sx * int(r * 1.15), cy - int(r * 1.42)), (cx + sx * int(r * 0.78), cy - int(r * 0.15))], 1)
            # Glowing cyber eyes
            pygame.draw.polygon(surf, hcol, [(cx + sx * int(r * 0.14), cy - int(r * 0.04)), (cx + sx * int(r * 0.6), cy - int(r * 0.28)), (cx + sx * int(r * 0.45), cy + int(r * 0.18))])
        # Center third eye (Gold!) + cyber fangs
        pygame.draw.polygon(surf, GOLD, [(cx, cy - int(r * 0.52)), (cx + int(r * 0.18), cy - int(r * 0.26)), (cx, cy - int(r * 0.05)), (cx - int(r * 0.18), cy - int(r * 0.26))])
        for sx in (-1, 1):
            pygame.draw.polygon(surf, WHITE, [(cx + sx * int(r * 0.36), cy + int(r * 0.32)), (cx + sx * int(r * 0.12), cy + int(r * 0.32)), (cx + sx * int(r * 0.24), cy + int(r * 0.76))])
        for k in range(6):
            a = t * 6.5 + k * (math.tau / 6.0)
            pygame.draw.circle(surf, [MINT, GOLD, PINK][k % 3], (int(cx + math.cos(a) * (r + 9)), int(cy + math.sin(a) * (r + 9))), max(2, r // 4))
    elif style == "supernovaking":
        # BIG BANG CORE: giant 12-pt sculpted filled rainbow-gold supernova star + crisp glowing cosmic ring + dazzling white-rainbow core + 8 comets!
        c1, c2 = rainbow_color(t * 7.5), rainbow_color(t * 7.5 + 2.5)
        spin = t * 3.0
        star_o = [(cx + math.cos(spin + k * math.tau / 16) * (r + 11 if k % 2 == 0 else int(r * 0.66)),
                   cy + math.sin(spin + k * math.tau / 16) * (r + 11 if k % 2 == 0 else int(r * 0.66))) for k in range(16)]
        pygame.draw.polygon(surf, ORANGE, star_o); pygame.draw.polygon(surf, c1, star_o, 2)
        star_i = [(cx + math.cos(-spin * 1.4 + k * math.tau / 12) * (r + 5 if k % 2 == 0 else int(r * 0.5)),
                   cy + math.sin(-spin * 1.4 + k * math.tau / 12) * (r + 5 if k % 2 == 0 else int(r * 0.5))) for k in range(12)]
        pygame.draw.polygon(surf, GOLD, star_i); pygame.draw.polygon(surf, WHITE, star_i, 1)
        pygame.draw.circle(surf, (14, 10, 36), (cx, cy), max(3, int(r * 0.78)))
        pygame.draw.circle(surf, c2, (cx, cy), max(3, int(r * 0.78)), 2)
        pygame.draw.circle(surf, WHITE, (cx, cy), max(3, int(r * 0.48)))
        pygame.draw.circle(surf, c1, (cx, cy), max(2, int(r * 0.26)))
        # Crisp luminous orbital ring
        pygame.draw.ellipse(surf, WHITE, (cx - int(r * 1.85), cy - max(3, int(r * 0.44)), int(r * 3.7), max(6, int(r * 0.88))), 2)
        for k in range(8):
            a = -t * 6.5 + k * (math.tau / 8.0)
            rad_c = r + (10 if k % 2 == 0 else 7)
            cx1, cy1 = int(cx + math.cos(a) * rad_c), int(cy + math.sin(a) * rad_c)
            dx, dy = cx1, cy1
            pygame.draw.polygon(surf, rainbow_color(t * 9.0 + k), [(dx, dy - 4), (dx + 3, dy), (dx, dy + 4), (dx - 3, dy)])
    elif style == "eternitygod":
        # ETERNITY EMPEROR ($100,000 #1 ULTIMATE SKIN!!): massive rainbow dragon-seraph wings + 16-ray divinity halo + triple sacred stars + giant 5-pt jeweled crown + 8 Infinity Stones!
        c1, c2, c3 = rainbow_color(t * 8.5), rainbow_color(t * 8.5 + 2.1), rainbow_color(t * 8.5 + 4.2)
        # 1) Massive sculpted twin Dragon-Seraph Rainbow Wings
        for sx in (-1, 1):
            fl = math.sin(t * 9.0) * r * 0.3
            w1 = [(cx + sx * int(r * 0.3), cy - int(r * 0.05)), (cx + sx * int(r * 2.1), cy - int(r * 1.25) + fl),
                  (cx + sx * int(r * 1.55), cy + int(r * 0.05) + fl * 0.4), (cx + sx * int(r * 0.55), cy + int(r * 0.25))]
            w2 = [(cx + sx * int(r * 0.25), cy + int(r * 0.15)), (cx + sx * int(r * 1.75), cy + int(r * 0.65) - fl * 0.5),
                  (cx + sx * int(r * 1.05), cy + int(r * 1.05)), (cx + sx * int(r * 0.35), cy + int(r * 0.6))]
            pygame.draw.polygon(surf, GOLD, w1); pygame.draw.polygon(surf, c1, w1, 2)
            pygame.draw.polygon(surf, c2, w2);   pygame.draw.polygon(surf, WHITE, w2, 2)
        # 2) Dark cosmic core + triple counter-rotating sacred 8-pt stars
        pygame.draw.circle(surf, (10, 6, 28), (cx, cy), r + 3)
        pygame.draw.circle(surf, GOLD, (cx, cy), r + 4, 2)
        for sp_d, col_m, sc in ((t * 5.0, c1, 1.22), (-t * 6.5, c2, 0.98), (t * 3.5 + 0.4, GOLD, 0.78)):
            pts = [(cx + math.cos(sp_d + k * math.tau / 8) * (r * sc + 3 if k % 2 == 0 else max(3, int(r * 0.44))),
                    cy + math.sin(sp_d + k * math.tau / 8) * (r * sc + 3 if k % 2 == 0 else max(3, int(r * 0.44)))) for k in range(8)]
            pygame.draw.polygon(surf, col_m, pts, 2)
        # 3) Giant Floating 5-Point Jeweled Eternity Emperor Crown
        cr = [(cx - int(r * 0.72), cy - int(r * 0.62)), (cx - int(r * 0.85), cy - int(r * 1.58)), (cx - int(r * 0.32), cy - int(r * 0.96)),
              (cx, cy - int(r * 1.82)), (cx + int(r * 0.32), cy - int(r * 0.96)), (cx + int(r * 0.85), cy - int(r * 1.58)), (cx + int(r * 0.72), cy - int(r * 0.62))]
        pygame.draw.polygon(surf, GOLD, cr); pygame.draw.polygon(surf, WHITE, cr, 2)
        pygame.draw.circle(surf, CRIMSON, (cx, cy - int(r * 1.05)), max(2, r // 5))
        pygame.draw.circle(surf, MINT, (cx - int(r * 0.42), cy - int(r * 0.92)), max(1, r // 7))
        pygame.draw.circle(surf, SKY, (cx + int(r * 0.42), cy - int(r * 0.92)), max(1, r // 7))
        # 4) Blazing Diamond-Prism Heart
        pygame.draw.polygon(surf, WHITE, [(cx, cy - int(r * 0.62)), (cx + int(r * 0.62), cy), (cx, cy + int(r * 0.62)), (cx - int(r * 0.62), cy)])
        pygame.draw.polygon(surf, c3, [(cx, cy - int(r * 0.36)), (cx + int(r * 0.36), cy), (cx, cy + int(r * 0.36)), (cx - int(r * 0.36), cy)])
        # 5) 8 Orbiting Diamond-Cut Rainbow Infinity Stones!
        for k in range(8):
            a = t * 6.5 + k * (math.tau / 8.0)
            rad_e = r + (10 if k % 2 == 0 else 7)
            dx, dy = int(cx + math.cos(a) * rad_e), int(cy + math.sin(a) * rad_e)
            pygame.draw.polygon(surf, rainbow_color(t * 10.0 + k * 0.8), [(dx, dy - 4), (dx + 3, dy), (dx, dy + 4), (dx - 3, dy)])
            pygame.draw.circle(surf, WHITE, (dx, dy), 1)
    else:
        pygame.draw.circle(surf, base, (cx, cy), r)
        pygame.draw.circle(surf, WHITE, (cx - max(1, r // 3), cy - max(1, r // 3)), max(1, r // 3))

    if ring_col is not None:
        pygame.draw.circle(surf, ring_col, (cx, cy), r + 1, 2)


def draw_buddy(surf, cx, cy, r, species, color, panic=False, happy=False, ko=False, t=0.0, gear=None, trim=None):
    cx, cy = int(cx), int(cy)
    tr = trim or GOLD
    dk = (18, 20, 38)

    # 1) Back-layer gear (aura / cape / wings / jetpack)
    if gear == "aura":
        ar = int(r * (1.28 + 0.08 * math.sin(t * 6.0)))
        pygame.draw.circle(surf, tr, (cx, cy), ar, 2)
    elif gear == "cape":
        pygame.draw.polygon(surf, tr, [(cx - r * 0.65, cy + r * 0.1), (cx - r * 1.15, cy + r * 1.05), (cx + r * 1.15, cy + r * 1.05), (cx + r * 0.65, cy + r * 0.1)])
    elif gear == "wings" or species in ("dragon", "phoenix", "griffin", "vamp"):
        wcol = tr if gear == "wings" else color
        for sx in (-1, 1):
            flap = math.sin(t * 7.0) * r * 0.16
            pts = [(cx + sx * r * 0.55, cy), (cx + sx * r * 1.42, cy - r * 0.55 + flap), (cx + sx * r * 1.18, cy + r * 0.35 + flap)]
            pygame.draw.polygon(surf, wcol, pts)
            pygame.draw.polygon(surf, WHITE, pts, 1)
    elif gear == "jetpack":
        for sx in (-1, 1):
            pygame.draw.rect(surf, (70, 82, 118), (int(cx + sx * r * 0.85 - 4), int(cy - r * 0.2), 8, int(r * 0.85)), border_radius=3)
            pygame.draw.polygon(surf, ORANGE, [(cx + sx * r * 0.85 - 3, cy + r * 0.65), (cx + sx * r * 0.85 + 3, cy + r * 0.65), (cx + sx * r * 0.85, cy + r * (1.05 + 0.15 * math.sin(t * 14)))])

    # 2) Species silhouette & head shape
    if species in ("mecha", "bot"):
        pygame.draw.line(surf, tr, (cx, cy - r), (cx, cy - int(r * 1.48)), 3)
        pygame.draw.circle(surf, PINK, (cx, cy - int(r * 1.52)), max(3, int(r * 0.22)))
        pygame.draw.rect(surf, color, (int(cx - r), int(cy - r * 0.88), int(r * 2), int(r * 1.76)), border_radius=7)
        pygame.draw.rect(surf, tr, (int(cx - r), int(cy - r * 0.88), int(r * 2), int(r * 1.76)), width=2, border_radius=7)
        pygame.draw.rect(surf, dk, (int(cx - r * 0.74), int(cy - r * 0.42), int(r * 1.48), int(r * 0.74)), border_radius=5)
    elif species == "knight":
        pygame.draw.polygon(surf, tr, [(cx, cy - r * 1.55), (cx - r * 0.35, cy - r * 0.75), (cx + r * 0.35, cy - r * 0.75)])
        pygame.draw.rect(surf, color, (int(cx - r * 0.92), int(cy - r * 0.9), int(r * 1.84), int(r * 1.8)), border_radius=9)
        pygame.draw.rect(surf, WHITE, (int(cx - r * 0.92), int(cy - r * 0.9), int(r * 1.84), int(r * 1.8)), width=2, border_radius=9)
        pygame.draw.rect(surf, dk, (int(cx - r * 0.68), int(cy - r * 0.22), int(r * 1.36), max(5, int(r * 0.34))), border_radius=3)
    elif species == "golem":
        pts = [(cx + math.cos(k * math.tau / 6 - 0.5) * r * 1.05, cy + math.sin(k * math.tau / 6 - 0.5) * r * 1.05) for k in range(6)]
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, tr, pts, 2)
        pygame.draw.polygon(surf, tr, [(cx - r * 0.3, cy - r * 0.85), (cx, cy - r * 1.45), (cx + r * 0.3, cy - r * 0.85)])
    elif species == "octo":
        for k in range(-2, 3):
            tx = cx + k * r * 0.36
            pygame.draw.circle(surf, color, (int(tx), int(cy + r * 0.82 + math.sin(t * 6 + k) * 2)), max(3, int(r * 0.26)))
        pygame.draw.circle(surf, color, (cx, int(cy - r * 0.06)), int(r * 0.98))
        pygame.draw.circle(surf, tr, (cx, int(cy - r * 0.06)), int(r * 0.98), 2)
    else:
        # Species ears / horns / crests behind head
        if species in ("dragon", "dino"):
            for sx in (-1, 1):
                pygame.draw.polygon(surf, tr, [(cx + sx * r * 0.3, cy - r * 0.72), (cx + sx * r * 0.82, cy - r * 1.42), (cx + sx * r * 0.72, cy - r * 0.42)])
            if species == "dino":
                pygame.draw.polygon(surf, tr, [(cx - r * 0.22, cy - r * 0.82), (cx, cy - r * 1.38), (cx + r * 0.22, cy - r * 0.82)])
        elif species in ("wolf", "kitsune", "cybercat", "tiger", "cat", "fox"):
            eh = 1.38 if species in ("kitsune", "wolf") else 1.2
            for sx in (-1, 1):
                pygame.draw.polygon(surf, color, [(cx + sx * r * 0.78, cy - r * 0.22), (cx + sx * r * 0.92, cy - r * eh), (cx + sx * r * 0.16, cy - r * 0.72)])
                pygame.draw.polygon(surf, tr, [(cx + sx * r * 0.64, cy - r * 0.34), (cx + sx * r * 0.78, cy - r * (eh - 0.22)), (cx + sx * r * 0.3, cy - r * 0.66)])
        elif species == "shark":
            pygame.draw.polygon(surf, tr, [(cx - r * 0.2, cy - r * 0.78), (cx + r * 0.15, cy - r * 1.48), (cx + r * 0.45, cy - r * 0.72)])
        elif species == "unicorn":
            pygame.draw.polygon(surf, rainbow_color(t * 5.0), [(cx - r * 0.24, cy - r * 0.75), (cx, cy - r * 1.62), (cx + r * 0.24, cy - r * 0.75)])
            for sx in (-1, 1):
                pygame.draw.polygon(surf, color, [(cx + sx * r * 0.55, cy - r * 0.55), (cx + sx * r * 0.82, cy - r * 1.15), (cx + sx * r * 0.25, cy - r * 0.82)])
        elif species == "alien":
            for sx in (-1, 1):
                pygame.draw.line(surf, tr, (cx + sx * r * 0.35, cy - r * 0.8), (cx + sx * r * 0.65, cy - r * 1.38), 2)
                pygame.draw.circle(surf, MINT, (int(cx + sx * r * 0.65), int(cy - r * 1.42)), max(3, int(r * 0.2)))
        elif species == "owl":
            for sx in (-1, 1):
                pygame.draw.polygon(surf, tr, [(cx + sx * r * 0.45, cy - r * 0.68), (cx + sx * r * 0.92, cy - r * 1.25), (cx + sx * r * 0.2, cy - r * 0.88)])
        elif species == "samurai":
            pygame.draw.polygon(surf, GOLD, [(cx, cy - r * 0.85), (cx - r * 0.95, cy - r * 1.45), (cx - r * 0.35, cy - r * 0.75)])
            pygame.draw.polygon(surf, GOLD, [(cx, cy - r * 0.85), (cx + r * 0.95, cy - r * 1.45), (cx + r * 0.35, cy - r * 0.75)])
        elif species == "vamp":
            for sx in (-1, 1):
                pygame.draw.polygon(surf, dk, [(cx + sx * r * 0.5, cy - r * 0.55), (cx + sx * r * 1.0, cy - r * 1.35), (cx + sx * r * 0.15, cy - r * 0.78)])
        elif species in ("phoenix", "griffin"):
            pygame.draw.polygon(surf, GOLD, [(cx - r * 0.38, cy - r * 0.72), (cx - r * 0.15, cy - r * 1.38), (cx, cy - r * 0.92), (cx + r * 0.15, cy - r * 1.42), (cx + r * 0.38, cy - r * 0.72)])

        # Main Head
        pygame.draw.circle(surf, color, (cx, cy), int(r))
        pygame.draw.circle(surf, tr, (cx, cy), int(r), 2)
        pygame.draw.circle(surf, WHITE, (int(cx - r * 0.32), int(cy - r * 0.36)), max(2, int(r * 0.16)))

        # Species face details
        if species == "wizard":
            pygame.draw.polygon(surf, tr, [(cx - r * 1.12, cy - r * 0.58), (cx + r * 1.12, cy - r * 0.58), (cx, cy - r * 1.72)])
            pygame.draw.line(surf, GOLD, (cx - int(r * 0.95), cy - int(r * 0.6)), (cx + int(r * 0.95), cy - int(r * 0.6)), 3)
        elif species == "ninja":
            pygame.draw.rect(surf, dk, (int(cx - r * 0.92), int(cy - r * 0.58), int(r * 1.84), int(r * 0.34)), border_radius=3)
            pygame.draw.line(surf, tr, (cx - int(r * 0.92), cy - int(r * 0.42)), (cx + int(r * 0.92), cy - int(r * 0.42)), 3)
            pygame.draw.rect(surf, dk, (int(cx - r * 0.78), int(cy + r * 0.14), int(r * 1.56), int(r * 0.62)), border_radius=5)
        elif species == "astro":
            pygame.draw.circle(surf, (165, 243, 252), (cx, cy), int(r * 1.14), 2)
            pygame.draw.ellipse(surf, (24, 34, 68), (int(cx - r * 0.7), int(cy - r * 0.45), int(r * 1.4), int(r * 0.85)))
        elif species == "tiger":
            for sy in (-0.42, 0.0, 0.36):
                pygame.draw.line(surf, dk, (int(cx - r * 0.9), int(cy + r * sy)), (int(cx - r * 0.52), int(cy + r * sy)), 2)
                pygame.draw.line(surf, dk, (int(cx + r * 0.52), int(cy + r * sy)), (int(cx + r * 0.9), int(cy + r * sy)), 2)
        elif species == "kitsune":
            pygame.draw.polygon(surf, tr, [(cx, cy - r * 0.68), (cx + r * 0.16, cy - r * 0.46), (cx, cy - r * 0.24), (cx - r * 0.16, cy - r * 0.46)])
        elif species == "king":
            pygame.draw.polygon(surf, GOLD, [(cx - r * 0.62, cy - r * 0.74), (cx - r * 0.55, cy - r * 1.38), (cx, cy - r * 0.95), (cx + r * 0.55, cy - r * 1.38), (cx + r * 0.62, cy - r * 0.74)])

    # 3) Front-layer cool gear accessories
    if gear == "crown" and species != "king":
        pygame.draw.polygon(surf, GOLD, [(cx - r * 0.52, cy - r * 0.78), (cx - r * 0.46, cy - r * 1.32), (cx, cy - r * 0.96), (cx + r * 0.46, cy - r * 1.32), (cx + r * 0.52, cy - r * 0.78)])
    elif gear == "halo":
        pygame.draw.ellipse(surf, GOLD, (int(cx - r * 0.68), int(cy - r * 1.48), int(r * 1.36), max(4, int(r * 0.34))), 2)
    elif gear == "horns" and species not in ("dragon", "dino"):
        for sx in (-1, 1):
            pygame.draw.polygon(surf, tr, [(cx + sx * r * 0.32, cy - r * 0.78), (cx + sx * r * 0.72, cy - r * 1.32), (cx + sx * r * 0.62, cy - r * 0.56)])
    elif gear == "bandana" and species != "ninja":
        pygame.draw.line(surf, tr, (int(cx - r * 0.9), int(cy - r * 0.45)), (int(cx + r * 0.9), int(cy - r * 0.45)), 4)
    elif gear == "scarf":
        pygame.draw.rect(surf, tr, (int(cx - r * 0.72), int(cy + r * 0.62), int(r * 1.44), max(4, int(r * 0.34))), border_radius=3)

    # 4) Expressive Eyes & Mouth
    eye_y, ex = int(cy - r * 0.08), int(r * 0.34)
    ecol = MINT if species in ("mecha", "bot", "knight", "astro", "golem") else dk
    if ko:
        for sx in (-ex, ex):
            pygame.draw.line(surf, CRIMSON, (cx + sx - 4, eye_y - 4), (cx + sx + 4, eye_y + 4), 2)
            pygame.draw.line(surf, CRIMSON, (cx + sx + 4, eye_y - 4), (cx + sx - 4, eye_y + 4), 2)
    elif gear == "visor" and not panic:
        pygame.draw.rect(surf, tr, (int(cx - r * 0.66), int(eye_y - r * 0.22), int(r * 1.32), max(5, int(r * 0.42))), border_radius=4)
        pygame.draw.line(surf, WHITE, (int(cx - r * 0.45), int(eye_y - r * 0.06)), (int(cx + r * 0.45), int(eye_y - r * 0.06)), 2)
    elif gear == "shades" and not panic:
        gw, gh = max(4, int(r * 0.42)), max(4, int(r * 0.3))
        pygame.draw.rect(surf, dk, (cx - gw - 2, eye_y - gh // 2, gw, gh), border_radius=2)
        pygame.draw.rect(surf, dk, (cx + 2, eye_y - gh // 2, gw, gh), border_radius=2)
        pygame.draw.line(surf, tr, (cx - gw - 2, eye_y - gh // 2), (cx + gw + 2, eye_y - gh // 2), 2)
    elif happy:
        for sx in (-ex, ex):
            pygame.draw.arc(surf, ecol, (cx + sx - 5, eye_y - 4, 10, 8), 0, math.pi, 2)
        pygame.draw.arc(surf, (235, 60, 120), (cx - 6, cy + 2, 12, 8), math.pi, math.tau, 2)
    elif panic:
        for sx in (-ex, ex):
            pygame.draw.circle(surf, WHITE, (cx + sx, eye_y), max(3, int(r * 0.25)))
            pygame.draw.circle(surf, ecol, (cx + sx, eye_y), max(2, int(r * 0.12)))
        pygame.draw.circle(surf, CRIMSON, (cx, int(cy + r * 0.3)), max(3, int(r * 0.2)))
    else:
        for sx in (-ex, ex):
            er = max(3, int(r * 0.22)) if species in ("owl", "alien") else max(2, int(r * 0.18))
            pygame.draw.circle(surf, GOLD if species == "owl" else (WHITE if species in ("shark", "dragon") else ecol), (cx + sx, eye_y), er)
            if species in ("owl", "shark", "dragon"):
                pygame.draw.circle(surf, dk, (cx + sx, eye_y), max(1, er // 2))
        if species in ("owl", "phoenix", "griffin"):
            pygame.draw.polygon(surf, GOLD, [(cx - 4, cy + 1), (cx + 4, cy + 1), (cx, cy + 7)])
        elif species in ("shark", "dino", "vamp"):
            pygame.draw.line(surf, WHITE, (cx - 5, cy + 4), (cx + 5, cy + 4), 2)
        else:
            pygame.draw.arc(surf, ecol, (cx - 5, cy + 2, 10, 6), math.pi, math.tau, 2)


def _load_font(size, bold=False):
    try:
        return pygame.font.SysFont("segoeui,roboto,dejavusans,arial,sans", size, bold=bold)
    except Exception:
        return pygame.font.Font(None, size + 4)


# ---------------- SIMPLE MAIN GAME ----------------
class BounceRescueGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("BOUNCE RESCUE")
        if IS_WEB:
            self.display = pygame.display.set_mode((WIN_W, WIN_H))
        elif IS_ANDROID:
            self.display = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.display = pygame.display.set_mode((WIN_W, WIN_H), pygame.RESIZABLE)
        self.screen = pygame.Surface((WIN_W, WIN_H))
        self.board_surf = pygame.Surface((BOARD_W, BOARD_H))
        self._vp_rect = pygame.Rect(0, 0, WIN_W, WIN_H)
        self._update_viewport()
        self.active_finger = None
        self.clock = pygame.time.Clock()
        self.sound = SoundEngine()
        self.save = load_save()
        self.sound.set_volume(self.save.get("volume", 1.0))

        self.f_hero = _load_font(38, bold=True)
        self.f_title = _load_font(22, bold=True)
        self.f_h2 = _load_font(16, bold=True)
        self.f_bold = _load_font(14, bold=True)
        self.f_small = _load_font(12, bold=True)
        self.f_tiny = _load_font(11, bold=False)

        self.buttons = []
        self.mode = "story"    # "story" | "boss" | "bonus"
        self.phase = "home"    # "home" | "aim" | "firing" | "rescuing" | "weapon_kill" | "win" | "lose"
        self.modal = None      # None | "levels" | "bosses" | "bonus" | "skins" | "shop"
        self.map_world = 1
        self.boss_page = 0
        self.skin_tab = "ball"
        self.ultra_page = 0

        self.level_idx = 0
        self.bonus_idx = 0
        self.world_id = 1
        self.score = 0
        self.shots_taken = 0
        self.turns_left = 15
        self.max_turns = 15
        self.total_balls = 12
        self.pending_balls = 0
        self.launch_x = BOARD_W / 2.0
        self.next_launch_x = None
        self.aim_angle = -math.pi / 2.0
        self.dragging = False
        self.speed_mult = 1

        self.balls_to_fire = 0
        self.fire_timer = 0.0
        self.fire_dir = (0.0, -1.0)

        self.bricks = []
        self.pickups = []  # +ball rings on board
        self.gadgets = []  # Warp portals & Zap bumpers
        self.balls = []
        self.boss = None
        self.buddy = None
        self.buddy2 = None
        self.weapon = None
        self.weapon2 = None
        self.total_locks = 0
        self.broken_locks = 0
        self.locks_l = 0
        self.locks_r = 0

        self.god_timer = 0.0
        self.fever_timer = 0.0
        self.fever_hit = False
        self.fire_ball_timer = 0.0
        self.cannon_cd = 0.0
        self.combo_tier = 0
        self.frozen = False

        self.combo = 0
        self.shake = 0.0
        self.particles = []
        self.beams = []
        self.rings = []
        self.bolts = []
        self.star_target = None
        self.floats = []
        self.confetti = []
        self.stars_bg = [
            [random.uniform(MARGIN_X, BOARD_W - MARGIN_X), random.uniform(TOP_Y, BOARD_H), random.uniform(16.0, 58.0), random.choice([MINT, SKY, VIOLET, WHITE])]
            for _ in range(42)
        ]
        self.time = 0.0
        self.delay = 0.0
        self.win_info = {}
        self.lose_info = {}

        self.load_story_level(0, keep_home=True)

    # ---------------- HELPERS ----------------
    def is_nm(self):
        return self.save.get("difficulty", "hard") == "nightmare"

    def cur_unlocked(self):
        return self.save.get("nm_unlocked_level", 1) if self.is_nm() else self.save.get("unlocked_level", 1)

    def cur_stars(self):
        return self.save.setdefault("nm_stars", {}) if self.is_nm() else self.save.setdefault("stars", {})

    def get_skin(self):
        for s in BALL_SKINS:
            if s["id"] == self.save["equipped_skin"]:
                return s
        return BALL_SKINS[0]

    def live_stars(self):
        used = self.shots_taken if self.phase == "firing" else (self.shots_taken + 1)
        return calc_stars(used, self.max_turns)

    def cell_rect(self, col, row, w=1, h=1):
        return pygame.Rect(MARGIN_X + col * CELL_W + 3, TOP_Y + row * CELL_H + 3, w * CELL_W - 6, h * CELL_H - 6)

    def cell_center(self, col, row):
        return (MARGIN_X + (col + 0.5) * CELL_W, TOP_Y + (row + 0.5) * CELL_H)

    def add_float(self, x, y, text, color=WHITE):
        self.floats.append({"x": x, "y": y, "text": text, "color": color, "life": 0.85, "max": 0.85})

    def add_ring(self, x, y, color, max_r=64.0):
        self.rings.append({"x": float(x), "y": float(y), "r": 8.0, "max_r": float(max_r), "color": color, "life": 0.34, "max": 0.34})

    def spawn_bolt(self, x, y, color, dmg):
        self.bolts.append({"x": float(x), "y": float(y), "vy": -760.0, "color": color, "dmg": int(dmg)})

    def burst(self, x, y, color, count=12):
        for _ in range(count):
            a = random.uniform(0, math.tau)
            s = random.uniform(60, 220)
            self.particles.append({"x": x, "y": y, "vx": math.cos(a) * s, "vy": math.sin(a) * s, "r": random.uniform(2, 4), "color": color, "life": 0.45, "max": 0.45})

    def spawn_confetti(self, x, y, count=55):
        cols = [MINT, PINK, GOLD, SKY, VIOLET]
        for i in range(count):
            a = -math.pi / 2 + random.uniform(-1.3, 1.3)
            s = random.uniform(130, 300)
            self.confetti.append({"x": x, "y": y, "vx": math.cos(a) * s, "vy": math.sin(a) * s, "w": random.randint(5, 9), "h": random.randint(4, 7), "color": cols[i % 5], "life": 1.6})

    def brick_color(self, b):
        k = b["kind"]
        if k == "lock_l":
            return MINT
        if k in ("lock", "lock_r"):
            return GOLD
        if k == "tnt":
            return ORANGE
        if k == "armor":
            return SLATE
        pal = [MINT, SKY, VIOLET, PINK]
        return pal[min(3, max(0, b["hp"] // 15))]

    def _reset_board(self):
        self.score = 0
        self.shots_taken = 0
        self.pending_balls = 0
        self.launch_x = BOARD_W / 2.0
        self.next_launch_x = None
        self.balls = []
        self.bricks = []
        self.pickups = []
        self.gadgets = []
        self.boss = None
        self.buddy = None
        self.buddy2 = None
        self.weapon = None
        self.weapon2 = None
        self.god_timer = 0.0
        self.fever_timer = 0.0
        self.fever_hit = False
        self.fire_ball_timer = 0.0
        self.cannon_cd = 0.0
        self.combo_tier = 0
        self.frozen = False
        self.combo = 0
        self.particles = []
        self.beams = []
        self.rings = []
        self.bolts = []
        self.star_target = None
        self.floats = []
        self.confetti = []
        self.delay = 0.0
        self.modal = None

    # ---------------- LEVEL LOADING ----------------
    def load_story_level(self, idx, keep_home=False, as_boss_arena=False):
        cfg = RESCUE_LEVELS[idx]
        nm = self.is_nm()
        hp_mult = 1.55 if nm else 1.0
        self._reset_board()

        self.mode = "boss" if as_boss_arena else "story"
        self.level_idx = idx
        self.world_id = cfg["world"]
        self.map_world = cfg["world"]
        self.phase = "home" if keep_home else "aim"
        self.max_turns = max(2, cfg["max_turns"])
        self.turns_left = self.max_turns
        self.total_balls = cfg["balls"]

        bd = cfg["buddy"]
        is_twin = cfg.get("is_twin", False)
        self.buddy = {
            "name": bd["name"], "species": bd["species"], "color": bd["color"],
            "trim": bd.get("trim", GOLD), "gear": bd.get("gear"),
            "rect": self.cell_rect(bd["col"], bd["row"], bd["w"], bd["h"]),
            "rescued": False, "ko": False, "fly_y": 0.0, "accent": MINT,
        }
        if is_twin and cfg.get("buddy2"):
            bd2 = cfg["buddy2"]
            self.buddy2 = {
                "name": bd2["name"], "species": bd2["species"], "color": bd2["color"],
                "trim": bd2.get("trim", GOLD), "gear": bd2.get("gear"),
                "rect": self.cell_rect(bd2["col"], bd2["row"], bd2["w"], bd2["h"]),
                "rescued": False, "ko": False, "fly_y": 0.0, "accent": GOLD,
            }
            self.weapon = {"kind": "sawblade", "name": "LEFT SAWBLADE", "progress": 0.0, "target": 0.0, "destroyed": False, "struck": False}
            self.weapon2 = {"kind": "drill", "name": "RIGHT DRILL", "progress": 0.0, "target": 0.0, "destroyed": False, "struck": False}
        else:
            w_kinds = [("sawblade", "SAWBLADE"), ("spikes", "SPIKE JAWS"), ("guillotine", "LASER BLADE"), ("drill", "PLASMA DRILL")]
            wk, wn = w_kinds[idx % len(w_kinds)]
            self.weapon = {"kind": wk, "name": wn, "progress": 0.0, "target": 0.0, "destroyed": False, "struck": False}

        locks = lc = rc_cnt = 0
        for r, row_str in enumerate(cfg["layout"]):
            for c, ch in enumerate(row_str[:COLS]):
                if ch in (".", "C"):
                    continue
                rc = self.cell_rect(c, r)
                cx, cy = self.cell_center(c, r)
                if ch == "+":
                    self.pickups.append({"x": cx, "y": cy, "r": 14.0, "amount": 2})
                elif ch in ("B", "H", "A", "X", "D", "S", "R", "L", "K", "T", "/", "\\"):
                    if ch == "L":
                        kind = "lock_l" if is_twin else "lock"
                        hp = round(cfg["base_hp"] * 1.45 * hp_mult)
                        locks += 1; lc += 1
                    elif ch == "K":
                        kind, hp = "lock_r", round(cfg["base_hp"] * 1.45 * hp_mult)
                        locks += 1; rc_cnt += 1
                    elif ch == "T":
                        kind, hp = "tnt", max(4, round(cfg["base_hp"] * 0.65 * hp_mult))
                    elif ch in ("A", "X", "H"):
                        kind, hp = "armor", round(cfg["base_hp"] * 1.4 * hp_mult)
                    else:
                        kind = "armor" if ((nm and (r + c) % 2 == 0) or (idx >= 3 and (r + c + idx) % 4 == 0)) else "normal"
                        hp = round(cfg["base_hp"] * hp_mult)
                    self.bricks.append({"rect": rc, "hp": max(3, hp), "max_hp": max(3, hp), "kind": kind, "flash": 0.0})

        if nm and not cfg.get("is_boss") and not is_twin:
            cands = [b for b in self.bricks if b["kind"] == "normal"]
            if cands:
                ex = cands[len(cands) // 2]
                ex["kind"] = "lock"
                ex["hp"] = round(ex["hp"] * 1.3)
                ex["max_hp"] = ex["hp"]
                locks += 1

        if cfg.get("is_boss"):
            bhp = round(cfg["boss_hp"] * hp_mult)
            self.boss = {
                "id": cfg["id"], "name": cfg["boss_name"],
                "rect": self.cell_rect(2, 1, 4, 2),
                "hp": bhp, "max_hp": bhp, "flash": 0.0,
                "vx": 68.0 if not nm else 95.0,
                "accent": CRIMSON if nm else cfg.get("boss_accent", PINK),
            }

        self.locks_l, self.locks_r = (lc, rc_cnt) if is_twin else (0, 0)
        self.total_locks = 1 if cfg.get("is_boss") else locks
        self.broken_locks = 0
        self._seed_block_helpers()

    def load_bonus_level(self, b_idx):
        cfg = BONUS_LEVELS[b_idx]
        nm = self.is_nm()
        hp_mult = 1.55 if nm else 1.0
        self._reset_board()

        self.mode = "bonus"
        self.bonus_idx = b_idx
        self.world_id = cfg["world"]
        self.phase = "aim"
        self.max_turns = max(2, cfg["max_turns"])
        self.turns_left = self.max_turns
        self.total_balls = cfg["balls"]

        b1, b2 = cfg["buddies"]
        self.buddy = {"name": b1["name"], "species": b1["species"], "color": b1["color"],
                      "trim": b1.get("trim", GOLD), "gear": b1.get("gear"),
                      "rect": self.cell_rect(b1["col"], b1["row"], b1["w"], b1["h"]),
                      "rescued": False, "ko": False, "fly_y": 0.0, "accent": MINT}
        self.buddy2 = {"name": b2["name"], "species": b2["species"], "color": b2["color"],
                       "trim": b2.get("trim", GOLD), "gear": b2.get("gear"),
                       "rect": self.cell_rect(b2["col"], b2["row"], b2["w"], b2["h"]),
                       "rescued": False, "ko": False, "fly_y": 0.0, "accent": GOLD}
        self.weapon = {"kind": "sawblade", "name": "LEFT SAWBLADE", "progress": 0.0, "target": 0.0, "destroyed": False, "struck": False}
        self.weapon2 = {"kind": "drill", "name": "RIGHT DRILL", "progress": 0.0, "target": 0.0, "destroyed": False, "struck": False}

        lc = rc_cnt = 0
        for r, row_str in enumerate(cfg["layout"]):
            for c, ch in enumerate(row_str[:COLS]):
                if ch in (".", "C"):
                    continue
                rc = self.cell_rect(c, r)
                cx, cy = self.cell_center(c, r)
                if ch == "+":
                    self.pickups.append({"x": cx, "y": cy, "r": 14.0, "amount": 2})
                elif ch in ("B", "H", "A", "X", "D", "S", "R", "L", "K", "T", "/", "\\"):
                    if ch == "L":
                        kind, hp = "lock_l", round(cfg["base_hp"] * 1.3 * hp_mult); lc += 1
                    elif ch == "K":
                        kind, hp = "lock_r", round(cfg["base_hp"] * 1.3 * hp_mult); rc_cnt += 1
                    elif ch == "T":
                        kind, hp = "tnt", max(4, round(cfg["base_hp"] * 0.55 * hp_mult))
                    elif ch in ("A", "X", "H"):
                        kind, hp = "armor", round(cfg["base_hp"] * 1.3 * hp_mult)
                    else:
                        kind, hp = ("armor" if nm and (r + c) % 2 == 0 else "normal"), round(cfg["base_hp"] * hp_mult)
                    self.bricks.append({"rect": rc, "hp": max(3, hp), "max_hp": max(3, hp), "kind": kind, "flash": 0.0})

        self.locks_l, self.locks_r = lc, rc_cnt
        self.total_locks = lc + rc_cnt
        self.broken_locks = 0
        self._seed_block_helpers()

    def _seed_block_helpers(self):
        """Hide 4 tactical power-ups + Golden Pinata + Mystery ? blocks, plus 45-deg Ramps, Zap Bumpers, Star Target & Warp Portals!"""
        cands = [b for b in self.bricks if b["kind"] == "normal"]
        random.shuffle(cands)
        pool = ["balls", "laser", "power", "mystery", "pinata"]
        for b, inside in zip(cands, pool):
            b["inside"] = inside

        # Turn 2 lower-row normal blocks into cool 45-degree bounce ramps!
        lower = [b for b in self.bricks if b["kind"] == "normal" and not b.get("inside") and b["rect"].top >= TOP_Y + 5 * CELL_H]
        if len(lower) >= 2:
            lower[0]["ramp"] = "tl"
            lower[-1]["ramp"] = "tr"

        # Add 2 Zap Bumpers in the open arcade space right below the blocks (row 7)
        for col in (1, 6):
            bx, by = self.cell_center(col, 7)
            self.gadgets.append({"kind": "bumper", "x": bx, "y": by, "r": 16.0, "flash": 0.0})

        # Add a floating Golden Star Bonus Target gliding between the bumpers!
        sx, sy = self.cell_center(3, 7)
        self.star_target = {"x": BOARD_W / 2.0, "y": sy + 8.0, "vx": 92.0, "r": 15.0, "hits": 0, "cd": 0.0, "flash": 0.0}

        # Add a pair of Warp Portals (Cyan bottom -> Pink top!) on every even/special level!
        if (self.level_idx % 2 == 1) or self.mode == "bonus" or self.boss:
            px1, py1 = self.cell_center(0, 7)
            px2, py2 = self.cell_center(7, 0) if not self.boss else self.cell_center(7, 1)
            # Clear any normal brick overlapping top portal exit
            self.bricks = [b for b in self.bricks if not (b["kind"] == "normal" and b["rect"].collidepoint(int(px2), int(py2)))]
            p1 = {"kind": "portal", "x": px1, "y": py1, "r": 16.0, "color": MINT, "pair": None, "flash": 0.0}
            p2 = {"kind": "portal", "x": px2, "y": py2, "r": 16.0, "color": PINK, "pair": p1, "flash": 0.0}
            p1["pair"] = p2
            self.gadgets.extend([p1, p2])

    def _trigger_block_helper(self, kind, cx, cy):
        if kind == "pinata":
            self.sound.play("fever")
            self.shake = 10.0
            self.add_ring(cx, cy, GOLD, 95.0)
            self.spawn_confetti(cx, cy, 45)
            amt = 60 if self.is_nm() else 40
            self.save["coins"] += amt
            persist_save(self.save)
            self.add_float(cx, cy - 10, f"PINATA +${amt}!!", GOLD)
            for _ in range(4):
                if len(self.balls) < 85:
                    a = random.uniform(-2.6, -0.5)
                    self.balls.append({"x": float(cx), "y": float(cy), "vx": math.cos(a) * BASE_SPEED, "vy": math.sin(a) * BASE_SPEED, "r": BALL_R * 0.85, "dmg": 2, "super": 1, "flat": 0.0, "pcd": 0.0, "ghost": True, "trail": []})
            return
        if kind == "mystery":
            pick = random.choice(["multiball", "megablast", "fever", "jackpot"])
            if pick == "multiball":
                self.sound.play("pickup")
                self.burst(cx, cy, VIOLET, 20)
                for _ in range(4):
                    if len(self.balls) < 85:
                        a = random.uniform(-2.6, -0.5)
                        self.balls.append({"x": float(cx), "y": float(cy), "vx": math.cos(a) * BASE_SPEED, "vy": math.sin(a) * BASE_SPEED, "r": BALL_R * 0.85, "dmg": 1, "super": 1, "flat": 0.0, "pcd": 0.0, "ghost": True, "trail": []})
                self.add_float(cx, cy - 8, "? MULTIBALL +4!", VIOLET)
            elif pick == "megablast":
                self.detonate_tnt(cx, cy)
                self.add_float(cx, cy - 18, "? MEGA BLAST!", ORANGE)
            elif pick == "fever":
                self.fever_timer = 5.5
                self.sound.play("fever")
                self.spawn_confetti(cx, cy, 35)
                self.add_float(cx, cy - 8, "? RAINBOW FEVER!", GOLD)
            else:
                amt = 40
                self.save["coins"] += amt
                persist_save(self.save)
                self.sound.play("coin")
                self.burst(cx, cy, GOLD, 24)
                self.add_float(cx, cy - 8, f"? JACKPOT +${amt}!", GOLD)
            return
        if kind == "balls":
            self.pending_balls += 3
            self.sound.play("pickup")
            self.burst(cx, cy, MINT, 18)
            self.add_float(cx, cy - 8, "+3 BALLS!", MINT)
        elif kind == "laser":
            self.sound.play("boom")
            self.shake = 7.0
            self.beams.append({"x1": MARGIN_X, "y1": cy, "x2": BOARD_W - MARGIN_X, "y2": cy, "color": MINT, "life": 0.28})
            self.beams.append({"x1": cx, "y1": TOP_Y, "x2": cx, "y2": LAUNCH_Y - 24, "color": PINK, "life": 0.28})
            dmg = max(12, round(RESCUE_LEVELS[self.level_idx]["base_hp"] * 1.35))
            for other in list(self.bricks):
                if abs(other["rect"].centery - cy) < 26 or abs(other["rect"].centerx - cx) < 32:
                    self.damage_brick(other, dmg, True)
            if self.boss and (self.boss["rect"].top <= cy <= self.boss["rect"].bottom or self.boss["rect"].left <= cx <= self.boss["rect"].right):
                self.damage_boss(dmg * 2)
            self.add_float(cx, cy - 8, "CROSS LASER!", PINK)
        elif kind == "turn":
            self.turns_left = min(self.max_turns + 4, self.turns_left + 1)
            for wp in (self.weapon, self.weapon2):
                if wp and not wp["destroyed"]:
                    wp["target"] = clamp(1.0 - self.turns_left / max(1, self.max_turns), 0.0, 0.95)
            self.sound.play("pickup")
            self.burst(cx, cy, SKY, 16)
            self.add_float(cx, cy - 8, "+1 TURN!", SKY)
        elif kind == "power":
            for ball in self.balls:
                ball["super"] = max(1, ball["super"])
                ball["dmg"] = max(2, ball["dmg"])
            self.sound.play("paddle")
            self.burst(cx, cy, GOLD, 20)
            self.add_float(cx, cy - 8, "ALL BALLS 2x!", GOLD)
        elif kind == "coins":
            amt = 30 if self.is_nm() else 20
            self.save["coins"] += amt
            persist_save(self.save)
            self.sound.play("coin")
            self.burst(cx, cy, GOLD, 20)
            self.add_float(cx, cy - 8, f"+${amt} TREASURE!", GOLD)

    # ---------------- ACTIONS ----------------
    def launch(self):
        if self.phase != "aim":
            return
        self.phase = "firing"
        self.shots_taken += 1
        self.balls_to_fire = self.total_balls
        self.fire_timer = 0.0
        self.next_launch_x = None
        self.combo = 0
        self.combo_tier = 0
        self.fever_hit = False
        self.fire_dir = (math.cos(self.aim_angle), math.sin(self.aim_angle))

    def recall(self):
        if self.phase != "firing":
            return
        self.balls_to_fire = 0
        if self.next_launch_x is None:
            self.next_launch_x = self.launch_x
        self.balls.clear()
        self.end_turn()

    def buy_item(self, item):
        if self.save["coins"] < item["cost"]:
            self.sound.play("armor")
            return
        self.save["coins"] -= item["cost"]
        inv = self.save.setdefault("powerups", {})
        inv[item["id"]] = inv.get(item["id"], 0) + 1
        persist_save(self.save)
        self.sound.play("pickup")

    def use_item(self, iid):
        inv = self.save.setdefault("powerups", {})
        if inv.get(iid, 0) <= 0 or self.phase not in ("aim", "firing"):
            return
        inv[iid] -= 1
        persist_save(self.save)
        self.modal = None
        if iid == "extra_balls":
            self.total_balls += 8
            self.sound.play("win")
            self.add_float(BOARD_W / 2, BOARD_H / 2, "+8 BALLS!", MINT)
        elif iid == "push_weapon":
            self.frozen = True
            self.turns_left = min(self.max_turns + 5, self.turns_left + 2)
            for wp in (self.weapon, self.weapon2):
                if wp and not wp["destroyed"]:
                    wp["target"] = clamp(1.0 - self.turns_left / max(1, self.max_turns), 0.0, 0.9)
            self.sound.play("pickup")
            self.add_float(BOARD_W / 2, BOARD_H / 2, "+2 TURNS!", SKY)
        elif iid == "laser_sweep":
            self.sound.play("boom")
            self.shake = 10.0
            dmg = max(24, round(RESCUE_LEVELS[self.level_idx]["base_hp"] * 1.4))
            for r_i in (0, 2, 4):
                ly = TOP_Y + (r_i + 0.5) * CELL_H
                self.beams.append({"x1": MARGIN_X, "y1": ly, "x2": BOARD_W - MARGIN_X, "y2": ly, "color": VIOLET, "life": 0.35})
            for b in list(self.bricks):
                if abs(b["rect"].centery - (TOP_Y + 0.5 * CELL_H)) < 28 or abs(b["rect"].centery - (TOP_Y + 2.5 * CELL_H)) < 28 or abs(b["rect"].centery - (TOP_Y + 4.5 * CELL_H)) < 28:
                    self.damage_brick(b, dmg, True)
            if self.boss:
                self.damage_boss(dmg * 3)
            self.add_float(BOARD_W / 2, BOARD_H / 2, "LASER STORM!", VIOLET)
        elif iid == "nuke_meteor":
            self.sound.play("boom")
            self.shake = 18.0
            dmg = max(45, round(RESCUE_LEVELS[self.level_idx]["base_hp"] * 2.5))
            for px, py in ((120, 140), (420, 140), (270, 240), (150, 340), (390, 340)):
                self.burst(px, py, ORANGE, 24)
            for b in list(self.bricks):
                self.damage_brick(b, dmg, True)
            if self.boss:
                self.damage_boss(max(dmg * 3, round(self.boss["max_hp"] * 0.28)))
            self.add_float(BOARD_W / 2, BOARD_H / 2, "NUCLEAR METEOR!!", ORANGE)
        elif iid == "god_balls":
            self.god_timer = 7.0
            self.sound.play("win")
            self.add_float(BOARD_W / 2, BOARD_H / 2, "5x GOD BALLS!!", GOLD)

    # ---------------- DAMAGE & RESCUE ----------------
    def damage_brick(self, b, raw, ignore_armor=False):
        if b not in self.bricks:
            return
        dmg = max(1, raw // 2) if (b["kind"] == "armor" and not ignore_armor) else raw
        b["hp"] -= dmg + (1 if self.fever_timer > 0 else 0)
        b["flash"] = 1.0
        self.combo += 1
        self.score += dmg * (20 if self.fever_timer > 0 else 10)
        self.sound.play_hit(self.combo, b["kind"] == "armor" and not ignore_armor)

        if b.get("inside") == "pinata" and b["hp"] > 0:
            self.save["coins"] += 2
            self.burst(*b["rect"].center, GOLD, 4)

        if self.combo >= 20 and not self.fever_hit:
            self.fever_hit = True
            self.fever_timer = 6.0
            self.sound.play("fever")
            self.shake = 9.0
            self.add_ring(BOARD_W / 2, 160, GOLD, 120.0)
            self.spawn_confetti(BOARD_W / 2, 160, 36)
            self.add_float(BOARD_W / 2, 146, "20x FEVER CANNONS!!", GOLD)
        else:
            tiers = ((15, "15x NICE!", MINT), (35, "35x INSANE!", PINK), (55, "55x UNSTOPPABLE!", GOLD), (85, "85x GODLIKE!!", VIOLET))
            for idx_t, (req, msg, col) in enumerate(tiers, start=1):
                if self.combo >= req and self.combo_tier < idx_t:
                    self.combo_tier = idx_t
                    self.add_float(BOARD_W / 2, 195, msg, col)
                    self.add_ring(BOARD_W / 2, 195, col, 72.0)

        if b["hp"] <= 0:
            self.bricks.remove(b)
            cx, cy = b["rect"].center
            self.burst(cx, cy, self.brick_color(b), 12)
            self.sound.play("break")
            # Instant bonus coins or arcade spark power-up!
            roll = random.random()
            if roll < 0.08:
                self.fire_ball_timer = 6.5
                self.add_ring(cx, cy, ORANGE, 62.0)
                self.add_float(cx, cy - 8, "2x FIREBALLS!", ORANGE)
            elif roll < 0.15 and self.balls:
                spawned = 0
                for b0 in list(self.balls):
                    if spawned >= 4 or len(self.balls) >= 85:
                        break
                    ang = math.atan2(b0["vy"], b0["vx"]) + (0.30 if spawned % 2 == 0 else -0.30)
                    spd = math.hypot(b0["vx"], b0["vy"]) or BASE_SPEED
                    self.balls.append({"x": b0["x"], "y": b0["y"], "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd, "r": BALL_R * 0.9, "dmg": max(1, b0["dmg"]), "super": b0["super"], "flat": 0.0, "pcd": 0.0, "ghost": True, "trail": []})
                    spawned += 1
                if spawned > 0:
                    self.add_ring(cx, cy, VIOLET, 58.0)
                    self.add_float(cx, cy - 8, f"SPLIT +{spawned}!", VIOLET)
            elif roll < 0.42:
                amt = (10 if self.is_nm() else 5) * (2 if self.fever_timer > 0 else 1)
                self.save["coins"] += amt
                self.sound.play("coin")
                if len(self.floats) < 10:
                    self.add_float(cx, cy - 6, f"+${amt}", GOLD)
            if b["kind"] == "tnt":
                self.detonate_tnt(cx, cy)
            elif b.get("inside"):
                self._trigger_block_helper(b["inside"], cx, cy)
            elif b["kind"] in ("lock", "lock_l", "lock_r"):
                self.broken_locks += 1
                self.shake = 7.0
                self.add_ring(cx, cy, GOLD, 84.0)
                self.burst(cx, cy, GOLD, 20)
                self.add_float(cx, cy, "UNLOCKED!", GOLD)
                if b["kind"] == "lock_l":
                    self.locks_l = max(0, self.locks_l - 1)
                    if self.locks_l == 0 and self.buddy and not self.buddy["rescued"]:
                        self._free_twin(self.buddy, self.weapon)
                elif b["kind"] == "lock_r":
                    self.locks_r = max(0, self.locks_r - 1)
                    if self.locks_r == 0 and self.buddy2 and not self.buddy2["rescued"]:
                        self._free_twin(self.buddy2, self.weapon2)
                self.check_win()

    def detonate_tnt(self, x, y):
        self.sound.play("boom")
        self.shake = 11.0
        self.add_ring(x, y, ORANGE, 118.0)
        self.burst(x, y, ORANGE, 24)
        self.add_float(x, y, "BOOM!", ORANGE)
        dmg = max(18, round(RESCUE_LEVELS[self.level_idx]["base_hp"] * 2.1))
        for b in list(self.bricks):
            if math.hypot(b["rect"].centerx - x, b["rect"].centery - y) <= 112:
                self.damage_brick(b, dmg, True)
        if self.boss and math.hypot(self.boss["rect"].centerx - x, self.boss["rect"].centery - y) <= 155:
            self.damage_boss(dmg * 2)

    def damage_boss(self, dmg):
        if not self.boss or self.boss["hp"] <= 0:
            return
        self.boss["hp"] = max(0, self.boss["hp"] - dmg)
        self.boss["flash"] = 1.0
        self.combo += 1
        self.score += dmg * 15
        self.sound.play_hit(self.combo, False)
        if self.boss["hp"] <= 0:
            cx, cy = self.boss["rect"].center
            self.sound.play("boom")
            self.shake = 18.0
            self.burst(cx, cy, PINK, 45)
            self.boss = None
            self.broken_locks = self.total_locks
            self.check_win()

    def _free_twin(self, bd, wp):
        bd["rescued"] = True
        cx, cy = bd["rect"].center
        self.spawn_confetti(cx, cy, 40)
        if wp:
            wp["destroyed"] = True
        self.sound.play("win")
        other = self.buddy2 if bd is self.buddy else self.buddy
        if other and not other["rescued"]:
            self.pending_balls += 5
            self.add_float(cx, cy - 12, f"{bd['name']} SAVED! +5 BALLS", MINT)

    def check_win(self):
        if self.phase in ("rescuing", "win"):
            return
        if self.total_locks > 0 and self.broken_locks >= self.total_locks:
            self.phase = "rescuing"
            self.balls_to_fire = 0
            self.balls.clear()
            self.delay = 1.15
            for bd, wp in ((self.buddy, self.weapon), (self.buddy2, self.weapon2)):
                if bd and not bd["rescued"]:
                    bd["rescued"] = True
                    self.spawn_confetti(*bd["rect"].center, 55)
                if wp:
                    wp["destroyed"] = True
            self.sound.play("win")

    def finish_win(self):
        self.phase = "win"
        used = max(1, self.shots_taken)
        stars = calc_stars(used, self.max_turns)
        mult = 2.0 if self.is_nm() else 1.0

        if self.mode == "bonus":
            cfg = BONUS_LEVELS[self.bonus_idx]
            bs = self.save.setdefault("bonus_stars", {})
            bs[str(cfg["id"])] = max(bs.get(str(cfg["id"]), 0), stars)
            coins = round((cfg["bonus_coins"] + stars * 25) * mult)
            self.save["coins"] += coins
            persist_save(self.save)
            self.win_info = {"buddy": cfg["buddies"][0], "buddy2": cfg["buddies"][1], "stars": stars, "coins": coins, "used": used, "max_turns": self.max_turns, "has_next": self.bonus_idx + 1 < len(BONUS_LEVELS)}
            return

        cfg = RESCUE_LEVELS[self.level_idx]
        sdict = self.cur_stars()
        sdict[str(cfg["id"])] = max(sdict.get(str(cfg["id"]), 0), stars)
        ukey = "nm_unlocked_level" if self.is_nm() else "unlocked_level"
        if cfg["id"] >= self.save.get(ukey, 1) and cfg["id"] < len(RESCUE_LEVELS):
            self.save[ukey] = cfg["id"] + 1
        if cfg.get("is_boss") and cfg["id"] not in self.save["defeated_bosses"]:
            self.save["defeated_bosses"].append(cfg["id"])
        extra = cfg.get("bonus_coins", 0) if cfg.get("is_twin") else (50 if cfg.get("is_boss") else 0)
        coins = round((45 + stars * 25 + extra) * mult)
        self.save["coins"] += coins
        persist_save(self.save)
        self.win_info = {"buddy": cfg["buddy"], "buddy2": cfg.get("buddy2"), "stars": stars, "coins": coins, "used": used, "max_turns": self.max_turns, "has_next": self.level_idx + 1 < len(RESCUE_LEVELS)}

    def end_turn(self):
        if self.phase in ("rescuing", "weapon_kill", "win", "lose"):
            return
        self.total_balls += self.pending_balls
        self.pending_balls = 0
        if self.next_launch_x is not None:
            self.launch_x = clamp(self.next_launch_x, MARGIN_X + 24, BOARD_W - MARGIN_X - 24)
        self.next_launch_x = None

        if self.frozen:
            self.frozen = False
        else:
            self.turns_left -= 1
            for wp in (self.weapon, self.weapon2):
                if wp and not wp["destroyed"]:
                    wp["target"] = clamp(1.0 - self.turns_left / max(1, self.max_turns), 0.0, 1.0)
            # Boss spawns 2 Armored defender bricks every 2 turns!
            if self.boss and self.turns_left > 0 and self.turns_left % 2 == 0:
                cfg = RESCUE_LEVELS[self.level_idx]
                bhp = round(cfg["base_hp"] * (1.4 if self.is_nm() else 1.0))
                spawned = 0
                cols = list(range(COLS))
                random.shuffle(cols)
                for c in cols:
                    if spawned >= 2:
                        break
                    r = 3 + (spawned % 2)
                    rc = self.cell_rect(c, r)
                    if not any(b["rect"].colliderect(rc) for b in self.bricks):
                        self.bricks.append({"rect": rc, "hp": bhp, "max_hp": bhp, "kind": "armor", "flash": 1.0})
                        self.burst(*rc.center, PINK, 8)
                        spawned += 1
            self.sound.play("clank")
            self.shake = 4.0 if self.turns_left <= 3 else 2.0

        if self.turns_left <= 0:
            self.phase = "weapon_kill"
            self.delay = 1.15
            for wp in (self.weapon, self.weapon2):
                if wp and not wp["destroyed"]:
                    wp["target"] = 1.08
            self.sound.play("lose")
            return
        self.phase = "aim"

    # ---------------- PHYSICS ----------------
    def collide_rect(self, ball, rect, pierce=False):
        cx = clamp(ball["x"], rect.left, rect.right)
        cy = clamp(ball["y"], rect.top, rect.bottom)
        dx, dy = ball["x"] - cx, ball["y"] - cy
        d2 = dx * dx + dy * dy
        if d2 > ball["r"] * ball["r"]:
            return False
        dist = math.sqrt(d2) if d2 > 1e-8 else 0.001
        nx, ny = dx / dist, dy / dist
        if dx == 0 and dy == 0:
            dl, dr = abs(ball["x"] - rect.left), abs(rect.right - ball["x"])
            dt, db = abs(ball["y"] - rect.top), abs(rect.bottom - ball["y"])
            m = min(dl, dr, dt, db)
            nx, ny = (-1, 0) if m == dl else (1, 0) if m == dr else (0, -1) if m == dt else (0, 1)
        if not pierce:
            ov = ball["r"] - dist + 0.5
            ball["x"] += nx * ov; ball["y"] += ny * ov
            dot = ball["vx"] * nx + ball["vy"] * ny
            if dot < 0:
                ball["vx"] -= 2 * dot * nx
                ball["vy"] -= 2 * dot * ny
        return True

    def collide_ramp(self, ball, b, pierce=False):
        r = b["rect"]
        if ball["x"] + ball["r"] < r.left or ball["x"] - ball["r"] > r.right or ball["y"] + ball["r"] < r.top or ball["y"] - ball["r"] > r.bottom:
            return False
        verts = [(r.left, r.top), (r.right, r.top), (r.left, r.bottom)] if b["ramp"] == "tl" else [(r.left, r.top), (r.right, r.top), (r.right, r.bottom)]
        best_d, best_pt = 1e9, None
        for i in range(3):
            ax, ay = verts[i]; bx, by = verts[(i + 1) % 3]
            abx, aby = bx - ax, by - ay
            lsq = abx * abx + aby * aby or 1.0
            t = clamp(((ball["x"] - ax) * abx + (ball["y"] - ay) * aby) / lsq, 0.0, 1.0)
            px, py = ax + abx * t, ay + aby * t
            d = math.hypot(ball["x"] - px, ball["y"] - py)
            if d < best_d:
                best_d, best_pt = d, (px, py)
        if best_d > ball["r"]:
            return False
        nx = (ball["x"] - best_pt[0]) / (best_d or 0.001)
        ny = (ball["y"] - best_pt[1]) / (best_d or 0.001)
        if not pierce:
            ov = ball["r"] - best_d + 0.5
            ball["x"] += nx * ov; ball["y"] += ny * ov
            dot = ball["vx"] * nx + ball["vy"] * ny
            if dot < 0:
                ball["vx"] -= 2 * dot * nx
                ball["vy"] -= 2 * dot * ny
        return True

    def zap_nearest(self, x, y):
        best, best_d = None, 200.0
        for b in self.bricks:
            d = math.hypot(b["rect"].centerx - x, b["rect"].centery - y)
            if d < best_d:
                best_d, best = d, b
        if best:
            self.beams.append({"x1": x, "y1": y, "x2": best["rect"].centerx, "y2": best["rect"].centery, "color": GOLD, "life": 0.16})
            self.damage_brick(best, 3, True)
        elif self.boss:
            self.beams.append({"x1": x, "y1": y, "x2": self.boss["rect"].centerx, "y2": self.boss["rect"].centery, "color": GOLD, "life": 0.16})
            self.damage_boss(5)

    def update(self, dt):
        self.time += dt
        if self.shake > 0:
            self.shake = max(0.0, self.shake - dt * 36.0)
        if self.god_timer > 0:
            self.god_timer = max(0.0, self.god_timer - dt)
        if self.fever_timer > 0:
            self.fever_timer = max(0.0, self.fever_timer - dt)
        if self.fire_ball_timer > 0:
            self.fire_ball_timer = max(0.0, self.fire_ball_timer - dt)

        # Glide the Golden Star Bonus Target between the bumpers!
        if self.star_target:
            st = self.star_target
            st["x"] += st["vx"] * dt
            if st["x"] < MARGIN_X + 125:
                st["x"] = MARGIN_X + 125; st["vx"] = abs(st["vx"])
            elif st["x"] > BOARD_W - MARGIN_X - 125:
                st["x"] = BOARD_W - MARGIN_X - 125; st["vx"] = -abs(st["vx"])
            if st["cd"] > 0:
                st["cd"] = max(0.0, st["cd"] - dt)
            if st["flash"] > 0:
                st["flash"] = max(0.0, st["flash"] - dt * 5.0)

        # Rainbow Fever Auto-Cannons on the Ball Launcher!
        if self.fever_timer > 0 and self.phase == "firing":
            self.cannon_cd -= dt
            if self.cannon_cd <= 0:
                self.cannon_cd = 0.24
                bdmg = max(3, round(RESCUE_LEVELS[self.level_idx]["base_hp"] * 0.25))
                self.spawn_bolt(self.launch_x - 20, LAUNCH_Y - 12, rainbow_color(self.time * 9.0), bdmg)
                self.spawn_bolt(self.launch_x + 20, LAUNCH_Y - 12, rainbow_color(self.time * 9.0 + 1.5), bdmg)
                self.sound.play("launch")

        # Animated twinkling starfield (warp speed in Fever!)
        sm = 5.0 if self.fever_timer > 0 else 1.0
        for st in self.stars_bg:
            st[1] += st[2] * sm * dt
            if st[1] > BOARD_H:
                st[1] = TOP_Y
                st[0] = random.uniform(MARGIN_X, BOARD_W - MARGIN_X)

        # Smoothly glide Boss left & right so targeting the Gold Crit Core is fun!
        if self.boss and not self.frozen and self.phase in ("aim", "firing"):
            self.boss["rect"].x += round(self.boss.get("vx", 68.0) * dt)
            if self.boss["rect"].left < MARGIN_X + 6:
                self.boss["rect"].left = MARGIN_X + 6
                self.boss["vx"] = abs(self.boss.get("vx", 68.0))
            elif self.boss["rect"].right > BOARD_W - MARGIN_X - 6:
                self.boss["rect"].right = BOARD_W - MARGIN_X - 6
                self.boss["vx"] = -abs(self.boss.get("vx", 68.0))

        # Weapon movement & KO strike
        for wp, bd in ((self.weapon, self.buddy), (self.weapon2, self.buddy2)):
            if wp and not wp["destroyed"]:
                wp["progress"] += (wp["target"] - wp["progress"]) * min(1.0, dt * 5.0)
                if self.phase == "weapon_kill" and not wp["struck"] and wp["progress"] >= 0.96:
                    wp["struck"] = True
                    self.shake = 16.0
                    self.sound.play("boom")
                    if bd and not bd["rescued"]:
                        bd["ko"] = True
                        self.burst(*bd["rect"].center, CRIMSON, 32)
                        self.add_float(bd["rect"].centerx, bd["rect"].top, "KO!!", CRIMSON)

        if self.phase == "rescuing":
            for bd in (self.buddy, self.buddy2):
                if bd and bd["rescued"]:
                    bd["fly_y"] += dt * 110.0
            self.delay -= dt
            if self.delay <= 0:
                self.finish_win()
        elif self.phase == "weapon_kill":
            self.delay -= dt
            if self.delay <= 0:
                self.phase = "lose"
                self.lose_info = {"title": "TOO SLOW!", "sub": "Aim for Key locks, Portals & TNT for big combos!"}
        else:
            for bd in (self.buddy, self.buddy2):
                if bd and bd["rescued"] and bd["fly_y"] < 140:
                    bd["fly_y"] += dt * 80.0

        for b in self.bricks:
            if b["flash"] > 0:
                b["flash"] = max(0.0, b["flash"] - dt * 5.0)
        for g in self.gadgets:
            if g["flash"] > 0:
                g["flash"] = max(0.0, g["flash"] - dt * 4.0)
        if self.boss and self.boss["flash"] > 0:
            self.boss["flash"] = max(0.0, self.boss["flash"] - dt * 5.0)

        # Launcher Fever Plasma Bolts
        for bl in self.bolts[:]:
            bl["y"] += bl["vy"] * dt
            if bl["y"] < TOP_Y:
                self.bolts.remove(bl)
                continue
            hit_any = False
            if self.boss and self.boss["rect"].collidepoint(int(bl["x"]), int(bl["y"])):
                self.damage_boss(bl["dmg"] * 2)
                self.burst(bl["x"], bl["y"], bl["color"], 8)
                hit_any = True
            else:
                for br in list(self.bricks):
                    if br["rect"].collidepoint(int(bl["x"]), int(bl["y"])):
                        self.damage_brick(br, bl["dmg"], ignore_armor=True)
                        self.burst(bl["x"], bl["y"], bl["color"], 8)
                        hit_any = True
                        break
            if hit_any and bl in self.bolts:
                self.bolts.remove(bl)

        # FX updates
        for rg in self.rings[:]:
            rg["life"] -= dt
            rg["r"] = 8.0 + (rg["max_r"] - 8.0) * (1.0 - max(0.0, rg["life"]) / rg["max"])
            if rg["life"] <= 0:
                self.rings.remove(rg)
        for p in self.particles[:]:
            p["x"] += p["vx"] * dt; p["y"] += p["vy"] * dt; p["vy"] += 260 * dt; p["life"] -= dt
            if p["life"] <= 0:
                self.particles.remove(p)
        for bm in self.beams[:]:
            bm["life"] -= dt
            if bm["life"] <= 0:
                self.beams.remove(bm)
        for f in self.floats[:]:
            f["y"] -= 42 * dt; f["life"] -= dt
            if f["life"] <= 0:
                self.floats.remove(f)
        for c in self.confetti[:]:
            c["x"] += c["vx"] * dt; c["y"] += c["vy"] * dt; c["vy"] += 300 * dt; c["life"] -= dt
            if c["life"] <= 0:
                self.confetti.remove(c)

        # Ball physics
        if self.phase == "firing":
            sim_dt = dt * self.speed_mult
            if self.balls_to_fire > 0:
                self.fire_timer -= sim_dt
                while self.fire_timer <= 0 and self.balls_to_fire > 0:
                    self.balls.append({"x": float(self.launch_x), "y": float(LAUNCH_Y), "vx": self.fire_dir[0] * BASE_SPEED, "vy": self.fire_dir[1] * BASE_SPEED, "r": BALL_R, "dmg": 1, "super": 0, "flat": 0.0, "pcd": 0.0, "ghost": False, "trail": []})
                    self.balls_to_fire -= 1
                    self.fire_timer += 0.05
                    self.sound.play("launch")

            steps = max(2, math.ceil((BASE_SPEED * sim_dt) / 5.5))
            sdt = sim_dt / steps
            pierce = self.god_timer > 0

            for _ in range(steps):
                if self.phase != "firing":
                    break
                for ball in self.balls[:]:
                    if self.phase != "firing":
                        break
                    if ball.get("pcd", 0.0) > 0:
                        ball["pcd"] -= sdt
                    ball["x"] += ball["vx"] * sdt
                    ball["y"] += ball["vy"] * sdt

                    if ball["x"] - ball["r"] < MARGIN_X:
                        ball["x"] = MARGIN_X + ball["r"]; ball["vx"] = abs(ball["vx"])
                    elif ball["x"] + ball["r"] > BOARD_W - MARGIN_X:
                        ball["x"] = BOARD_W - MARGIN_X - ball["r"]; ball["vx"] = -abs(ball["vx"])
                    if ball["y"] - ball["r"] < TOP_Y:
                        ball["y"] = TOP_Y + ball["r"]; ball["vy"] = abs(ball["vy"])

                    if abs(ball["vy"]) < 42:
                        ball["flat"] += sdt
                        if ball["flat"] > 0.35:
                            ball["vy"] += 95.0 if ball["vy"] >= 0 else -95.0
                            ball["flat"] = 0.0
                    else:
                        ball["flat"] = 0.0

                    # Floor return
                    if ball["y"] - ball["r"] > LAUNCH_Y + 6:
                        if not ball.get("ghost") and self.next_launch_x is None:
                            self.next_launch_x = clamp(ball["x"], MARGIN_X + 24, BOARD_W - MARGIN_X - 24)
                        if ball in self.balls:
                            self.balls.remove(ball)
                        continue

                    # Buddy cages
                    for bd in (self.buddy, self.buddy2):
                        if bd and not bd["rescued"]:
                            self.collide_rect(ball, bd["rect"], False)

                    # Boss
                    if self.boss and self.collide_rect(ball, self.boss["rect"], False):
                        mult = (5 if pierce else 1) * (2 if self.fire_ball_timer > 0 else 1)
                        cx, cy = self.boss["rect"].centerx, self.boss["rect"].bottom - 14
                        crit = 2 if math.hypot(ball["x"] - cx, ball["y"] - cy) <= 34 else 1
                        self.damage_boss(ball["dmg"] * mult * crit)
                        if crit > 1:
                            self.add_ring(cx, cy, GOLD, 58.0)
                            self.burst(cx, cy, GOLD, 6)

                    # Bricks (squares + 45-degree bounce ramps!)
                    for br in list(self.bricks):
                        if br not in self.bricks:
                            continue
                        hit = self.collide_ramp(ball, br, pierce) if br.get("ramp") else self.collide_rect(ball, br["rect"], pierce)
                        if hit:
                            fmult = 2 if self.fire_ball_timer > 0 else 1
                            self.damage_brick(br, ball["dmg"] * (5 if pierce else 1) * fmult, ignore_armor=(ball["super"] > 0 or pierce or self.fire_ball_timer > 0))
                            if self.fire_ball_timer > 0:
                                self.burst(ball["x"], ball["y"], ORANGE, 4)
                            if not pierce:
                                break

                    # Floating Golden Star Bonus Target!
                    if self.star_target and self.star_target["cd"] <= 0:
                        st = self.star_target
                        dx_s, dy_s = ball["x"] - st["x"], ball["y"] - st["y"]
                        if dx_s * dx_s + dy_s * dy_s < (ball["r"] + st["r"]) ** 2:
                            st["cd"] = 0.24
                            st["flash"] = 1.0
                            st["hits"] += 1
                            self.combo += 3
                            self.save["coins"] += 5
                            self.sound.play("coin")
                            self.add_ring(st["x"], st["y"], GOLD, 50.0)
                            self.burst(st["x"], st["y"], GOLD, 10)
                            if st["hits"] % 3 == 0:
                                self.pending_balls += 1
                                self.add_float(st["x"], st["y"] - 14, "STAR +1 BALL!", GOLD)
                            else:
                                self.add_float(st["x"], st["y"] - 14, "+$5 STAR!", GOLD)

                    # Interactive Zap Bumpers & Warp Portals!
                    for g in self.gadgets:
                        dx, dy = ball["x"] - g["x"], ball["y"] - g["y"]
                        dist = math.hypot(dx, dy)
                        if dist < ball["r"] + g["r"]:
                            if g["kind"] == "bumper":
                                nx, ny = dx / (dist or 1.0), dy / (dist or 1.0)
                                spd = BASE_SPEED * 1.15
                                ball["x"] = g["x"] + nx * (ball["r"] + g["r"] + 1.0)
                                ball["y"] = g["y"] + ny * (ball["r"] + g["r"] + 1.0)
                                ball["vx"], ball["vy"] = nx * spd, ny * spd
                                g["flash"] = 1.0
                                self.sound.play("bumper")
                                self.zap_nearest(g["x"], g["y"])
                            elif g["kind"] == "portal" and g["pair"] and ball.get("pcd", 0.0) <= 0:
                                ball["x"], ball["y"] = g["pair"]["x"], g["pair"]["y"]
                                ball["pcd"] = 0.28
                                ball["dmg"] = max(ball["dmg"], 2)
                                ball["super"] = max(1, ball["super"])
                                g["flash"] = 1.0; g["pair"]["flash"] = 1.0
                                self.sound.play("portal")
                                self.burst(g["x"], g["y"], g["color"], 8)
                                self.burst(g["pair"]["x"], g["pair"]["y"], g["pair"]["color"], 8)

                    # +Ball pickups
                    for pk in list(self.pickups):
                        if math.hypot(ball["x"] - pk["x"], ball["y"] - pk["y"]) < ball["r"] + pk["r"]:
                            self.pending_balls += pk["amount"]
                            self.sound.play("pickup")
                            self.add_float(pk["x"], pk["y"], f"+{pk['amount']} BALLS", MINT)
                            if pk in self.pickups:
                                self.pickups.remove(pk)

            for ball in self.balls:
                ball["trail"].append((ball["x"], ball["y"]))
                if len(ball["trail"]) > 6:
                    ball["trail"].pop(0)

            if self.balls_to_fire == 0 and not self.balls and self.phase == "firing":
                self.end_turn()

    # ---------------- RENDERING ----------------
    def reg_btn(self, rect, cb, enabled=True):
        self.buttons.append((rect, cb, enabled))

    def text(self, surf, font, msg, col, pos, center=False, right=False):
        img = font.render(str(msg), True, col)
        r = img.get_rect()
        if center:
            r.center = pos
        elif right:
            r.topright = pos
        else:
            r.topleft = pos
        surf.blit(img, r)

    def draw_weapon(self, s, w, bd):
        r = bd["rect"]
        p = clamp(w["progress"], 0.0, 1.08)
        col = SKY if self.frozen else (CRIMSON if self.turns_left <= 3 else PINK)
        if w["kind"] == "sawblade":
            sx = MARGIN_X + 16 + (r.centerx - 8 - (MARGIN_X + 16)) * p
            sy = r.centery
            pygame.draw.rect(s, (64, 72, 98), (MARGIN_X, int(sy - 7), max(8, int(sx - MARGIN_X)), 14), border_radius=4)
            spin = 0.0 if self.frozen else self.time * 11.0
            pts = [(sx + math.cos(spin + k * math.tau / 20) * (24 if k % 2 == 0 else 17),
                    sy + math.sin(spin + k * math.tau / 20) * (24 if k % 2 == 0 else 17)) for k in range(20)]
            pygame.draw.polygon(s, WHITE, pts)
            pygame.draw.polygon(s, col, pts, 2)
            pygame.draw.circle(s, col, (int(sx), int(sy)), 6)
        elif w["kind"] == "spikes":
            lx = MARGIN_X + 14 + (r.centerx - 12 - (MARGIN_X + 14)) * p
            rx = (BOARD_W - MARGIN_X - 14) - ((BOARD_W - MARGIN_X - 14) - (r.centerx + 12)) * p
            sy = r.centery
            pygame.draw.rect(s, (64, 72, 98), (MARGIN_X, int(sy - 12), max(8, int(lx - MARGIN_X)), 24), border_radius=4)
            pygame.draw.rect(s, (64, 72, 98), (int(rx), int(sy - 12), max(8, int((BOARD_W - MARGIN_X) - rx)), 24), border_radius=4)
            for off in (-10, 0, 10):
                pygame.draw.polygon(s, col, [(lx, sy + off - 4), (lx + 13, sy + off), (lx, sy + off + 4)])
                pygame.draw.polygon(s, col, [(rx, sy + off - 4), (rx - 13, sy + off), (rx, sy + off + 4)])
        elif w["kind"] == "guillotine":
            gy = TOP_Y + 6 + (r.centery - (TOP_Y + 6)) * p
            bx, bw = r.centerx, r.w + 14
            pygame.draw.line(s, (80, 90, 125), (bx - bw // 3, TOP_Y), (bx - bw // 3, int(gy)), 3)
            pygame.draw.line(s, (80, 90, 125), (bx + bw // 3, TOP_Y), (bx + bw // 3, int(gy)), 3)
            blade = [(bx - bw // 2, gy - 12), (bx + bw // 2, gy - 12), (bx + bw // 2, gy + 2), (bx - bw // 2, gy + 10)]
            pygame.draw.polygon(s, WHITE, blade)
            pygame.draw.polygon(s, col, blade, 2)
        else:
            dx = (BOARD_W - MARGIN_X - 18) - ((BOARD_W - MARGIN_X - 18) - (r.centerx + 10)) * p
            sy = r.centery
            pygame.draw.rect(s, (64, 72, 98), (int(dx), int(sy - 10), max(8, int((BOARD_W - MARGIN_X) - dx)), 20), border_radius=4)
            pygame.draw.polygon(s, ORANGE if not self.frozen else SKY, [(dx, sy - 14), (dx - 32, sy), (dx, sy + 14)])
            pygame.draw.polygon(s, WHITE, [(dx, sy - 14), (dx - 32, sy), (dx, sy + 14)], 2)

    def render_top_and_bottom(self):
        nm = self.is_nm()
        # CLEAN TOP BAR (no sidebars!)
        top = pygame.Rect(BOARD_X, 10, BOARD_W, 44)
        draw_card(self.screen, top, (32, 14, 28) if nm else CARD_BG, CRIMSON if nm else CARD_BORDER, radius=13, bw=2 if nm else 1)

        b_home = pygame.Rect(top.x + 8, top.y + 7, 66, 30)
        draw_card(self.screen, b_home, (32, 40, 74), WHITE, radius=9)
        self.text(self.screen, self.f_small, "HOME", WHITE, b_home.center, center=True)
        self.reg_btn(b_home, self._go_home)

        if self.mode == "bonus":
            lbl, lcol = f"BONUS {self.bonus_idx + 1}", GOLD
        elif self.buddy2:
            lbl, lcol = f"{'NM ' if nm else ''}L{self.level_idx + 1} x2", CRIMSON if nm else GOLD
        else:
            lbl, lcol = f"{'NM ' if nm else ''}LVL {self.level_idx + 1}", CRIMSON if nm else WHITE
        self.text(self.screen, self.f_bold, lbl, lcol, (top.x + 86, top.y + 13))

        # Live Stars + Turns
        ls = self.live_stars()
        for k in range(3):
            self.text(self.screen, self.f_title, "*", GOLD if k < ls else (55, 60, 90), (top.centerx - 48 + k * 22, top.centery + 1), center=True)
        t_col = CRIMSON if self.turns_left <= 3 else PINK
        self.text(self.screen, self.f_bold, f"{self.turns_left}T", t_col, (top.centerx + 38, top.centery), center=True)

        # Coins + Skins
        self.text(self.screen, self.f_bold, f"${self.save['coins']}", GOLD, (top.right - 92, top.centery), center=True)
        b_sk = pygame.Rect(top.right - 64, top.y + 7, 56, 30)
        draw_card(self.screen, b_sk, (64, 42, 78), VIOLET, radius=9)
        self.text(self.screen, self.f_tiny, "SKINS", WHITE, b_sk.center, center=True)
        self.reg_btn(b_sk, lambda: self._open_modal("skins"))

        # CLEAN BOTTOM BAR (540px total: SPEED, RECALL, RETRY, VOL, SHOP)
        bot_y = BOARD_Y + BOARD_H + 12
        b_spd = pygame.Rect(BOARD_X, bot_y, 98, 42)
        draw_card(self.screen, b_spd, (28, 56, 74) if self.speed_mult > 1 else CARD_BG, MINT if self.speed_mult > 1 else CARD_BORDER, radius=12)
        self.text(self.screen, self.f_small, f"SPEED {self.speed_mult}x", MINT if self.speed_mult > 1 else WHITE, b_spd.center, center=True)
        self.reg_btn(b_spd, self._toggle_speed)

        b_rec = pygame.Rect(BOARD_X + 106, bot_y, 96, 42)
        can_rec = self.phase == "firing"
        draw_card(self.screen, b_rec, (70, 26, 52) if can_rec else (18, 20, 38), PINK if can_rec else CARD_BORDER, radius=12)
        self.text(self.screen, self.f_small, "RECALL", WHITE if can_rec else MUTED, b_rec.center, center=True)
        self.reg_btn(b_rec, self.recall, enabled=can_rec)

        b_ret = pygame.Rect(BOARD_X + 210, bot_y, 84, 42)
        draw_card(self.screen, b_ret, CARD_BG, CARD_BORDER, radius=12)
        self.text(self.screen, self.f_small, "RETRY", WHITE, b_ret.center, center=True)
        self.reg_btn(b_ret, self._retry)

        vol_pct = int(round(self.sound.volume * 100))
        b_vol = pygame.Rect(BOARD_X + 302, bot_y, 108, 42)
        v_col = MUTED if vol_pct == 0 else SKY
        draw_card(self.screen, b_vol, (22, 42, 66) if vol_pct > 0 else (26, 20, 36), v_col, radius=12)
        self.text(self.screen, self.f_small, "MUTED" if vol_pct == 0 else f"VOL {vol_pct}%", v_col if vol_pct == 0 else WHITE, b_vol.center, center=True)
        self.reg_btn(b_vol, self._cycle_volume)

        inv_cnt = sum(self.save.get("powerups", {}).values())
        b_shop = pygame.Rect(BOARD_X + 418, bot_y, 122, 42)
        draw_card(self.screen, b_shop, (76, 46, 18), GOLD, radius=12, bw=2)
        self.text(self.screen, self.f_small, f"SHOP ({inv_cnt})", GOLD, b_shop.center, center=True)
        self.reg_btn(b_shop, lambda: self._open_modal("shop"))

    def render_board(self):
        s = self.board_surf
        nm = self.is_nm()
        accent = rainbow_color(self.time * 8.0) if self.fever_timer > 0 else (CRIMSON if nm else WORLD_THEMES[clamp(self.world_id - 1, 0, len(WORLD_THEMES) - 1)]["accent"])
        s.fill((28, 10, 20) if nm else (14, 17, 36))

        # Animated twinkling starfield (warp streaks in Rainbow Fever!)
        for sx, sy, spd, scol in self.stars_bg:
            if self.fever_timer > 0:
                pygame.draw.line(s, rainbow_color(self.time * 7.0 + sx * 0.03), (int(sx), int(sy)), (int(sx), int(sy - 12)), 2)
            else:
                pygame.draw.circle(s, scol, (int(sx), int(sy)), 2 if spd > 42 else 1)

        pygame.draw.rect(s, accent, (MARGIN_X, TOP_Y, BOARD_W - MARGIN_X * 2, LAUNCH_Y - TOP_Y + 12), width=3 if self.fever_timer > 0 else 2, border_radius=10)

        # Draw Zap Bumpers & Paired Warp Portals
        for g in self.gadgets:
            gx, gy = int(g["x"]), int(g["y"])
            rad = int(g["r"] * (1.0 + 0.08 * math.sin(self.time * 5) + g["flash"] * 0.25))
            if g["kind"] == "bumper":
                pygame.draw.circle(s, WHITE if g["flash"] > 0.2 else GOLD, (gx, gy), rad)
                pygame.draw.circle(s, BG_DARK, (gx, gy), max(4, rad - 5), 2)
                self.text(s, self.f_tiny, "ZAP", BG_DARK, (gx, gy), center=True)
            elif g["kind"] == "portal":
                pygame.draw.circle(s, (14, 16, 36), (gx, gy), rad)
                pygame.draw.circle(s, g["color"], (gx, gy), rad, 4)
                pygame.draw.circle(s, WHITE, (gx, gy), max(3, rad // 3), 2)

        # Draw Floating Golden Star Bonus Target!
        if self.star_target:
            st = self.star_target
            sx, sy = st["x"], st["y"]
            sr = st["r"] * (1.0 + 0.12 * math.sin(self.time * 6.5) + st["flash"] * 0.35)
            spin = self.time * 2.6
            pts = []
            for k in range(10):
                ang = spin + k * math.pi / 5.0
                rad_k = sr if k % 2 == 0 else sr * 0.48
                pts.append((sx + math.cos(ang) * rad_k, sy + math.sin(ang) * rad_k))
            pygame.draw.polygon(s, WHITE if st["flash"] > 0.2 else GOLD, pts)
            pygame.draw.polygon(s, ORANGE, pts, 2)

        # +Ball pickups
        for pk in self.pickups:
            pygame.draw.circle(s, (20, 68, 66), (int(pk["x"]), int(pk["y"])), int(pk["r"]))
            pygame.draw.circle(s, MINT, (int(pk["x"]), int(pk["y"])), int(pk["r"]), 2)
            self.text(s, self.f_small, f"+{pk['amount']}", MINT, (int(pk["x"]), int(pk["y"])), center=True)

        # Trapped Buddy / Twin Buddies
        for bd in (self.buddy, self.buddy2):
            if not bd:
                continue
            r = bd["rect"]
            panic = self.turns_left <= 3 and not bd["rescued"]
            ccol = PINK if panic else bd["accent"]
            if not bd["rescued"]:
                ov = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
                pygame.draw.rect(ov, (ccol[0], ccol[1], ccol[2], 45), (0, 0, r.w, r.h), border_radius=12)
                s.blit(ov, r.topleft)
                pygame.draw.rect(s, ccol, r, width=3, border_radius=12)
                tag_msg = "SOS!!" if panic else ("NICE!!" if self.combo >= 10 else bd["name"].upper()[:10])
                self.text(s, self.f_tiny, tag_msg, PINK if panic else (MINT if self.combo >= 10 else GOLD), (r.centerx, r.bottom - 8), center=True)
            bob = math.sin(self.time * 4.5) * 4
            draw_buddy(s, r.centerx, r.centery - bd["fly_y"] + bob - 3, 20 if r.h > 64 else 14, bd["species"], bd["color"], panic=panic, happy=bd["rescued"], ko=bd["ko"], t=self.time, gear=bd.get("gear"), trim=bd.get("trim"))

        # Boss
        if self.boss:
            br = self.boss["rect"]
            pygame.draw.rect(s, WHITE if self.boss["flash"] > 0.2 else self.boss["accent"], br, border_radius=15)
            pygame.draw.rect(s, GOLD, br, width=3, border_radius=15)
            pygame.draw.rect(s, BG_DARK, (br.centerx - 54, br.centery - 24, 108, 26), border_radius=7)
            pygame.draw.rect(s, MINT, (br.centerx - 36, br.centery - 16, 22, 10), border_radius=3)
            pygame.draw.rect(s, MINT, (br.centerx + 14, br.centery - 16, 22, 10), border_radius=3)
            # Gold Crit Core
            cx, cy = br.centerx, br.bottom - 14
            pygame.draw.polygon(s, GOLD, [(cx, cy - 11), (cx + 11, cy), (cx, cy + 11), (cx - 11, cy)])
            self.text(s, self.f_bold, f"HP {self.boss['hp']}", WHITE, (br.centerx, br.centery + 10), center=True)

        # Clean Bricks (with hit-pop, crack lines, 45-deg Ramps & inside-block badges!)
        inside_meta = {
            "balls":   ("+3",  MINT),
            "laser":   ("ZAP", PINK),
            "turn":    ("+1T", SKY),
            "power":   ("2x",  GOLD),
            "coins":   ("$$",  GOLD),
            "mystery": ("?",   VIOLET),
            "pinata":  ("$$$", rainbow_color(self.time * 7.0)),
        }
        for b in self.bricks:
            r = b["rect"]
            col = WHITE if b["flash"] > 0.2 else self.brick_color(b)
            if b.get("ramp"):
                pts = [(r.left, r.top), (r.right, r.top), (r.left, r.bottom)] if b["ramp"] == "tl" else [(r.left, r.top), (r.right, r.top), (r.right, r.bottom)]
                pygame.draw.polygon(s, col, pts)
                pygame.draw.polygon(s, WHITE, pts, 2)
                tx = r.left + r.w * (0.30 if b["ramp"] == "tl" else 0.70)
                self.text(s, self.f_small, b["hp"], BG_DARK, (tx, r.top + r.h * 0.34), center=True)
                continue

            pop = int(b["flash"] * 3)
            dr = r.inflate(pop, pop) if pop > 0 else r
            pygame.draw.rect(s, col, dr, border_radius=10)
            # Crack lines when damaged below 50% HP
            if b["hp"] < b["max_hp"] * 0.5:
                pygame.draw.lines(s, BG_DARK, False, [(dr.left + 8, dr.top + 6), (dr.centerx - 3, dr.centery), (dr.right - 9, dr.bottom - 6)], 2)

            ins = b.get("inside")
            if ins and ins in inside_meta:
                lbl_i, icol = inside_meta[ins]
                pygame.draw.rect(s, icol, dr, width=3, border_radius=10)
                badge = pygame.Rect(dr.right - 26, dr.top + 2, 24, 15)
                pygame.draw.rect(s, BG_DARK, badge, border_radius=5)
                self.text(s, self.f_tiny, lbl_i, icol, badge.center, center=True)
            elif b["kind"] in ("armor", "lock", "lock_l", "lock_r"):
                pygame.draw.rect(s, WHITE, dr, width=2, border_radius=10)
            tag = "KEY " if b["kind"] in ("lock", "lock_l", "lock_r") else ("TNT " if b["kind"] == "tnt" else "")
            cy_txt = dr.centery + 5 if ins else dr.centery
            self.text(s, self.f_small if tag else self.f_bold, f"{tag}{b['hp']}", BG_DARK, (dr.centerx, cy_txt), center=True)

        # Approaching Weapon(s)
        for wp, bd in ((self.weapon, self.buddy), (self.weapon2, self.buddy2)):
            if wp and not wp["destroyed"] and bd and not bd["rescued"]:
                self.draw_weapon(s, wp, bd)

        # Laser beams & Paddle Plasma Bolts
        for bm in self.beams:
            pygame.draw.line(s, bm["color"], (bm["x1"], bm["y1"]), (bm["x2"], bm["y2"]), 6)
        for bl in self.bolts:
            bx, by = int(bl["x"]), int(bl["y"])
            pygame.draw.line(s, bl["color"], (bx, by - 12), (bx, by + 10), 5)
            pygame.draw.line(s, WHITE, (bx, by - 10), (bx, by + 6), 2)

        # Shockwave Rings
        for rg in self.rings:
            alpha = max(0.0, rg["life"] / rg["max"])
            w = max(1, int(4 * alpha))
            pygame.draw.circle(s, rg["color"], (int(rg["x"]), int(rg["y"])), max(2, int(rg["r"])), w)

        # Aim Sight
        if self.phase == "aim" and self.modal is None:
            x, y = self.launch_x, float(LAUNCH_Y)
            dx, dy = math.cos(self.aim_angle), math.sin(self.aim_angle)
            pts = [(x, y)]
            bounces = 0
            obs = [b["rect"] for b in self.bricks] + ([self.boss["rect"]] if self.boss else [])
            for _ in range(160):
                x += dx * 6; y += dy * 6
                bounced = False
                if x - BALL_R < MARGIN_X:
                    x = MARGIN_X + BALL_R; dx = abs(dx); bounced = True
                elif x + BALL_R > BOARD_W - MARGIN_X:
                    x = BOARD_W - MARGIN_X - BALL_R; dx = -abs(dx); bounced = True
                if y - BALL_R < TOP_Y:
                    y = TOP_Y + BALL_R; dy = abs(dy); bounced = True
                if not bounced:
                    for r in obs:
                        if r.left - BALL_R < x < r.right + BALL_R and r.top - BALL_R < y < r.bottom + BALL_R:
                            if min(abs(x - r.left), abs(r.right - x)) < min(abs(y - r.top), abs(r.bottom - y)):
                                dx = -dx
                            else:
                                dy = -dy
                            bounced = True; break
                if bounced:
                    pts.append((x, y)); bounces += 1
                    if bounces >= 2:
                        break
                if y > LAUNCH_Y:
                    break
            pts.append((x, y))
            gcol = CRIMSON if nm else MINT
            for i in range(len(pts) - 1):
                ax, ay = pts[i]; bx, by = pts[i + 1]
                st = max(1, int(math.hypot(bx - ax, by - ay) // 14))
                for k in range(0, st, 2):
                    pygame.draw.line(s, gcol, (ax + (bx - ax) * k / st, ay + (by - ay) * k / st), (ax + (bx - ax) * min(st, k + 1) / st, ay + (by - ay) * min(st, k + 1) / st), 3)

        # Launcher & Balls (with Comet Trails, Fever Auto-Cannons & Custom Ball Skin!)
        skin = self.get_skin()
        if self.fever_timer > 0 and self.phase == "firing":
            cc = rainbow_color(self.time * 10.0)
            for cx_c in (int(self.launch_x - 20), int(self.launch_x + 20)):
                pygame.draw.rect(s, cc, (cx_c - 4, LAUNCH_Y - 12, 8, 14), border_radius=3)
                pygame.draw.rect(s, WHITE, (cx_c - 2, LAUNCH_Y - 14, 4, 5), border_radius=2)
        draw_skinned_ball(s, self.launch_x, LAUNCH_Y, 10, skin, self.time)
        self.text(s, self.f_small, f"x{self.balls_to_fire or self.total_balls}", WHITE, (int(self.launch_x), LAUNCH_Y + 18), center=True)
        tier = skin.get("tier", "BALL")
        for ball in self.balls:
            scol = rainbow_color(self.time * 8.0) if skin.get("color") == "rainbow" else skin.get("color", MINT)
            t_col = rainbow_color(self.time * 8.0) if (self.fever_timer > 0 or tier == "ULTRA") else (ORANGE if self.fire_ball_timer > 0 else (GOLD if (ball["super"] > 0 or self.god_timer > 0) else scol))
            tr = ball.get("trail", [])
            n_tr = len(tr)
            for idx_tr, (tx, ty) in enumerate(tr):
                if tier == "ULTRA":
                    rad_tr = max(3, int(ball["r"] * (idx_tr + 2) / (n_tr + 1)))
                    c_tr = rainbow_color(self.time * 10.0 + idx_tr * 0.7)
                    pygame.draw.circle(s, c_tr, (int(tx), int(ty)), rad_tr)
                    if idx_tr % 2 == 0:
                        sp_a = self.time * 12.0 + idx_tr * 1.9
                        pygame.draw.circle(s, WHITE, (int(tx + math.cos(sp_a) * 6), int(ty + math.sin(sp_a) * 6)), 2)
                elif tier == "LEGEND":
                    rad_tr = max(2, int(ball["r"] * (idx_tr + 1.5) / (n_tr + 1.5)))
                    pygame.draw.circle(s, GOLD if idx_tr % 2 == 0 else scol, (int(tx), int(ty)), rad_tr)
                else:
                    rad_tr = max(2, int(ball["r"] * (idx_tr + 1) / (n_tr + 2)))
                    pygame.draw.circle(s, t_col, (int(tx), int(ty)), rad_tr)
            ring = rainbow_color(self.time * 8.0) if (self.fever_timer > 0 or tier == "ULTRA") else (ORANGE if self.fire_ball_timer > 0 else (GOLD if (ball["super"] > 0 or self.god_timer > 0 or tier in ("LEGEND", "MYTHIC")) else None))
            draw_skinned_ball(s, ball["x"], ball["y"], ball["r"], skin, self.time, ring_col=ring)

        # Active Buff / Combo / Fever Pill on Board
        if self.fever_timer > 0:
            self.text(s, self.f_h2, f"FEVER CANNONS! {self.combo}x", rainbow_color(self.time * 9.0), (BOARD_W // 2, LAUNCH_Y - 38), center=True)
        elif self.fire_ball_timer > 0 and self.phase == "firing":
            self.text(s, self.f_bold, f"2x FIREBALLS! {self.combo}x", ORANGE, (BOARD_W // 2, LAUNCH_Y - 38), center=True)
        elif self.combo >= 8 and self.phase == "firing":
            self.text(s, self.f_bold, f"{self.combo}x COMBO!", GOLD, (BOARD_W // 2, LAUNCH_Y - 38), center=True)

        for p in self.particles:
            pygame.draw.circle(s, p["color"], (int(p["x"]), int(p["y"])), max(1, int(p["r"] * p["life"] / p["max"])))
        for c in self.confetti:
            pygame.draw.rect(s, c["color"], (int(c["x"]), int(c["y"]), c["w"], c["h"]))
        for f in self.floats:
            self.text(s, self.f_bold, f["text"], f["color"], (int(f["x"]), int(f["y"])), center=True)

        ox = int(random.uniform(-self.shake, self.shake)) if self.shake > 0.2 else 0
        oy = int(random.uniform(-self.shake, self.shake)) if self.shake > 0.2 else 0
        self.screen.blit(s, (BOARD_X + ox, BOARD_Y + oy))

    # ---------------- CLEAN MODALS ----------------
    def render_overlays(self):
        if not (self.modal or self.phase in ("home", "win", "lose")):
            return
        ov = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        ov.fill((8, 10, 24, 215))
        self.screen.blit(ov, (0, 0))
        self.buttons.clear()

        if self.modal == "levels":
            self._modal_levels()
        elif self.modal == "bosses":
            self._modal_bosses()
        elif self.modal == "bonus":
            self._modal_bonus()
        elif self.modal == "skins":
            self._modal_skins()
        elif self.modal == "shop":
            self._modal_shop()
        elif self.phase == "home":
            self._modal_home()
        elif self.phase == "win":
            self._modal_win()
        elif self.phase == "lose":
            self._modal_lose()

    def _modal_home(self):
        box = pygame.Rect(30, 110, WIN_W - 60, 540)
        nm = self.is_nm()
        draw_card(self.screen, box, (20, 22, 50), CRIMSON if nm else MINT, radius=24, bw=2)
        self.text(self.screen, self.f_hero, "BOUNCE RESCUE", WHITE, (box.centerx, box.y + 52), center=True)
        self.text(self.screen, self.f_small, "Break KEY locks before the weapon reaches your buddy!", MUTED, (box.centerx, box.y + 92), center=True)

        for i in range(5):
            bd = BUDDY_ROSTER[i]
            draw_buddy(self.screen, box.centerx - 120 + i * 60, box.y + 146 + math.sin(self.time * 4 + i) * 5, 17, bd["species"], bd["color"], happy=True, t=self.time, gear=bd.get("gear"), trim=bd.get("trim"))

        # HARD / NIGHTMARE toggle
        dh = pygame.Rect(box.x + 28, box.y + 194, 224, 46)
        dn = pygame.Rect(box.right - 252, box.y + 194, 224, 46)
        draw_card(self.screen, dh, (24, 72, 76) if not nm else CARD_BG, MINT if not nm else CARD_BORDER, radius=12, bw=2 if not nm else 1)
        self.text(self.screen, self.f_bold, "HARD MODE", WHITE, dh.center, center=True)
        self.reg_btn(dh, lambda: self._set_diff("hard"))

        draw_card(self.screen, dn, (96, 22, 46) if nm else CARD_BG, CRIMSON if nm else CARD_BORDER, radius=12, bw=2 if nm else 1)
        self.text(self.screen, self.f_bold, "NIGHTMARE (2x $)", WHITE, dn.center, center=True)
        self.reg_btn(dn, lambda: self._set_diff("nightmare"))

        # Main PLAY button
        cur = min(self.cur_unlocked(), len(RESCUE_LEVELS))
        bp = pygame.Rect(box.x + 28, box.y + 258, box.w - 56, 62)
        draw_card(self.screen, bp, (96, 20, 42) if nm else (24, 86, 82), CRIMSON if nm else MINT, radius=16, bw=2)
        self.text(self.screen, self.f_title, f"PLAY LEVEL {cur} / {len(RESCUE_LEVELS)}", WHITE, bp.center, center=True)
        self.reg_btn(bp, lambda: self.load_story_level(cur - 1))

        # 4 Clean Mode Buttons (2x2)
        grid = [
            ("100 LEVELS", (34, 44, 82), MINT, lambda: self._open_modal("levels")),
            ("20 BOSSES",  (82, 20, 48), PINK, lambda: self._open_modal("bosses")),
            ("BONUS x2",   (20, 74, 58), GOLD, lambda: self._open_modal("bonus")),
            ("SKINS & SHOP", (64, 40, 76), VIOLET, lambda: self._open_modal("skins")),
        ]
        for i, (lbl, bg, fg, cb) in enumerate(grid):
            r = pygame.Rect(box.x + 28 + (i % 2) * 240, box.y + 336 + (i // 2) * 62, 224, 50)
            draw_card(self.screen, r, bg, fg, radius=14, bw=2)
            self.text(self.screen, self.f_bold, lbl, WHITE, r.center, center=True)
            self.reg_btn(r, cb)

        self.text(self.screen, self.f_tiny, "Aim & Click to Shoot  |  Move Mouse to Supercharge & Catch Coins", MUTED, (box.centerx, box.bottom - 26), center=True)

    def _modal_levels(self):
        box = pygame.Rect(18, 42, WIN_W - 36, WIN_H - 84)
        nm = self.is_nm()
        accent = CRIMSON if nm else WORLD_THEMES[clamp(self.map_world - 1, 0, len(WORLD_THEMES) - 1)]["accent"]
        draw_card(self.screen, box, (26, 12, 24) if nm else (18, 22, 46), accent, radius=20, bw=2)
        sdict = self.cur_stars()
        self.text(self.screen, self.f_h2, f"{'NIGHTMARE' if nm else 'HARD'} 100 LVLS ({sum(sdict.values())}/300*)", accent, (box.x + 18, box.y + 18))

        sw = pygame.Rect(box.right - 114, box.y + 12, 98, 28)
        draw_card(self.screen, sw, (96, 20, 44) if nm else (24, 64, 74), accent, radius=8)
        self.text(self.screen, self.f_tiny, "NIGHTMARE" if nm else "HARD", WHITE, sw.center, center=True)
        self.reg_btn(sw, lambda: self._set_diff("hard" if nm else "nightmare"))

        # Clean 10-World Stepper (< PREV | W1: NEON LABS (1-10) | NEXT >)
        wt = WORLD_THEMES[clamp(self.map_world - 1, 0, len(WORLD_THEMES) - 1)]
        b_prev = pygame.Rect(box.x + 16, box.y + 50, 82, 32)
        draw_card(self.screen, b_prev, CARD_BG, accent if self.map_world > 1 else CARD_BORDER, radius=9)
        self.text(self.screen, self.f_small, "< PREV", WHITE if self.map_world > 1 else MUTED, b_prev.center, center=True)
        self.reg_btn(b_prev, lambda: setattr(self, "map_world", max(1, self.map_world - 1)), enabled=self.map_world > 1)

        mid_r = pygame.Rect(box.x + 106, box.y + 50, box.w - 212, 32)
        draw_card(self.screen, mid_r, (32, 36, 70), accent, radius=9)
        self.text(self.screen, self.f_small, f"{wt['name']}  ({(self.map_world-1)*10+1}-{self.map_world*10})", WHITE, mid_r.center, center=True)

        b_next = pygame.Rect(box.right - 98, box.y + 50, 82, 32)
        draw_card(self.screen, b_next, CARD_BG, accent if self.map_world < len(WORLD_THEMES) else CARD_BORDER, radius=9)
        self.text(self.screen, self.f_small, "NEXT >", WHITE if self.map_world < len(WORLD_THEMES) else MUTED, b_next.center, center=True)
        self.reg_btn(b_next, lambda: setattr(self, "map_world", min(len(WORLD_THEMES), self.map_world + 1)), enabled=self.map_world < len(WORLD_THEMES))

        start = (self.map_world - 1) * 10
        cap = self.cur_unlocked()
        for off in range(10):
            lvl = RESCUE_LEVELS[start + off]
            r = pygame.Rect(box.x + 16 + (off % 2) * 260, box.y + 94 + (off // 2) * 104, 252, 94)
            ok = lvl["id"] <= cap
            st = sdict.get(str(lvl["id"]), 0)
            boss = lvl.get("is_boss", False)
            twin = lvl.get("is_twin", False)
            bg = (58, 18, 42) if (boss and ok) else ((20, 56, 52) if (twin and ok) else (CARD_BG if ok else (14, 16, 30)))
            bdr = PINK if (boss and ok) else (GOLD if (twin and ok) else (accent if ok else (38, 42, 66)))
            draw_card(self.screen, r, bg, bdr, radius=12, bw=2 if (boss or twin) else 1)
            if ok:
                bd = lvl["buddy"]
                if twin and lvl.get("buddy2"):
                    bd2 = lvl["buddy2"]
                    draw_buddy(self.screen, r.x + 22, r.centery - 10, 11, bd["species"], bd["color"], happy=(st > 0), t=self.time, gear=bd.get("gear"), trim=bd.get("trim"))
                    draw_buddy(self.screen, r.x + 36, r.centery + 12, 11, bd2["species"], bd2["color"], happy=(st > 0), t=self.time, gear=bd2.get("gear"), trim=bd2.get("trim"))
                else:
                    draw_buddy(self.screen, r.x + 28, r.centery, 15, bd["species"], bd["color"], happy=(st > 0), t=self.time, gear=bd.get("gear"), trim=bd.get("trim"))
                title_txt = f"#{lvl['id']} BOSS!" if boss else (f"#{lvl['id']} BONUS x2!" if twin else f"#{lvl['id']} {lvl['title'][:13]}")
                self.text(self.screen, self.f_bold, title_txt, PINK if boss else (GOLD if twin else WHITE), (r.x + 56, r.y + 14))
                sub_txt = f"{lvl['max_turns']}T | Save 2 (+${lvl.get('bonus_coins', 100)})" if twin else f"{lvl['max_turns']} Turns | Save {bd['name']}"
                self.text(self.screen, self.f_tiny, sub_txt, MINT if twin else MUTED, (r.x + 56, r.y + 40))
                self.text(self.screen, self.f_bold, "*" * st + "." * (3 - st), GOLD, (r.x + 56, r.y + 64))
            else:
                tag = " (BOSS)" if boss else (" (BONUS x2)" if twin else "")
                self.text(self.screen, self.f_bold, f"LOCKED #{lvl['id']}{tag}", MUTED, r.center, center=True)
            self.reg_btn(r, lambda i=start + off: self.load_story_level(i), enabled=ok)

        cl = pygame.Rect(box.centerx - 80, box.bottom - 48, 160, 36)
        draw_card(self.screen, cl, (30, 78, 86), MINT, radius=11)
        self.text(self.screen, self.f_bold, "CLOSE", WHITE, cl.center, center=True)
        self.reg_btn(cl, lambda: self._open_modal(None))

    def _modal_bosses(self):
        box = pygame.Rect(18, 42, WIN_W - 36, WIN_H - 84)
        draw_card(self.screen, box, (26, 14, 38), PINK, radius=20, bw=2)
        slain = self.save.get("defeated_bosses", [])
        self.text(self.screen, self.f_h2, f"20 BOSS LEVELS ({len(slain)}/20)", WHITE, (box.x + 18, box.y + 18))

        # Page 1 (1-10) / Page 2 (11-20)
        for pg, lbl in ((0, "BOSS 1-10"), (1, "BOSS 11-20")):
            pr = pygame.Rect(box.right - 224 + pg * 108, box.y + 12, 102, 28)
            act = (self.boss_page == pg)
            draw_card(self.screen, pr, (74, 22, 54) if act else CARD_BG, PINK if act else CARD_BORDER, radius=8, bw=2 if act else 1)
            self.text(self.screen, self.f_tiny, lbl, WHITE if act else MUTED, pr.center, center=True)
            self.reg_btn(pr, lambda p=pg: setattr(self, "boss_page", p))

        subset = BOSS_LEVEL_IDS[self.boss_page * 10:(self.boss_page + 1) * 10]
        for i, bid in enumerate(subset):
            lvl = RESCUE_LEVELS[bid - 1]
            r = pygame.Rect(box.x + 16 + (i % 2) * 260, box.y + 64 + (i // 2) * 112, 252, 100)
            done = bid in slain
            draw_card(self.screen, r, (44, 20, 48) if done else CARD_BG, GOLD if done else PINK, radius=13, bw=2)
            self.text(self.screen, self.f_bold, f"#{self.boss_page*10+i+1} {lvl['boss_name'][:15]}", GOLD if done else WHITE, (r.x + 14, r.y + 16))
            self.text(self.screen, self.f_tiny, f"L{bid} | HP {lvl['boss_hp']:,} | {lvl['max_turns']}T", MUTED, (r.x + 14, r.y + 44))
            self.text(self.screen, self.f_small, "SLAIN!" if done else "FIGHT ->", GOLD if done else MINT, (r.x + 14, r.y + 70))
            self.reg_btn(r, lambda lid=bid: self.load_story_level(lid - 1, as_boss_arena=True))
        cl = pygame.Rect(box.centerx - 80, box.bottom - 48, 160, 36)
        draw_card(self.screen, cl, (30, 78, 86), MINT, radius=11)
        self.text(self.screen, self.f_bold, "CLOSE", WHITE, cl.center, center=True)
        self.reg_btn(cl, lambda: self._open_modal(None))

    def _modal_bonus(self):
        box = pygame.Rect(18, 60, WIN_W - 36, WIN_H - 120)
        draw_card(self.screen, box, (16, 28, 44), GOLD, radius=20, bw=2)
        bs = self.save.get("bonus_stars", {})
        self.text(self.screen, self.f_title, "BONUS LEVELS (SAVE 2!)", GOLD, (box.x + 18, box.y + 18))
        for i, cfg in enumerate(BONUS_LEVELS):
            r = pygame.Rect(box.x + 16 + (i % 2) * 260, box.y + 66 + (i // 2) * 168, 252, 154)
            st = bs.get(str(cfg["id"]), 0)
            draw_card(self.screen, r, CARD_BG, GOLD if st > 0 else MINT, radius=14, bw=2)
            b1, b2 = cfg["buddies"]
            draw_buddy(self.screen, r.centerx - 32, r.y + 40, 16, b1["species"], b1["color"], happy=(st > 0), t=self.time, gear=b1.get("gear"), trim=b1.get("trim"))
            draw_buddy(self.screen, r.centerx + 32, r.y + 40, 16, b2["species"], b2["color"], happy=(st > 0), t=self.time, gear=b2.get("gear"), trim=b2.get("trim"))
            self.text(self.screen, self.f_bold, f"#{cfg['id']} {cfg['title']}", WHITE, (r.centerx, r.y + 78), center=True)
            self.text(self.screen, self.f_tiny, f"{cfg['max_turns']} Turns | +{cfg['bonus_coins'] * (2 if self.is_nm() else 1)} Coins", GOLD, (r.centerx, r.y + 102), center=True)
            self.text(self.screen, self.f_bold, "*" * st + "." * (3 - st), GOLD, (r.centerx, r.y + 128), center=True)
            self.reg_btn(r, lambda idx=i: self.load_bonus_level(idx))
        cl = pygame.Rect(box.centerx - 80, box.bottom - 48, 160, 36)
        draw_card(self.screen, cl, (30, 78, 86), MINT, radius=11)
        self.text(self.screen, self.f_bold, "CLOSE", WHITE, cl.center, center=True)
        self.reg_btn(cl, lambda: self._open_modal(None))

    def _modal_skins(self):
        box = pygame.Rect(18, 42, WIN_W - 36, WIN_H - 84)
        uc = rainbow_color(self.time * 6.0)
        b_col = uc if self.skin_tab == "ultra" else GOLD
        draw_card(self.screen, box, (18, 20, 48), b_col, radius=20, bw=2)
        self.text(self.screen, self.f_title, f"SKINS ({len(BALL_SKINS)})", WHITE, (box.x + 18, box.y + 16))
        self.text(self.screen, self.f_h2, f"${self.save['coins']:,} COINS", GOLD, (box.right - 18, box.y + 20), right=True)

        tabs = [
            ("ball",   "BALLS",  MINT,   "BALL"),
            ("epic",   "EPIC",   SKY,    "EPIC"),
            ("mythic", "MYTHIC", PINK,   "MYTHIC"),
            ("legend", "LEGEND", GOLD,   "LEGEND"),
            ("ultra",  "ULTRA!", uc,     "ULTRA"),
        ]
        if self.skin_tab not in ("ball", "epic", "mythic", "legend", "ultra"):
            self.skin_tab = "ball"
        for idx, (tid, lbl, col, _) in enumerate(tabs):
            tr = pygame.Rect(box.x + 14 + idx * 104, box.y + 52, 98, 32)
            act = (self.skin_tab == tid)
            tbg = (48, 24, 72) if (act and tid == "ultra") else ((40, 36, 78) if act else CARD_BG)
            draw_card(self.screen, tr, tbg, col if act else CARD_BORDER, radius=9, bw=2 if act else 1)
            self.text(self.screen, self.f_tiny, lbl, col if act else MUTED, tr.center, center=True)
            self.reg_btn(tr, lambda t=tid: setattr(self, "skin_tab", t))

        tier_map = {"ball": "BALL", "epic": "EPIC", "legend": "LEGEND", "mythic": "MYTHIC", "ultra": "ULTRA"}
        subset = [s for s in BALL_SKINS if s.get("tier", "BALL") == tier_map[self.skin_tab]]

        if self.skin_tab == "ball":
            for i, sk in enumerate(subset):
                r = pygame.Rect(box.x + 16 + (i % 3) * 173, box.y + 96 + (i // 3) * 132, 166, 122)
                owned = sk["id"] in self.save["owned_skins"]
                eq = self.save["equipped_skin"] == sk["id"]
                draw_card(self.screen, r, (24, 60, 64) if eq else CARD_BG, MINT if eq else (GOLD if owned else CARD_BORDER), radius=12, bw=2 if eq else 1)
                draw_skinned_ball(self.screen, r.centerx, r.y + 38, 18, sk, self.time)
                self.text(self.screen, self.f_small, sk["name"], WHITE, (r.centerx, r.y + 76), center=True)
                self.text(self.screen, self.f_tiny, "EQUIPPED" if eq else ("EQUIP" if owned else f"${sk['cost']:,}"), MINT if eq else GOLD, (r.centerx, r.y + 100), center=True)
                self.reg_btn(r, lambda s=sk: self._click_skin(s))
        elif self.skin_tab in ("epic", "legend", "mythic"):
            t_col = SKY if self.skin_tab == "epic" else (GOLD if self.skin_tab == "legend" else PINK)
            t_bg = (22, 28, 56) if self.skin_tab == "epic" else ((48, 32, 16) if self.skin_tab == "legend" else (44, 18, 52))
            t_lbl = "EPIC" if self.skin_tab == "epic" else ("* LEGENDARY *" if self.skin_tab == "legend" else "MYTHIC")
            for i, sk in enumerate(subset):
                r = pygame.Rect(box.x + 16 + (i % 2) * 260, box.y + 96 + (i // 2) * 132, 252, 122)
                owned = sk["id"] in self.save["owned_skins"]
                eq = self.save["equipped_skin"] == sk["id"]
                pulse_bdr = (255, int(195 + 55 * math.sin(self.time * 5 + i)), 60) if self.skin_tab == "legend" else t_col
                draw_card(self.screen, r, (24, 60, 64) if eq else t_bg, MINT if eq else (GOLD if owned else pulse_bdr), radius=13, bw=3 if self.skin_tab == "legend" else 2)
                if self.skin_tab == "legend":
                    for k in range(3):
                        sx = r.x + 18 + int((r.w - 36) * ((k * 0.37 + self.time * 0.12 + i * 0.17) % 1.0))
                        sy = r.y + 14 + (k * 37) % (r.h - 28)
                        pygame.draw.circle(self.screen, GOLD, (sx, sy), 2)
                draw_skinned_ball(self.screen, r.x + 44, r.centery, 23 if self.skin_tab == "legend" else 21, sk, self.time)
                self.text(self.screen, self.f_tiny, t_lbl, pulse_bdr, (r.x + 88, r.y + 16))
                self.text(self.screen, self.f_bold, sk["name"], WHITE, (r.x + 88, r.y + 42))
                self.text(self.screen, self.f_small, "EQUIPPED" if eq else ("EQUIP" if owned else f"${sk['cost']:,}"), MINT if eq else GOLD, (r.x + 88, r.y + 76))
                self.reg_btn(r, lambda s=sk: self._click_skin(s))
        else:
            # INSANE ULTRA LEGENDARY GOD-TIER SHOWCASE (2 PAGES OF 6 = 12 ULTRA SKINS!)
            for pg, plbl in ((0, "ULTRA 1-6"), (1, "ULTRA 7-12 (GOD TIER)")):
                pr = pygame.Rect(box.x + 16 + pg * 260, box.y + 90, 252, 26)
                act = (self.ultra_page == pg)
                pbdr = rainbow_color(self.time * 7.0 + pg * 2.0) if act else CARD_BORDER
                draw_card(self.screen, pr, (46, 16, 68) if act else CARD_BG, pbdr, radius=8, bw=2 if act else 1)
                self.text(self.screen, self.f_tiny, plbl, WHITE if act else MUTED, pr.center, center=True)
                self.reg_btn(pr, lambda p=pg: setattr(self, "ultra_page", p))

            page_sub = subset[self.ultra_page * 6:(self.ultra_page + 1) * 6]
            is_god = (self.ultra_page == 1)
            for i, sk in enumerate(page_sub):
                r = pygame.Rect(box.x + 16 + (i % 2) * 260, box.y + 124 + (i // 2) * 160, 252, 148)
                owned = sk["id"] in self.save["owned_skins"]
                eq = self.save["equipped_skin"] == sk["id"]
                bdr1 = MINT if eq else rainbow_color(self.time * 7.5 + i * 0.9)
                bdr2 = GOLD if is_god else rainbow_color(self.time * 7.0 + i * 0.9 + 2.5)
                draw_card(self.screen, r, (24, 60, 64) if eq else ((34, 12, 54) if is_god else (26, 10, 44)), bdr1, radius=16, bw=3)
                pygame.draw.rect(self.screen, bdr2, r.inflate(-6, -6), width=2 if is_god else 1, border_radius=13)
                if is_god:
                    # Spinning golden divinity starburst backdrop inside God-Tier Ultra cards!
                    for k in range(8):
                        a = self.time * 1.4 + k * (math.tau / 8.0)
                        pygame.draw.line(self.screen, (68, 34, 96), (r.centerx, r.y + 54), (int(r.centerx + math.cos(a) * 56), int(r.y + 54 + math.sin(a) * 38)), 2)
                for k in range(6 if is_god else 5):
                    sx = r.x + 16 + int((r.w - 32) * ((k * 0.23 + self.time * 0.16 + i * 0.19) % 1.0))
                    sy = r.y + 14 + (k * 29 + i * 17) % (r.h - 28)
                    pygame.draw.circle(self.screen, GOLD if (is_god and k % 2 == 0) else rainbow_color(self.time * 9.0 + k), (sx, sy), 2)
                draw_skinned_ball(self.screen, r.centerx, r.y + (54 if is_god else 48), 23 if is_god else 24, sk, self.time)
                self.text(self.screen, self.f_tiny, "** GOD TIER ULTRA **" if is_god else "* ULTRA LEGENDARY *", GOLD if is_god else bdr1, (r.centerx, r.y + 95), center=True)
                self.text(self.screen, self.f_bold, sk["name"], WHITE, (r.centerx, r.y + 112), center=True)
                self.text(self.screen, self.f_small, "EQUIPPED" if eq else ("EQUIP" if owned else f"${sk['cost']:,}"), MINT if eq else GOLD, (r.centerx, r.y + 131), center=True)
                self.reg_btn(r, lambda s=sk: self._click_skin(s))

        cl = pygame.Rect(box.centerx - 80, box.bottom - 48, 160, 36)
        draw_card(self.screen, cl, (30, 78, 86), MINT, radius=11)
        self.text(self.screen, self.f_bold, "DONE", WHITE, cl.center, center=True)
        self.reg_btn(cl, lambda: self._open_modal(None))

    def _modal_shop(self):
        box = pygame.Rect(18, 60, WIN_W - 36, WIN_H - 120)
        draw_card(self.screen, box, (20, 18, 46), GOLD, radius=20, bw=2)
        self.text(self.screen, self.f_title, "POWER-UP SHOP", WHITE, (box.x + 18, box.y + 18))
        self.text(self.screen, self.f_h2, f"${self.save['coins']} COINS", GOLD, (box.right - 18, box.y + 22), right=True)
        inv = self.save.setdefault("powerups", {})
        items = [it for it in SHOP_POWERUPS if it["id"] != "energy_fill"]
        can_use_now = self.phase in ("aim", "firing")
        for i, it in enumerate(items):
            r = pygame.Rect(box.x + 18, box.y + 68 + i * 102, box.w - 36, 92)
            owned = inv.get(it["id"], 0)
            c = it["color"]
            draw_card(self.screen, r, (50, 20, 44) if it["op"] else CARD_BG, c, radius=14, bw=2 if it["op"] else 1)
            self.text(self.screen, self.f_bold, f"{'[OP] ' if it['op'] else ''}{it['name']}", c if it["op"] else WHITE, (r.x + 14, r.y + 12))
            self.text(self.screen, self.f_tiny, it["desc"], MUTED, (r.x + 14, r.y + 36))
            self.text(self.screen, self.f_small, f"OWNED: {owned}", MINT if owned > 0 else MUTED, (r.x + 14, r.y + 60))

            br = pygame.Rect(r.right - 224, r.y + 26, 102, 40)
            can_buy = self.save["coins"] >= it["cost"]
            draw_card(self.screen, br, (74, 52, 18) if can_buy else (22, 24, 40), GOLD if can_buy else CARD_BORDER, radius=10)
            self.text(self.screen, self.f_small, f"BUY ${it['cost']}", GOLD if can_buy else MUTED, br.center, center=True)
            self.reg_btn(br, lambda item=it: self.buy_item(item), enabled=can_buy)

            ur = pygame.Rect(r.right - 112, r.y + 26, 98, 40)
            can_use = owned > 0 and can_use_now
            draw_card(self.screen, ur, (24, 86, 76) if can_use else (20, 22, 38), MINT if can_use else CARD_BORDER, radius=10, bw=2 if can_use else 1)
            self.text(self.screen, self.f_bold, "USE!" if can_use else "NONE", WHITE if can_use else MUTED, ur.center, center=True)
            self.reg_btn(ur, lambda iid=it["id"]: self.use_item(iid), enabled=can_use)

        cl = pygame.Rect(box.centerx - 80, box.bottom - 48, 160, 36)
        draw_card(self.screen, cl, (30, 78, 86), MINT, radius=11)
        self.text(self.screen, self.f_bold, "CLOSE", WHITE, cl.center, center=True)
        self.reg_btn(cl, lambda: self._open_modal(None))

    def _modal_win(self):
        box = pygame.Rect(65, 190, WIN_W - 130, 380)
        draw_card(self.screen, box, (20, 26, 56), MINT, radius=22, bw=2)
        info = self.win_info
        b1, b2 = info["buddy"], info.get("buddy2")
        if b2:
            draw_buddy(self.screen, box.centerx - 42, box.y + 62, 24, b1["species"], b1["color"], happy=True, t=self.time, gear=b1.get("gear"), trim=b1.get("trim"))
            draw_buddy(self.screen, box.centerx + 42, box.y + 62, 24, b2["species"], b2["color"], happy=True, t=self.time, gear=b2.get("gear"), trim=b2.get("trim"))
            self.text(self.screen, self.f_title, "BOTH RESCUED!", GOLD, (box.centerx, box.y + 124), center=True)
        else:
            draw_buddy(self.screen, box.centerx, box.y + 62, 26, b1["species"], b1["color"], happy=True, t=self.time, gear=b1.get("gear"), trim=b1.get("trim"))
            self.text(self.screen, self.f_title, f"{b1['name'].upper()} SAVED!", MINT, (box.centerx, box.y + 124), center=True)
        self.text(self.screen, self.f_hero, "*" * info["stars"] + "." * (3 - info["stars"]), GOLD, (box.centerx, box.y + 174), center=True)
        self.text(self.screen, self.f_bold, f"TRIES: {info['used']}/{info['max_turns']}   |   +${info['coins']} COINS", WHITE, (box.centerx, box.y + 228), center=True)

        b_rep = pygame.Rect(box.x + 26, box.bottom - 76, 188, 48)
        draw_card(self.screen, b_rep, CARD_BG, CARD_BORDER, radius=13)
        self.text(self.screen, self.f_bold, "REPLAY", WHITE, b_rep.center, center=True)
        self.reg_btn(b_rep, self._retry)

        b_nxt = pygame.Rect(box.right - 214, box.bottom - 76, 188, 48)
        draw_card(self.screen, b_nxt, (26, 90, 84), MINT, radius=13, bw=2)
        self.text(self.screen, self.f_bold, "NEXT ->" if info["has_next"] else "HOME", WHITE, b_nxt.center, center=True)
        self.reg_btn(b_nxt, self._next_level)

    def _modal_lose(self):
        box = pygame.Rect(65, 230, WIN_W - 130, 290)
        draw_card(self.screen, box, (34, 16, 40), PINK, radius=22, bw=2)
        self.text(self.screen, self.f_title, self.lose_info.get("title", "TRY AGAIN!"), PINK, (box.centerx, box.y + 62), center=True)
        self.text(self.screen, self.f_bold, self.lose_info.get("sub", ""), MUTED, (box.centerx, box.y + 120), center=True)
        bh = pygame.Rect(box.x + 26, box.bottom - 74, 188, 46)
        draw_card(self.screen, bh, CARD_BG, CARD_BORDER, radius=13)
        self.text(self.screen, self.f_bold, "HOME", WHITE, bh.center, center=True)
        self.reg_btn(bh, self._go_home)
        br = pygame.Rect(box.right - 214, box.bottom - 74, 188, 46)
        draw_card(self.screen, br, (92, 24, 58), PINK, radius=13, bw=2)
        self.text(self.screen, self.f_bold, "TRY AGAIN", WHITE, br.center, center=True)
        self.reg_btn(br, self._retry)

    # ---------------- CALLBACKS & INPUT ----------------
    def _open_modal(self, m):
        self.modal = m

    def _go_home(self):
        self.modal = None; self.balls_to_fire = 0; self.balls.clear(); self.phase = "home"

    def _set_diff(self, d):
        self.save["difficulty"] = d
        persist_save(self.save)
        self.sound.play("pickup")

    def _toggle_speed(self):
        self.speed_mult = 2 if self.speed_mult == 1 else (3 if self.speed_mult == 2 else 1)

    def _cycle_volume(self):
        steps = [1.0, 0.5, 0.2, 0.0]
        cur = round(self.sound.volume, 1)
        nxt = steps[(steps.index(cur) + 1) % len(steps)] if cur in steps else 0.5
        self.sound.set_volume(nxt)
        self.save["volume"] = nxt
        persist_save(self.save)
        if nxt > 0:
            self.sound.play("pickup")

    def _retry(self):
        if self.mode == "bonus":
            self.load_bonus_level(self.bonus_idx)
        else:
            self.load_story_level(self.level_idx, as_boss_arena=(self.mode == "boss"))

    def _next_level(self):
        if self.mode == "bonus" and self.bonus_idx + 1 < len(BONUS_LEVELS):
            self.load_bonus_level(self.bonus_idx + 1)
        elif self.mode != "bonus" and self.level_idx + 1 < len(RESCUE_LEVELS):
            self.load_story_level(self.level_idx + 1)
        else:
            self._go_home()

    def _click_skin(self, sk):
        if sk["id"] in self.save["owned_skins"]:
            self.save["equipped_skin"] = sk["id"]; persist_save(self.save); self.sound.play("pickup")
        elif self.save["coins"] >= sk["cost"]:
            self.save["coins"] -= sk["cost"]; self.save["owned_skins"].append(sk["id"]); self.save["equipped_skin"] = sk["id"]
            persist_save(self.save); self.sound.play("win")
        else:
            self.sound.play("armor")

    def update_aim(self, mx, my):
        bx, by = mx - BOARD_X, my - BOARD_Y
        dx, dy = bx - self.launch_x, by - LAUNCH_Y
        ang = math.atan2(dy, dx)
        self.aim_angle = (-math.pi + 0.2 if dx < 0 else -0.2) if dy > -12 else clamp(ang, -math.pi + 0.2, -0.2)

    def _update_viewport(self):
        dw, dh = self.display.get_size()
        scale = min(dw / float(WIN_W), dh / float(WIN_H))
        sw, sh = max(1, int(WIN_W * scale)), max(1, int(WIN_H * scale))
        self._vp_rect = pygame.Rect((dw - sw) // 2, (dh - sh) // 2, sw, sh)

    def _to_virtual(self, px, py):
        vp = self._vp_rect
        vx = (px - vp.x) * WIN_W / max(1, vp.w)
        vy = (py - vp.y) * WIN_H / max(1, vp.h)
        return (int(clamp(vx, 0, WIN_W)), int(clamp(vy, 0, WIN_H)))

    def _finger_to_virtual(self, fx, fy):
        dw, dh = self.display.get_size()
        return self._to_virtual(fx * dw, fy * dh)

    def _pointer_down(self, mx, my):
        self.update_aim(mx, my)
        hit = False
        for rect, cb, en in reversed(self.buttons):
            if rect.collidepoint(mx, my):
                if en:
                    cb()
                hit = True; break
        if not hit and self.modal is None and self.phase == "aim":
            bx, by = mx - BOARD_X, my - BOARD_Y
            if 0 <= bx <= BOARD_W and 0 <= by <= BOARD_H:
                self.dragging = True

    def _pointer_up(self):
        if self.dragging and self.phase == "aim" and self.modal is None:
            self.dragging = False; self.launch()
        else:
            self.dragging = False

    def handle_events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return False
            elif ev.type == pygame.VIDEORESIZE:
                if not IS_ANDROID:
                    self.display = pygame.display.set_mode((max(290, ev.w), max(388, ev.h)), pygame.RESIZABLE)
                self._update_viewport()
            elif ev.type == pygame.FINGERDOWN:
                self.active_finger = ev.finger_id
                self._pointer_down(*self._finger_to_virtual(ev.x, ev.y))
            elif ev.type == pygame.FINGERMOTION:
                if self.active_finger is None or ev.finger_id == self.active_finger:
                    self.update_aim(*self._finger_to_virtual(ev.x, ev.y))
            elif ev.type == pygame.FINGERUP:
                if self.active_finger is None or ev.finger_id == self.active_finger:
                    self.active_finger = None
                    self._pointer_up()
            elif ev.type == pygame.MOUSEMOTION:
                if not getattr(ev, "touch", False):
                    self.update_aim(*self._to_virtual(*ev.pos))
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if not getattr(ev, "touch", False):
                    self._pointer_down(*self._to_virtual(*ev.pos))
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                if not getattr(ev, "touch", False):
                    self._pointer_up()
            elif ev.type == pygame.KEYDOWN:
                ac_back = getattr(pygame, "K_AC_BACK", None)
                if ev.key == pygame.K_ESCAPE or (ac_back is not None and ev.key == ac_back):
                    if self.modal is not None:
                        self.modal = None
                    elif self.phase != "home":
                        self._go_home()
                elif ev.key == pygame.K_SPACE:
                    self.recall()
                elif ev.key == pygame.K_f:
                    self._toggle_speed()
                elif ev.key == pygame.K_m:
                    self._cycle_volume()
        return True

    def render(self):
        self.buttons.clear()
        self.screen.fill(BG_DARK)
        self.render_top_and_bottom()
        self.render_board()
        self.render_overlays()
        dw, dh = self.display.get_size()
        if (dw, dh) == (WIN_W, WIN_H):
            self.display.blit(self.screen, (0, 0))
        else:
            self.display.fill(BG_DARK)
            vp = self._vp_rect
            scaled = pygame.transform.smoothscale(self.screen, (vp.w, vp.h))
            self.display.blit(scaled, vp.topleft)
        pygame.display.flip()

    async def run_async(self):
        import asyncio
        while self.handle_events():
            dt = min(0.04, self.clock.tick(60) / 1000.0)
            self.update(dt)
            self.render()
            await asyncio.sleep(0)
        pygame.quit()

    def run(self):
        while self.handle_events():
            dt = min(0.04, self.clock.tick(60) / 1000.0)
            self.update(dt)
            self.render()
        pygame.quit()


if __name__ == "__main__":
    BounceRescueGame().run()
