"""THE LEVEL TABLE - the ONLY file you edit to add or change a level.

Only data, no code. One row per level. The key of a row is the level number.

ADD A NEW LEVEL
    Copy a row, change its number, and write what is different.
    Example (a harder copy of level 2 with a new monster picture):

        4: {
            "behaves_like": 2,                 # moves and attacks like level 2
            "monster_image": resource("images", "monsters", "boss.png"),
            "monster_health": 8,
            "monster_speed": 7,
        },

SHARED VALUES (you write them once)
    DEFAULTS         values every level gets unless its row says otherwise.
    "behaves_like"   a row first copies ALL the values of that other level
                     (picture, health, speed, ammo ...) and the monster
                     behaves in the same way (fire, flying waves ...).
                     Then it only needs the values that change.

COLUMNS (all optional except "behaves_like" for a new level)
  hero
    hero_lives            lives of the hero
    hero_set              hero pictures (a name from theme.HERO_SETS)
    ammo                  bullets of the hero
    infinite_ammo         True = the hero never runs out of bullets
  monster (levels with one monster)
    monster_image         its picture
    monster_scale         its size (1.0 = the original size of the picture)
    monster_health        hits needed to kill it
    monster_speed         patrol speed
    monster_chase_speed   speed when the hero has no ammo left
    monster_dodge_chance  0.0 - 1.0, chance to dodge a bullet
  flying monsters (levels that behave like level 3)
    kills_to_win, points_per_kill, start_count, max_count,
    kills_per_extra, base_speed, speed_gain
    (monster_image / monster_scale choose the picture of every flyer)

A column that is not written anywhere uses the default of the monster's own
file in monsters/. A brand new KIND of behavior (not like any level) still
needs a Python file in monsters/; every other new level needs only this file.
"""

from theme import resource

# Shared by every level unless its row says otherwise.
DEFAULTS = {
    "hero_lives": 3,
    "hero_set": "keroro",
    "monster_scale": 1.0,
}

LEVEL_TABLE = {

    1: {
        "ammo": 20,
        "monster_health": 3,
        "monster_image": resource("images", "monsters", "pikachu.png"),
    },

    2: {
        "ammo": 30,
        "monster_health": 3,
        "monster_speed": 2,               # سرعة تجول الوحش (أبطأ)
        "monster_chase_speed": 4,         # سرعة مطاردته عند نفاد ذخيرتك
        "monster_dodge_chance": 0.3,      # فرصة مراوغته للرصاصة (أقل)
        "hero_lives": 3,                  # قلوب أكثر لك
        "monster_image": resource("images", "monsters", "monster_lev2.png"),
        "monster_scale": 0.25,
    },
    3: {
        # The waves are set here too (their defaults are in monsters/flying_wave.py).
        "ammo": 20,
        "kills_to_win": 20,
        "monster_image": resource("images", "monsters", "monster3.png"),
        "monster_scale": 0.27,
    },

        4: {
        "behaves_like": 2,
        "monster_image": resource("images", "monsters", "monster3.png"),
        "monster_scale": 0.25,
        "monster_health": 8,
        "monster_speed": 4,
    },

}