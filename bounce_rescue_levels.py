"""
50 Rescue Missions across 5 Worlds + 10 Boss Fights + 10 Ball Skins
for BOUNCE RESCUE (Hardcore Edition)
"""

WORLD_THEMES = [
    {"id": 1,  "name": "W1: NEON LABS",      "accent": (46, 242, 201),  "bg": (12, 16, 36)},
    {"id": 2,  "name": "W2: LASER VAULT",    "accent": (255, 62, 157),  "bg": (22, 12, 34)},
    {"id": 3,  "name": "W3: GRAVITY ABYSS",  "accent": (168, 85, 247),  "bg": (16, 10, 38)},
    {"id": 4,  "name": "W4: MAGMA CORE",     "accent": (251, 146, 60),  "bg": (28, 13, 22)},
    {"id": 5,  "name": "W5: OMEGA CITADEL",  "accent": (255, 209, 84),  "bg": (14, 14, 28)},
    {"id": 6,  "name": "W6: FROST PALACE",   "accent": (56, 189, 248),  "bg": (10, 20, 38)},
    {"id": 7,  "name": "W7: CYBER JUNGLE",   "accent": (52, 211, 153),  "bg": (10, 24, 26)},
    {"id": 8,  "name": "W8: SOLAR FORGE",    "accent": (245, 158, 11),  "bg": (28, 18, 12)},
    {"id": 9,  "name": "W9: QUANTUM RIFT",   "accent": (192, 132, 252), "bg": (22, 10, 36)},
    {"id": 10, "name": "W10: INFINITY CROWN","accent": (255, 62, 157),  "bg": (18, 12, 30)},
]

