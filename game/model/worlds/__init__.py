"""The worlds of the game. To add a world: write a factory class (like
venus_world.py) and add it to WORLDS below."""

from game.model.worlds.space_world import SpaceWorldFactory
from game.model.worlds.venus_world import VenusWorldFactory
from game.model.worlds.mercury_world import MercuryWorldFactory

DEFAULT_WORLD = "space"

WORLDS = {
    "space": SpaceWorldFactory(),
    "venus": VenusWorldFactory(),
    "mercury": MercuryWorldFactory(),
}


def get_world(name):
    """The factory of a world, by its name (the column "world" of the table)."""
    try:
        return WORLDS[name]
    except KeyError:
        raise ValueError("Unknown world %r. Worlds: %r" % (name, sorted(WORLDS)))