"""ABSTRACT FACTORY: one factory per WORLD.

Each level has its own world containing a compatible set of products:
    - a monster   (create_monster_profile)
    - a weapon    (create_weapon)
    - a reward    (create_reward)
    - a background(create_background)

The game never says "Pikachu" or "fire" or "space": it asks the factory of
the level's world for its products, so a monster of one world can never be
mixed with the weapon or the background of another world.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


# ----------------------------------------------------------------------
# The products (what every factory creates)
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Weapon:
    """The hero's weapon in this world."""
    bullet_color: tuple
    bullet_speed: float
    bullets_allowed: int


@dataclass(frozen=True)
class Reward:
    """The rewards (points) of this world."""
    win_reward: int        # given when the level is finished
    ammo_bonus: int        # per remaining bullet
    hit_points: int        # per bullet that hits the monster


@dataclass(frozen=True)
class BackgroundSpec:
    """The background of this world."""
    image: str             # path of the picture
    fallback_color: tuple  # used only if the picture file is missing
    speed: int             # scrolling speed (pixels per frame)
    direction: str = "down"       # "down" (as in the original game), "up", "left", "right"
    scroll: str = "auto"          # "auto": always moves / "key": only while > is pressed
    ground: float = None          # None = open sky: the hero and the monsters fly.
                                  # 0.8 = a ground line at 80% of the screen height:
                                  # hero and monsters stand on it and fight there


# ----------------------------------------------------------------------
# The abstract factory
# ----------------------------------------------------------------------
class AbstractWorldFactory(ABC):
    """Interface that every world (space, venus ...) must implement."""

    name = ""

    @abstractmethod
    def create_monster_profile(self, behavior_level):
        """The monster profile of this world for that kind of behavior."""

    @abstractmethod
    def create_weapon(self):
        """The hero's weapon in this world."""

    @abstractmethod
    def create_reward(self):
        """The rewards of this world."""

    @abstractmethod
    def create_background(self):
        """The background of this world."""

    # Helper shared by the concrete factories.
    def _monster_from(self, table, behavior_level):
        try:
            return table[behavior_level]()
        except KeyError:
            raise ValueError(
                "World '%s' has no monster for behavior level %r. "
                "Available: %r" % (self.name, behavior_level, sorted(table)))