BALL_SKINS = [
    # --- CLASSIC BALLS (12) ---
    {"id": "mint",           "name": "Neon Mint",         "style": "glow",           "cost": 0,     "color": (46, 242, 201),  "tier": "BALL"},
    {"id": "soccer",         "name": "Soccer Ball",       "style": "soccer",         "cost": 50,    "color": (245, 248, 255), "tier": "BALL"},
    {"id": "basketball",     "name": "Basketball",        "style": "basketball",     "cost": 70,    "color": (251, 130, 42),  "tier": "BALL"},
    {"id": "eightball",      "name": "Magic 8-Ball",      "style": "eightball",      "cost": 90,    "color": (30, 34, 48),    "tier": "BALL"},
    {"id": "smiley",         "name": "Cool Smiley",       "style": "smiley",         "cost": 110,   "color": (255, 215, 65),  "tier": "BALL"},
    {"id": "capsule",        "name": "Power Capsule",     "style": "capsule",        "cost": 140,   "color": (244, 63, 94),   "tier": "BALL"},
    {"id": "fireball",       "name": "Solar Flame",       "style": "fireball",       "cost": 170,   "color": (255, 115, 35),  "tier": "BALL"},
    {"id": "cybereye",       "name": "Cyber Eye",         "style": "cybereye",       "cost": 200,   "color": (56, 189, 248),  "tier": "BALL"},
    {"id": "emerald",        "name": "Dragon Gem",        "style": "gem",            "cost": 240,   "color": (52, 211, 153),  "tier": "BALL"},
    {"id": "saturn",         "name": "Saturn Ring",       "style": "saturn",         "cost": 280,   "color": (168, 85, 247),  "tier": "BALL"},
    {"id": "skull",          "name": "Neon Skull",        "style": "skull",          "cost": 340,   "color": (240, 244, 255), "tier": "BALL"},
    {"id": "chroma",         "name": "Chroma Star",       "style": "chroma",         "cost": 420,   "color": "rainbow",       "tier": "BALL"},
    # --- EPIC BALLS (8) ---
    {"id": "lightning",      "name": "Volt Core",         "style": "lightning",      "cost": 520,   "color": (56, 189, 248),  "tier": "EPIC"},
    {"id": "shuriken",       "name": "Cyber Shuriken",    "style": "shuriken",       "cost": 650,   "color": (255, 62, 157),  "tier": "EPIC"},
    {"id": "toxic",          "name": "Biohazard Orb",     "style": "toxic",          "cost": 740,   "color": (132, 255, 62),  "tier": "EPIC"},
    {"id": "mechabot",       "name": "Mecha Core",        "style": "mechabot",       "cost": 820,   "color": (56, 224, 255),  "tier": "EPIC"},
    {"id": "phoenix",        "name": "Phoenix Crest",     "style": "phoenix",        "cost": 940,   "color": (255, 110, 40),  "tier": "EPIC"},
    {"id": "vampire",        "name": "Blood Moon",        "style": "vampire",        "cost": 1020,  "color": (239, 35, 60),   "tier": "EPIC"},
    {"id": "samurai",        "name": "Ronin Blade",       "style": "samurai",        "cost": 1100,  "color": (244, 63, 94),   "tier": "EPIC"},
    {"id": "kraken",         "name": "Abyssal Eye",       "style": "kraken",         "cost": 1180,  "color": (20, 220, 190),  "tier": "EPIC"},
    # --- MYTHIC BALLS (8) ---
    {"id": "dragonking",     "name": "Dragon King",       "style": "dragonking",     "cost": 1300,  "color": (255, 209, 84),  "tier": "MYTHIC"},
    {"id": "infinity",       "name": "Galaxy Infinity",   "style": "infinity",       "cost": 1450,  "color": "rainbow",       "tier": "MYTHIC"},
    {"id": "supernova",      "name": "Supernova God",     "style": "supernova",      "cost": 1650,  "color": (255, 160, 45),  "tier": "MYTHIC"},
    {"id": "cyberdragon",    "name": "Cyber Leviathan",   "style": "cyberdragon",    "cost": 1850,  "color": (46, 242, 201),  "tier": "MYTHIC"},
    {"id": "celestial",      "name": "Celestial Eclipse", "style": "celestial",      "cost": 2050,  "color": (255, 215, 90),  "tier": "MYTHIC"},
    {"id": "voidemperor",    "name": "Void Emperor",      "style": "voidemperor",    "cost": 2300,  "color": (192, 90, 255),  "tier": "MYTHIC"},
    {"id": "omni",           "name": "OMNI PRISM",        "style": "omni",           "cost": 2550,  "color": "rainbow",       "tier": "MYTHIC"},
    {"id": "starforge",      "name": "Starforge Titan",   "style": "starforge",      "cost": 2800,  "color": (255, 205, 80),  "tier": "MYTHIC"},
    # --- LEGENDARY BALLS (8) ---
    {"id": "froststar",      "name": "Diamond Nova",      "style": "froststar",      "cost": 3100,  "color": (165, 243, 252), "tier": "LEGEND"},
    {"id": "blackhole",      "name": "Black Hole",        "style": "blackhole",      "cost": 3600,  "color": (168, 85, 247),  "tier": "LEGEND"},
    {"id": "prismcube",      "name": "Hyper Cube",        "style": "prismcube",      "cost": 4200,  "color": (46, 242, 201),  "tier": "LEGEND"},
    {"id": "crownking",      "name": "Royal Crown",       "style": "crownking",      "cost": 4800,  "color": (255, 215, 70),  "tier": "LEGEND"},
    {"id": "thundergod",     "name": "Thunder God",       "style": "thundergod",     "cost": 5400,  "color": (255, 228, 75),  "tier": "LEGEND"},
    {"id": "frostdragon",    "name": "Frost Wyrm",        "style": "frostdragon",    "cost": 6000,  "color": (125, 235, 255), "tier": "LEGEND"},
    {"id": "solarflare",     "name": "Solar Emperor",     "style": "solarflare",     "cost": 6600,  "color": (255, 165, 35),  "tier": "LEGEND"},
    {"id": "shadowreaper",   "name": "Shadow Reaper",     "style": "shadowreaper",   "cost": 7200,  "color": (244, 63, 94),   "tier": "LEGEND"},
    # --- ULTRA LEGENDARY GOD-TIER BALLS (12!!) ---
    {"id": "chronogod",      "name": "Chrono Overlord",   "style": "chronogod",      "cost": 8500,   "color": (56, 235, 255),  "tier": "ULTRA"},
    {"id": "hyperphoenix",   "name": "ULTRA PHOENIX",     "style": "hyperphoenix",   "cost": 11000,  "color": "rainbow",       "tier": "ULTRA"},
    {"id": "galaxyking",     "name": "COSMIC EMPEROR",    "style": "galaxyking",     "cost": 14000,  "color": (255, 215, 70),  "tier": "ULTRA"},
    {"id": "cyberomega",     "name": "OMEGA MECH GOD",    "style": "cyberomega",     "cost": 17500,  "color": (46, 242, 201),  "tier": "ULTRA"},
    {"id": "infinitydragon", "name": "INFINITY DRAGON",   "style": "infinitydragon", "cost": 21000,  "color": "rainbow",       "tier": "ULTRA"},
    {"id": "apexgod",        "name": "APEX ULTRA GOD",    "style": "apexgod",        "cost": 25000,  "color": "rainbow",       "tier": "ULTRA"},
    {"id": "voidreaper",     "name": "VOID REAPER GOD",   "style": "voidreaper",     "cost": 30000,  "color": (244, 63, 94),   "tier": "ULTRA"},
    {"id": "stormtitan",     "name": "ZEUS TITAN",        "style": "stormtitan",     "cost": 38000,  "color": (255, 230, 80),  "tier": "ULTRA"},
    {"id": "astralseraph",   "name": "ASTRAL SERAPH",     "style": "astralseraph",   "cost": 48000,  "color": "rainbow",       "tier": "ULTRA"},
    {"id": "cyberhydra",     "name": "CYBER HYDRA",       "style": "cyberhydra",     "cost": 60000,  "color": (46, 242, 201),  "tier": "ULTRA"},
    {"id": "supernovaking",  "name": "BIG BANG CORE",     "style": "supernovaking",  "cost": 78000,  "color": "rainbow",       "tier": "ULTRA"},
    {"id": "eternitygod",    "name": "ETERNITY EMPEROR",  "style": "eternitygod",    "cost": 100000, "color": "rainbow",       "tier": "ULTRA"},
]

