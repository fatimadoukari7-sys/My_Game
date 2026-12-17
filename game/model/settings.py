from game.view import theme
from game.model.level_table import DEFAULTS, LEVEL_TABLE
from game.model.monster_profile import REGISTRY
from game.model.worlds import get_world, DEFAULT_WORLD
from game.model import monsters   # noqa: F401  (loading it registers every monster)
import game.model.monsters.flying_wave   # noqa: F401  (level 3: makes sure it is registered)

# ----------------------------------------------------------------------
# WHICH LEVELS ARE IN THE GAME
#   None       -> all the levels (the normal game)
#   [3]        -> only level 3
#   [1, 3]     -> levels 1 and 3 (level 2 is hidden)
# These are the enabled level numbers in game/model/levels/*.json.
# --------------------------------------------------------------------
ENABLED_LEVELS = None

# Level JSON column  ->  attribute of the monster profile
PROFILE_COLUMNS = {
    "monster_health": "health",
    "monster_speed": "speed",
    "monster_chase_speed": "chase_speed",
    "monster_dodge_chance": "dodge_chance",
    "monster_dodge_range": "dodge_range",
    "monster_dodge_time": "dodge_time",
    "monster_jump_min": "jump_min",
    "monster_jump_max": "jump_max",
    "monster_fire_size": "fire_size",
    "monster_fire_speed": "fire_speed",
    "monster_fire_interval": "fire_interval",
    "monster_split_into": "split_into",
    "ammo": "ammo",
    "infinite_ammo": "infinite_ammo",
    "kills_to_win": "kills_to_win",
    "points_per_kill": "points_per_kill",
    "start_count": "start_count",
    "max_count": "max_count",
    "kills_per_extra": "kills_per_extra",
    "base_speed": "base_speed",
    "speed_gain": "speed_gain",
}


class Settings():
    """Stores the game settings and builds levels from their JSON data files.

    This class is the only one that reads the table. A level is found by
    its number; monsters/ gives the behavior (fire, waves ...) and the JSON
    file gives the values, world, and pictures.
    """

    def __init__(self):
        # Screen (overwritten in main.py by the background size).
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = theme.BACKGROUND_COLOR

        # Hero.
        self.hero_speed_factor = 4.3
        self.hero_health = DEFAULTS["hero_lives"]    # set by apply_level
        self.ammo_limit = 12          # set by apply_level
        self.infinite_ammo = False    # set by apply_level
        self.hit_cooldown = 1000      # ms of protection after being hit

        # Bullet (the look comes from theme.py).
        self.bullet_width, self.bullet_height = theme.BULLET_SIZE
        self.bullet_color = theme.BULLET_COLOR
        self.bullet_speed_factor = 7
        self.bullets_allowed = 3      # max bullets on screen at once

        # Points.
        self.hit_points = 10              # per bullet that hits the monster (levels 1-2)

        # Rewards.
        self.win_reward = 1000
        self.ammo_bonus = 50              # per remaining bullet

        # Levels: the numbers of the table + the registered monsters, in order.
        numbers = sorted(LEVEL_TABLE)
        self.levels = [n for n in numbers
                       if ENABLED_LEVELS is None or n in ENABLED_LEVELS]
        if not self.levels:
            raise ValueError(
                "ENABLED_LEVELS = %r matches no level. Levels: %r"
                % (ENABLED_LEVELS, numbers))
        self.apply_level(0)

    # ------------------------------------------------------------------
    # Reading the table
    # ------------------------------------------------------------------
    @staticmethod
    def _merged_row(number, depth=0):
        """DEFAULTS, then the row of the level it behaves like, then its own row."""
        row = LEVEL_TABLE.get(number, {})
        base = row.get("behaves_like")
        merged = dict(DEFAULTS)
        if base is not None:
            if base == number or depth > 10:
                raise ValueError("Level %r: 'behaves_like' goes in a circle" % number)
            merged.update(Settings._merged_row(base, depth + 1))
        merged.update({k: v for k, v in row.items() if k != "behaves_like"})
        return merged

    @staticmethod
    def _behavior_class(number, depth=0):
        """The monster class (monsters/*.py) that gives the behavior of a level."""
        base = LEVEL_TABLE.get(number, {}).get("behaves_like")
        if base is not None and (base == number or depth > 10):
            raise ValueError("Level %r: 'behaves_like' goes in a circle" % number)
        if base is not None:
            return Settings._behavior_class(base, depth + 1)
        for profile_class in REGISTRY:
            if profile_class.level == number:
                return profile_class
        raise ValueError(
            "Level %r has no monster behavior. In level_table.py add "
            "\"behaves_like\": N (the number of a level that already exists)."
            % number)

    def make_profile(self, number):
        """Create the monster profile of a level and put the table values in it.

        Returns (profile, row)."""
        row = self._merged_row(number)
        behavior = self._behavior_class(number)
        # ABSTRACT FACTORY: the world of the level creates the monster.
        world = get_world(row.get("world", DEFAULT_WORLD))
        profile = world.create_monster_profile(behavior.level)
        profile.level = number
        for column, attribute in PROFILE_COLUMNS.items():
            if column in row:
                setattr(profile, attribute, row[column])
        return profile, row

    @property
    def ground_y(self):
        """Y of the ground line where the hero and the monsters stand.

        None = open sky (space): everybody flies and the bullets go up."""
        ground = self.background_spec.ground
        if ground is None:
            return None
        return int(ground * self.screen_height)

    def describe_level(self, number):
        """What a level looks like, for the table shown on the screen."""
        profile, row = self.make_profile(number)
        return {
            "number": number,
            "hero_set": row["hero_set"],
            "hero_lives": row["hero_lives"],
            "monster_image": row.get("monster_image") or profile.image,
            "wave_mode": getattr(profile, "wave_mode", False),
            "monster_health": profile.health,
            "kills_to_win": getattr(profile, "kills_to_win", 0),
        }

    # ------------------------------------------------------------------
    def apply_level(self, index):
        """Start the level at this position of the game."""
        if not isinstance(index, int):
            raise TypeError("Level index must be an integer")
        if index < 0 or index >= len(self.levels):
            raise IndexError(
                "Level index %r is outside the available levels %r"
                % (index, self.levels)
            )
        number = self.levels[index]
        profile, row = self.make_profile(number)
        self.monster_profile = profile

        # --- the WORLD of the level (Abstract Factory) ---
        self.world = get_world(row.get("world", DEFAULT_WORLD))
        self.background_spec = self.world.create_background()
        weapon = self.world.create_weapon()
        reward = self.world.create_reward()
        self.bullet_color = weapon.bullet_color
        self.bullet_speed_factor = weapon.bullet_speed
        self.bullets_allowed = weapon.bullets_allowed
        self.win_reward = reward.win_reward
        self.ammo_bonus = reward.ammo_bonus
        self.hit_points = reward.hit_points

        # --- rules ---
        self.hero_health = row["hero_lives"]
        self.ammo_limit = profile.ammo
        self.infinite_ammo = profile.infinite_ammo
        self.wave_mode = getattr(profile, "wave_mode", False)

        # --- look ---
        self.hero_set = row["hero_set"]
        if row.get("monster_image"):
            self.monster_look = {"image": row["monster_image"],
                                 "scale": row["monster_scale"]}
        else:
            self.monster_look = None      # the monster's own picture is used