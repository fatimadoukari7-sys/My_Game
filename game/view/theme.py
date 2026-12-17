"""THE LOOK OF THE GAME - the only file you edit to change the appearance."""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def resource(*parts):
    """Full path of a file inside the resources folder."""
    return os.path.join(BASE_DIR, "resources", *parts)


WINDOW_CAPTION = "Hero vs Monster"

TEXTS = {
    "title": "Hero vs Monster",
    "play_button": "Play",
    "win": "YOU WIN!",
    "level_complete": "Level complete!",
    "game_over": "GAME OVER",
    "out_of_ammo": "Out of ammo! Run!",
    "reward": "Reward: +{:,}",
    "score": "Score: {:,}",
    "high_score": "High Score: {:,}",
    "ammo": "Ammo: {}",
    "level": "Level: {}/{}",
    "kills": "Kills: {}/{}",
    "table_headers": ["Level", "Hero", "Monster", "Lives", "Monster HP"],
    "table_kills": "{} kills",
}

BACKGROUND_IMAGE = resource("images", "backgrounds", "space.jpg")
BACKGROUND_SPEED = 5
BACKGROUND_SCROLL = "horizontal"
BACKGROUND_COLOR = (22, 20, 25)

# Videos
LEVEL_WIN_VIDEO = resource("videos", "vedio.mp4")
VENUS_INTRO_SOUND = resource("sounds", "venus_intro.wav")
MERCURY_VIDEO = resource("videos", "mercury.mp4")
MERCURY_BG_IMAGE = resource("images", "backgrounds", "mercury.jpeg")
VENUS_VOLCANO_IMAGE = resource("images", "backgrounds", "venus_volcano.jpg")
TUTORIAL_SCENARIO = resource("tutorial", "tutorial.json")

# Hero pictures
HERO_HEIGHT = 90
HERO_FALLBACK_COLOR = (80, 180, 90)

HERO_SETS = {
    "keroro": {
        "stop":  resource("images", "hero", "stop.png"),
        "fire":  resource("images", "hero", "fire.png"),
        "left":  resource("images", "hero", "left.png"),
        "right": resource("images", "hero", "right.png"),
        "up":    resource("images", "hero", "up.png"),
    },
}
HERO_DEFAULT_SET = "keroro"

HEART_HEIGHT = 30

# Bullets & hazards
BULLET_SIZE = (23, 23)
BULLET_COLOR = (255, 220, 60)
BULLET_IMAGE = None

FIREBALL_OUTER_COLOR = (255, 120, 20)
FIREBALL_INNER_COLOR = (255, 230, 90)
ACID_RAIN_COLOR = (170, 240, 50)
VOLCANO_COLOR = (255, 85, 20)
METEOR_COLOR = (210, 130, 70)
METEOR_CORE_COLOR = (255, 220, 120)

SHOOT_SOUND = resource("sounds", "shoot.mp3")

# Colors
TEXT_COLOR = (30, 130, 230)
RED = (230, 40, 40)
GREEN = (60, 220, 90)
YELLOW = (255, 220, 60)
WHITE = (255, 255, 255)

FONT_SMALL = 40
FONT_BIG = 80
FONT_BUTTON = 48

BUTTON_SIZE = (240, 65)
BUTTON_COLOR = (170, 70, 110)
BUTTON_TEXT_COLOR = (255, 255, 255)

TABLE_FONT = 34
TABLE_ICON_HEIGHT = 40
TABLE_ROW_HEIGHT = 52
TABLE_BG_COLOR = (0, 0, 0, 170)
TABLE_LINE_COLOR = (90, 90, 120)

# Fixed Hero Health Bar & Monster Bar
HERO_BAR_WIDTH = 220
HERO_BAR_HEIGHT = 18
MONSTER_BAR_WIDTH = 200
HEALTH_BAR_BACK_COLOR = (40, 40, 40)
HEALTH_BAR_BORDER_COLOR = (15, 15, 15)
HEALTH_BAR_FULL_COLOR = (60, 220, 90)
HEALTH_BAR_LOW_COLOR = (230, 40, 40)