PADDLE_SKINS = [
    {"id": "classic",  "name": "Neon Classic",   "cost": 0,    "c1": (255, 209, 84),  "c2": (46, 242, 201)},
    {"id": "saber",    "name": "Laser Saber",    "cost": 80,   "c1": (56, 189, 248),  "c2": (255, 255, 255)},
    {"id": "magma",    "name": "Magma Blade",    "cost": 130,  "c1": (251, 146, 60),  "c2": (239, 68, 68)},
    {"id": "goldbar",  "name": "24K Gold Bar",   "cost": 180,  "c1": (255, 224, 102), "c2": (217, 119, 6)},
    {"id": "cyber",    "name": "Cyber Pink",     "cost": 240,  "c1": (255, 62, 157),  "c2": (168, 85, 247)},
    {"id": "rainbow",  "name": "Chroma Bar",     "cost": 350,  "c1": "rainbow",       "c2": (255, 255, 255)},
    {"id": "railgun",  "name": "Volt Railgun",   "cost": 500,  "c1": (14, 165, 233),  "c2": (186, 230, 253), "tier": "EPIC"},
    {"id": "jade",     "name": "Dragon Jade",    "cost": 750,  "c1": (16, 185, 129),  "c2": (255, 209, 84),  "tier": "LEGEND"},
    {"id": "voidbar",  "name": "Void Rift Bar",  "cost": 1100, "c1": (18, 12, 34),    "c2": (255, 62, 157),  "tier": "MYTHIC"},
    {"id": "infbar",   "name": "Infinity Crown", "cost": 1600, "c1": "rainbow",       "c2": (255, 209, 84),  "tier": "MYTHIC"},
]

SHOP_POWERUPS = [
    {
        "id": "extra_balls", "name": "+8 EXTRA BALLS", "cost": 75, "op": False,
        "color": (46, 242, 201), "desc": "Adds +8 Balls for this level!",
    },
    {
        "id": "energy_fill", "name": "MAX ENERGY CELL", "cost": 90, "op": False,
        "color": (168, 85, 247), "desc": "Fills Hype Energy to 100% instantly!",
    },
    {
        "id": "push_weapon", "name": "+2 WEAPON TURNS", "cost": 110, "op": False,
        "color": (56, 189, 248), "desc": "Pushes weapon back +2 turns & freezes it!",
    },
    {
        "id": "laser_sweep", "name": "LASER STORM", "cost": 160, "op": False,
        "color": (129, 140, 248), "desc": "6 laser beams slice across the board!",
    },
    {
        "id": "nuke_meteor", "name": "NUCLEAR METEOR", "cost": 650, "op": True,
        "color": (251, 146, 60), "desc": "OP! 5 massive explosions blast EVERYTHING!",
    },
    {
        "id": "god_balls",   "name": "GOLDEN GOD BALLS", "cost": 950, "op": True,
        "color": (255, 209, 84), "desc": "ULTRA OP! 5x DMG piercing God Balls (7s)!",
    },
]


def calc_stars(shots_used, max_turns):
    """Strict speed-based stars: fast = 3, medium = 2, almost all tries = 1."""
    shots = max(1, shots_used)
    mt = max(2, max_turns)
    if mt == 2:
        return 3 if shots == 1 else (2 if shots == 2 else 1)
    three_max = max(1, int(mt * 0.40))
    two_max = min(mt - 1, max(three_max + 1, int(mt * 0.72)))
    if shots <= three_max:
        return 3
    if shots <= two_max:
        return 2
    return 1

# 132 COMPLETELY UNIQUE COOL RESCUE HEROES (Zero Repeats Across All 100 Levels + 6 Bonus Levels!)
_HERO_SPECIES = [
    "dragon", "mecha", "ninja", "wizard", "knight", "alien", "phoenix", "shark",
    "wolf", "owl", "samurai", "dino", "astro", "unicorn", "tiger", "octo",
    "griffin", "golem", "vamp", "kitsune", "cybercat", "king",
]

_HERO_GEARS = [
    "crown", "visor", "cape", "wings", "halo", "scarf",
    "horns", "aura", "bandana", "jetpack", "shades",
]

_HERO_PALETTES = [
    ((255, 92, 92),   (255, 215, 70)),   # Crimson / Gold
    ((56, 224, 255),  (255, 75, 165)),   # Cyber Cyan / Pink
    ((132, 255, 110), (56, 189, 248)),   # Neon Lime / Sky
    ((192, 110, 255), (255, 220, 90)),   # Royal Violet / Gold
    ((255, 155, 55),  (46, 242, 201)),   # Solar Orange / Mint
    ((255, 95, 185),  (165, 243, 252)),  # Hot Magenta / Ice
    ((46, 242, 201),  (255, 130, 60)),   # Plasma Mint / Flame
    ((255, 215, 75),  (168, 85, 247)),   # 24K Gold / Void
    ((110, 170, 255), (255, 235, 120)),  # Cobalt / Star
    ((245, 120, 150), (90, 255, 175)),   # Sakura / Emerald
    ((165, 243, 252), (244, 63, 94)),    # Frost / Ruby
    ((250, 200, 130), (56, 189, 248)),   # Sand Gold / Electric
    ((120, 255, 215), (255, 75, 130)),   # Aqua / Laser
]

_HERO_NAMES = [
    # 1..22
    "Draco", "Vex", "Kage", "Merlin", "Aegis", "Zorg", "Blaze", "Mako",
    "Fenrir", "Hoot", "Kenshin", "Rex", "Orion", "Celeste", "Rajah", "Kraken",
    "Talon", "Quartz", "Vlad", "Kitsune", "Neko", "Titan",
    # 23..44
    "Ignis", "Cypher", "Ryu", "Arcane", "Valor", "Xeno", "Ember", "Jaws",
    "Lobo", "Athena", "Musashi", "Raptor", "Cosmo", "Starla", "Shere", "Inky",
    "Zephyr", "Onyx", "Nyx", "Yuki", "Pixel", "Rexor",
    # 45..66
    "Pyro", "Volt", "Shinobi", "Zephyra", "Paladin", "Quasar", "Solaris", "Reef",
    "Fang", "Soren", "Ronin", "Spike", "Nova", "Lumina", "Saber", "Nautilus",
    "Aether", "Cobalt", "Dracul", "Inari", "Mochi", "Sovereign",
    # 67..88
    "Cinder", "Nexus", "Kuro", "Mystic", "Lancelot", "Nebula", "Flare", "Triton",
    "Timber", "Strix", "Shogun", "Chomp", "Astro", "Prism", "Bengal", "Abyss",
    "Gale", "Granite", "Count", "Foxy", "Kira", "Monarch",
    # 89..110
    "Smaug", "Axon", "Hayate", "Runa", "Bastion", "Vega", "Ash", "Riptide",
    "Shadow", "Noctis", "Takeda", "Bronto", "Comet", "Aura", "Stripes", "Tide",
    "Skye", "Obsidian", "Raven", "Sora", "Boba", "Emperor",
    # 111..132
    "Wyvern", "Echo", "Raiden", "Sorcer", "Galahad", "Pulsar", "Phoenix", "Fin",
    "Ghost", "Vesper", "Hattori", "Stomp", "Orbit", "glimmer", "Prowler", "Squid",
    "Falcon", "Crystal", "Fangor", "Kumi", "Zelda", "Infinity",
]
_HERO_NAMES = [n.capitalize() for n in _HERO_NAMES]


def _build_buddy_roster():
    roster = []
    for i, name in enumerate(_HERO_NAMES):
        sp = _HERO_SPECIES[i % len(_HERO_SPECIES)]
        # Coprime strides guarantee every hero has a unique (species, gear, palette) combo!
        gear = _HERO_GEARS[(i + (i // len(_HERO_SPECIES)) * 3) % len(_HERO_GEARS)]
        col, trim = _HERO_PALETTES[(i * 5 + (i // len(_HERO_SPECIES)) * 2) % len(_HERO_PALETTES)]
        roster.append({"name": name, "species": sp, "color": col, "trim": trim, "gear": gear})
    return roster


BUDDY_ROSTER = _build_buddy_roster()

# Layout legend:
# . empty    B normal    H heavy(2x)  A armored(50% dmg)  X titanium(25% dmg!)
# S shielded R regen     D EMP drain  L KEY LOCK          T TNT bomb
# / \ ramps  P portal(2) O bumper     - H-laser  | V-laser
# M prism    G gravity   + +2 balls   C buddy cage

# 16 Distinct Fortress Blueprints (non-boss) + 4 Boss Blueprints
BLUEPRINTS = [
    # 0: Crystal Lockup
    {
        "name": "Crystal Lockup", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "BBLBBLBB",
            "BB.CC.BB",
            "BB.CC.BB",
            "BBTTBBTT",
            "BB++++BB",
            "B.BBBB.B",
            "BB.BB.BB",
            "........",
        ],
    },
    # 1: Magma Lockbox
    {
        "name": "Magma Lockbox", "col": 3, "row": 0, "w": 2, "h": 2,
        "layout": [
            "BLBCCBLB",
            "BB.CC.BB",
            "BATTBBTA",
            "BBB++BBB",
            "BSBLBSBS",
            "BB.BB.BB",
            "B.BBBB.B",
            "........",
        ],
    },
    # 2: Portal Pinball
    {
        "name": "Portal Pinball", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "BBLBBLBB",
            "BA.CC.AB",
            "BA.CC.AB",
            "BB.TT.BB",
            "BB+LB+BB",
            "BBBBBBBB",
            "B.B..B.B",
            "........",
        ],
    },
    # 3: TNT Bastion
    {
        "name": "TNT Bastion", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "BLBTTBLB",
            "BABCCBAB",
            "BATCCTAB",
            "BBABBABB",
            "LBT++TBL",
            "BBSBBSBB",
            "BB.BB.BB",
            "........",
        ],
    },
    # 4: Laser Grid Heist
    {
        "name": "Laser Grid Heist", "col": 3, "row": 0, "w": 2, "h": 2,
        "layout": [
            "LBBCCBBL",
            "BB.CC.BB",
            "BSBTTBSB",
            "ABLBBLLA",
            "BSB++BSB",
            "BBBBBBBB",
            "B.B..B.B",
            "........",
        ],
    },
    # 5: Regen Cryo Vault
    {
        "name": "Regen Cryo Vault", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "RBLBBLBR",
            "BABCCBAB",
            "BRBCCBRB",
            "BBTBBTBB",
            "BLB++BLB",
            "BB.BB.BB",
            "B.BBBB.B",
            "........",
        ],
    },
    # 6: Sealed Portal Lab
    {
        "name": "Sealed Portal Lab", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "LBBBLBBL",
            "AAACCAAA",
            "ABBCCBBA",
            "BB.TT.BB",
            "SBB++BBS",
            "BBLBBLBB",
            "BB.BB.BB",
            "........",
        ],
    },
    # 7: Gravity Slingshot
    {
        "name": "Gravity Slingshot", "col": 3, "row": 0, "w": 2, "h": 2,
        "layout": [
            "LBBCCBBL",
            "BB.CC.BB",
            "BXBTTBXB",
            "SBLBBLBS",
            "BBB++BBB",
            "BBBBBBBB",
            "B.B..B.B",
            "........",
        ],
    },
    # 8: Titanium Diamond
    {
        "name": "Titanium Diamond", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "LBXBBXBL",
            "BABCCBAB",
            "TBBCCBBT",
            "BSBLLBSB",
            "BB++++BB",
            "BBXBLXBB",
            "BB.BB.BB",
            "........",
        ],
    },
    # 9: EMP Power Drain
    {
        "name": "EMP Power Drain", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "DBLBBLBD",
            "BXBCCBXB",
            "BABCCBAB",
            "BBTBBTBB",
            "LBB++BBL",
            "BBSBBSBB",
            "B.BBBB.B",
            "........",
        ],
    },
    # 10: Dual Reactor Core
    {
        "name": "Dual Reactor Core", "col": 3, "row": 0, "w": 2, "h": 2,
        "layout": [
            "BLBCCBLB",
            "RBBCCBBR",
            "BB.TT.BB",
            "SBLBBLBS",
            "BB++++BB",
            "BBXBLXBB",
            "BB.BB.BB",
            "........",
        ],
    },
    # 11: Hourglass Pinch
    {
        "name": "Hourglass Pinch", "col": 3, "row": 0, "w": 2, "h": 2,
        "layout": [
            "LBBCCBBL",
            "ABBCCBBA",
            "BXBLLBXB",
            "BBTTBBTT",
            "BSB++BSB",
            "BBBBBBBB",
            "BBLBBLBB",
            "........",
        ],
    },
    # 12: Crossfire Bunker
    {
        "name": "Crossfire Bunker", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "LBXBBXBL",
            "BABCCBAB",
            "RBBCCBBR",
            "BTBLLBTB",
            "BB++++BB",
            "BSBBBBBS",
            "BB.BB.BB",
            "........",
        ],
    },
    # 13: Triple Well Trap
    {
        "name": "Triple Well Trap", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "LBLBBLBL",
            "BB.CC.BB",
            "BXBCCBXB",
            "BSBBBBBS",
            "BBT++TBB",
            "BBABLABB",
            "B.BBBB.B",
            "........",
        ],
    },
    # 14: Echo Citadel
    {
        "name": "Echo Citadel", "col": 3, "row": 0, "w": 2, "h": 2,
        "layout": [
            "BLBCCBLB",
            "XBBCCBBX",
            "RBTBBTBR",
            "SBLBBLBS",
            "BBB++BBB",
            "BBXBLXBB",
            "BB.BB.BB",
            "........",
        ],
    },
    # 15: Omega Gauntlet
    {
        "name": "Omega Gauntlet", "col": 3, "row": 1, "w": 2, "h": 2,
        "layout": [
            "LBBBLBBL",
            "XABCCBAX",
            "TBBCCBBT",
            "BBSBBSBB",
            "LBB++BBL",
            "BBRBBRBB",
            "BBXBBXBB",
            "........",
        ],
    },
]

BOSS_LEVEL_IDS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]

EXTRA_BOSS_NAMES = {
    55: ("FROST WARDEN",      (56, 189, 248)),
    60: ("GLACIER EMPEROR",   (125, 211, 252)),
    65: ("VENOM BOT",         (52, 211, 153)),
    70: ("CYBER TITAN",       (46, 242, 201)),
    75: ("SOLAR PHOENIX",     (251, 146, 60)),
    80: ("SUPERNOVA KING",    (255, 209, 84)),
    85: ("QUANTUM PHANTOM",   (192, 132, 252)),
    90: ("RIFT OVERLORD",     (168, 85, 247)),
    95: ("APEX DESTROYER",    (239, 68, 68)),
    100: ("INFINITY EMPEROR", (255, 62, 157)),
}

TWIN_BLUEPRINTS = [
    ("Twin Glass Vaults",   1, 1, 5, 1, ["BLBBBBKB", "BCCBBCCB", "BCCBBCCB", "LBT++TBK", "BBBBBBBB", "BB.BB.BB", "B.BBBB.B", "........"]),
    ("Portal Twin Vault",   1, 1, 5, 1, ["BLAABAKB", "BCCBBCCB", "BCCBBCCB", "ABLTTKBA", "BBB++BBB", "BBBBBBBB", "B.B..B.B", "........"]),
    ("TNT Double Heist",    1, 0, 5, 0, ["LCCBBCCK", "BCCBBCCB", "ATBTTBTA", "LBS++SBK", "BBBBBBBB", "BB.BB.BB", "B.BBBB.B", "........"]),
    ("Laser Cross Twins",   1, 1, 5, 1, ["BLBBBBKB", "BCCBBCCB", "BCCBBCCB", "SBLTTKBS", "BB++++BB", "BBABBABB", "BB.BB.BB", "........"]),
    ("Gravity Twin Abyss",  1, 1, 5, 1, ["LLBBBBKK", "BCCBBCCB", "BCCBBCCB", "BBXTTXBB", "BB++++BB", "BBSBBSBB", "B.BBBB.B", "........"]),
    ("Royal Double Vault",  1, 1, 5, 1, ["BLBXXBKB", "BCCBBCCB", "BCCBBCCB", "LBTTTTBK", "BB++++BB", "BBXBBXBB", "BBBBBBBB", "........"]),
]

BOSS_DEFS = {
    5:  {
        "name": "CYBER WARDEN", "hp": 560, "hazard": "boss", "accent": (56, 189, 248),
        "ability": "shield_wall", "ability_label": "Shield Wall Drones", "orbits": 0, "shifts": False,
        "text": "Mini-Boss! Hit glowing CORE for 2.5x CRIT! Summons Shield Drones!",
    },
    10: {
        "name": "GLITCH KING", "hp": 960, "hazard": "boss", "accent": (255, 62, 157),
        "ability": "glitch_shift", "ability_label": "Glitch Teleport + Clones", "orbits": 1, "shifts": True,
        "text": "Teleports sideways each turn + 1 Orbiting Shield + Rage <42% HP!",
    },
    15: {
        "name": "LASER HYDRA", "hp": 1450, "hazard": "boss_sweeper", "accent": (46, 242, 201),
        "ability": "laser_barrage", "ability_label": "Laser Sweeper + Drones", "orbits": 1, "shifts": False,
        "text": "Moving Laser Sweeper + 1 Orbiting Shield! Supercharge pierces!",
    },
    20: {
        "name": "PRISM TITAN", "hp": 2050, "hazard": "boss_sweeper", "accent": (192, 132, 252),
        "ability": "prism_fort", "ability_label": "Armored Prism Pillars", "orbits": 2, "shifts": False,
        "text": "2 Orbiting Shields + Armored Pillars + Fast Laser Sweeper!",
    },
    25: {
        "name": "VOID REAPER", "hp": 2750, "hazard": "boss_sweeper", "accent": (129, 140, 248),
        "ability": "void_drain", "ability_label": "Gravity + EMP Drain", "orbits": 2, "shifts": True,
        "text": "Shifts + Gravity Wells + spawns EMP Drain bricks! Hit Core!",
    },
    30: {
        "name": "BLACK HOLE EMPEROR", "hp": 3600, "hazard": "boss_dual", "accent": (168, 85, 247),
        "ability": "singularity", "ability_label": "Dual Sweepers + Shift", "orbits": 2, "shifts": True,
        "text": "DUAL Laser Sweepers + 2 Orbiting Shields + Teleport Shift!",
    },
    35: {
        "name": "MAGMA GOLEM", "hp": 4550, "hazard": "boss_dual", "accent": (251, 146, 60),
        "ability": "magma_heal", "ability_label": "Lava Regen Armor", "orbits": 2, "shifts": False,
        "text": "Summons Regenerator Lava Drones + Dual Sweepers + Rage Heal!",
    },
    40: {
        "name": "INFERNO OVERLORD", "hp": 5700, "hazard": "boss_dual", "accent": (239, 68, 68),
        "ability": "meteor_drop", "ability_label": "Meteor TNT + Armor", "orbits": 3, "shifts": True,
        "text": "3 Orbiting Shields + drops Armor & TNT Meteors + Dual Sweepers!",
    },
    45: {
        "name": "OMEGA SENTINEL", "hp": 7100, "hazard": "boss_dual", "accent": (255, 209, 84),
        "ability": "titanium_aegis", "ability_label": "Titanium Aegis + EMP", "orbits": 3, "shifts": False,
        "text": "3 Orbiting Shields + Titanium Vault Drones + EMP Drain!",
    },
    50: {
        "name": "ETERNAL MATRIX", "hp": 9000, "hazard": "boss_dual", "accent": (255, 62, 157),
        "ability": "matrix_overdrive", "ability_label": "ALL BOSS POWERS", "orbits": 3, "shifts": True,
        "text": "FINAL BOSS (9,000 HP)! Teleports, 3 Shields, Dual Sweepers & Titanium!",
    },
}

BOSS_LAYOUTS = [
    [
        "BB.CC.BB",
        "BB....BB",
        "BB....BB",
        "BB.TT.BB",
        "SB.++.BS",
        "BBABBABB",
        "B.BBBB.B",
        "........",
    ],
    [
        "BA.CC.AB",
        "BB....BB",
        "BA....AB",
        "BBTTBBTT",
        "BB.++.BB",
        "BBSBBSBB",
        "BB.BB.BB",
        "........",
    ],
    [
        "AA.CC.AA",
        "BA....AB",
        "BB....BB",
        "BT.BB.TB",
        "AB.++.BA",
        "BBBBBBBB",
        "B.B..B.B",
        "........",
    ],
]


def _weapon_turns_for_level(num):
    """Challenging weapon countdown across 100 levels: 15 down to 6, then 5, then 4."""
    if num <= 10:
        return 16 - num       # L1=15, L2=14, ..., L10=6
    if num <= 20:
        return 6              # L11..L20: 6 tries
    if num <= 45:
        return 5              # L21..L45: 5 tries
    return 4                  # L46..L100: 4 tries


def _build_100_levels():
    levels = []
    twin_counter = 0
    buddy_cursor = 0

    def next_buddy(col, row, w, h):
        nonlocal buddy_cursor
        src = BUDDY_ROSTER[buddy_cursor]
        buddy_cursor += 1
        return {
            "name": src["name"], "species": src["species"], "color": src["color"],
            "trim": src["trim"], "gear": src["gear"],
            "col": col, "row": row, "w": w, "h": h,
        }

    for num in range(1, 101):
        world = (num - 1) // 10 + 1  # 1..10
        stage = (num - 1) % 10 + 1   # 1..10

        max_turns = _weapon_turns_for_level(num)
        star_turns = (2, 1) if max_turns <= 3 else (max(2, max_turns // 2), max(1, max_turns // 4))

        # Harder HP scaling across all 100 levels!
        base_hp = round(10 + num * 2.4 + (num ** 1.22) * 0.42)
        balls = min(90, 13 + int(num * 0.85) + (world - 1) * 2)
        weapon_start = 0.0
        sweeper_speed = round(140.0 + num * 3.5, 1)
        sweeper_width = round(122.0 + min(55.0, num * 0.8), 1)
        paddle_w = round(max(78.0, 116.0 - num * 0.42), 1)
        regen_pct = round(min(0.40, 0.20 + num * 0.002), 3)
        emp_drain = 7 + (num // 10)
        reinforce_every = 0 if num < 8 else (3 if num < 25 else (2 if num < 60 else 1))
        threat_label = f"LVL {num} ({max_turns}T)"

        # 1) BOSS LEVEL EVERY 5TH LEVEL (20 Bosses!)
        if num in BOSS_LEVEL_IDS:
            if num in BOSS_DEFS:
                bdef = BOSS_DEFS[num]
                bname, bacc = bdef["name"], bdef["accent"]
                bhp = round(bdef["hp"] * 0.85)
                htext = bdef["text"]
                ab, ab_lbl, orb, sh = bdef["ability"], bdef["ability_label"], bdef["orbits"], bdef["shifts"]
            else:
                bname, bacc = EXTRA_BOSS_NAMES[num]
                bhp = round(5000 + (num - 50) * 220)
                htext = f"WORLD {world} MEGA BOSS! ({bhp:,} HP)"
                ab, ab_lbl, orb, sh = "matrix_overdrive", "Mega Boss Surge", 3, True
            boss_turns = max_turns + 2
            blayout = BOSS_LAYOUTS[(num // 5 - 1) % len(BOSS_LAYOUTS)]
            boss_buddy = next_buddy(3, 0, 2, 1)
            levels.append({
                "id": num, "world": world, "title": f"BOSS: {bname}",
                "is_boss": True, "is_twin": False,
                "boss_name": bname, "boss_hp": bhp, "boss_accent": bacc,
                "boss_ability": ab, "boss_ability_label": ab_lbl,
                "boss_orbits": orb, "boss_shifts": sh,
                "buddy": boss_buddy,
                "hazard": "boss", "hazard_text": htext,
                "goal_text": f"Defeat {bname} ({bhp:,} HP)!",
                "balls": balls + 10, "max_turns": boss_turns, "star_turns": star_turns,
                "base_hp": base_hp, "weapon_start": weapon_start,
                "sweeper_speed": sweeper_speed, "sweeper_width": sweeper_width,
                "paddle_w": paddle_w, "regen_pct": regen_pct, "emp_drain": emp_drain,
                "reinforce_every": reinforce_every, "threat_label": threat_label,
                "layout": blayout,
            })
            continue

        # 2) TWIN RESCUE BONUS LEVEL BUILT RIGHT INTO THE CAMPAIGN (Levels 3, 8, 13, 18, ..., 98!)
        if stage in (3, 8):
            t_name, c1, r1, c2, r2, t_layout = TWIN_BLUEPRINTS[twin_counter % len(TWIN_BLUEPRINTS)]
            twin_counter += 1
            b1 = next_buddy(c1, r1, 2, 2)
            b2 = next_buddy(c2, r2, 2, 2)
            twin_turns = max_turns + 2
            levels.append({
                "id": num, "world": world, "title": f"BONUS x2: {t_name}",
                "is_boss": False, "is_twin": True,
                "bonus_coins": 90 + world * 25,
                "buddy": b1,
                "buddy2": b2,
                "hazard": "lava", "hazard_text": "TWIN RESCUE BONUS! Save TWO heroes for huge coins!",
                "goal_text": f"Save {b1['name']} & {b2['name']}!",
                "balls": balls + 4, "max_turns": twin_turns, "star_turns": star_turns,
                "base_hp": base_hp, "weapon_start": weapon_start,
                "sweeper_speed": sweeper_speed, "sweeper_width": sweeper_width,
                "paddle_w": paddle_w, "regen_pct": regen_pct, "emp_drain": emp_drain,
                "reinforce_every": reinforce_every, "threat_label": f"BONUS x2 #{num}",
                "layout": t_layout,
            })
            continue

        # 3) STANDARD PACKED RESCUE LEVEL
        bp_idx = (num - 1 + world * 2) % len(BLUEPRINTS)
        if num <= 4:
            bp_idx = num - 1
        bp = BLUEPRINTS[bp_idx]
        layout = list(bp["layout"])
        lock_count = sum(r.count("L") for r in layout)
        std_buddy = next_buddy(bp["col"], bp["row"], bp["w"], bp["h"])
        levels.append({
            "id": num, "world": world, "title": bp["name"],
            "is_boss": False, "is_twin": False,
            "buddy": std_buddy,
            "hazard": "lava" if num % 2 == 1 else "crusher",
            "hazard_text": f"Break all {lock_count} KEY LOCKS in {max_turns} turns!",
            "goal_text": f"Save {std_buddy['name']}!",
            "balls": balls, "max_turns": max_turns, "star_turns": star_turns,
            "base_hp": base_hp, "weapon_start": weapon_start,
            "sweeper_speed": sweeper_speed, "sweeper_width": sweeper_width,
            "paddle_w": paddle_w, "regen_pct": regen_pct, "emp_drain": emp_drain,
            "reinforce_every": reinforce_every, "threat_label": threat_label,
            "layout": layout,
        })
    return levels


RESCUE_LEVELS = _build_100_levels()


# ---------------- 6 TWIN RESCUE BONUS LEVELS (12 MORE UNIQUE HEROES: #121-#132!) ----------------
# Layout extra legend:
#  L = Left Buddy Lock (Cyan Key)    K = Right Buddy Lock (Gold Key)
def _bonus_hero(idx, col, row, lock_tag):
    h = BUDDY_ROSTER[idx]
    return {
        "name": h["name"], "species": h["species"], "color": h["color"],
        "trim": h["trim"], "gear": h["gear"],
        "col": col, "row": row, "w": 2, "h": 2, "lock_tag": lock_tag,
    }


BONUS_LEVELS = [
    {
        "id": 1, "title": "Twin Glass Vaults", "bonus_coins": 120, "world": 1,
        "buddies": [_bonus_hero(120, 1, 1, "L"), _bonus_hero(121, 5, 1, "K")],
        "hazard": "lava", "max_turns": 11, "balls": 18, "base_hp": 18,
        "sweeper_speed": 170.0, "sweeper_width": 136.0, "paddle_w": 110.0,
        "regen_pct": 0.22, "emp_drain": 8, "reinforce_every": 0,
        "threat_label": "BONUS #1 TWIN",
        "layout": [
            "BLBBBBKB",
            "BCCBBCCB",
            "BCCBBCCB",
            "LBT++TBK",
            "BBBBBBBB",
            "BB.BB.BB",
            "B.BBBB.B",
            "........",
        ],
    },
    {
        "id": 2, "title": "Portal Twin Vault", "bonus_coins": 150, "world": 2,
        "buddies": [_bonus_hero(122, 1, 1, "L"), _bonus_hero(123, 5, 1, "K")],
        "hazard": "crusher", "max_turns": 10, "balls": 22, "base_hp": 26,
        "sweeper_speed": 195.0, "sweeper_width": 140.0, "paddle_w": 104.0,
        "regen_pct": 0.24, "emp_drain": 9, "reinforce_every": 0,
        "threat_label": "BONUS #2 TWIN",
        "layout": [
            "BLAABAKB",
            "BCCBBCCB",
            "BCCBBCCB",
            "ABLTTKBA",
            "BBB++BBB",
            "BBBBBBBB",
            "B.B..B.B",
            "........",
        ],
    },
    {
        "id": 3, "title": "TNT Double Heist", "bonus_coins": 180, "world": 4,
        "buddies": [_bonus_hero(124, 1, 0, "L"), _bonus_hero(125, 5, 0, "K")],
        "hazard": "lava", "max_turns": 9, "balls": 26, "base_hp": 36,
        "sweeper_speed": 215.0, "sweeper_width": 144.0, "paddle_w": 100.0,
        "regen_pct": 0.26, "emp_drain": 10, "reinforce_every": 3,
        "threat_label": "BONUS #3 TWIN",
        "layout": [
            "LCCBBCCK",
            "BCCBBCCB",
            "ATBTTBTA",
            "LBS++SBK",
            "BBBBBBBB",
            "BB.BB.BB",
            "B.BBBB.B",
            "........",
        ],
    },
    {
        "id": 4, "title": "Laser Crossfire Twins", "bonus_coins": 220, "world": 2,
        "buddies": [_bonus_hero(126, 1, 1, "L"), _bonus_hero(127, 5, 1, "K")],
        "hazard": "sweeper", "max_turns": 8, "balls": 30, "base_hp": 46,
        "sweeper_speed": 240.0, "sweeper_width": 148.0, "paddle_w": 96.0,
        "regen_pct": 0.28, "emp_drain": 11, "reinforce_every": 3,
        "threat_label": "BONUS #4 TWIN",
        "layout": [
            "BLBBBBKB",
            "BCCBBCCB",
            "BCCBBCCB",
            "SBLTTKBS",
            "BB++++BB",
            "BBABBABB",
            "BB.BB.BB",
            "........",
        ],
    },
    {
        "id": 5, "title": "Gravity Twin Abyss", "bonus_coins": 260, "world": 3,
        "buddies": [_bonus_hero(128, 1, 1, "L"), _bonus_hero(129, 5, 1, "K")],
        "hazard": "sweeper", "max_turns": 7, "balls": 36, "base_hp": 58,
        "sweeper_speed": 265.0, "sweeper_width": 152.0, "paddle_w": 92.0,
        "regen_pct": 0.30, "emp_drain": 12, "reinforce_every": 2,
        "threat_label": "BONUS #5 TWIN",
        "layout": [
            "LLBBBBKK",
            "BCCBBCCB",
            "BCCBBCCB",
            "BBXTTXBB",
            "BB++++BB",
            "BBSBBSBB",
            "B.BBBB.B",
            "........",
        ],
    },
    {
        "id": 6, "title": "ROYAL DOUBLE RESCUE", "bonus_coins": 350, "world": 5,
        "buddies": [_bonus_hero(130, 1, 1, "L"), _bonus_hero(131, 5, 1, "K")],
        "hazard": "dual_sweeper", "max_turns": 6, "balls": 44, "base_hp": 74,
        "sweeper_speed": 295.0, "sweeper_width": 156.0, "paddle_w": 88.0,
        "regen_pct": 0.34, "emp_drain": 14, "reinforce_every": 2,
        "threat_label": "BONUS #6 MEGA",
        "layout": [
            "BLBXXBKB",
            "BCCBBCCB",
            "BCCBBCCB",
            "LBTTTTBK",
            "BB++++BB",
            "BBXBBXBB",
            "BBBBBBBB",
            "........",
        ],
    },
]
