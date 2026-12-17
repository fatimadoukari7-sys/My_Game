from game.view.theme import resource
from game.model.monsters.pikachu import Pikachu
from game.model.monsters.flying_wave import FlyingWave
from game.model.worlds.world_factory import (
    AbstractWorldFactory, Weapon, Reward, BackgroundSpec)


class SpaceWorldFactory(AbstractWorldFactory):
    """Space world: Pikachu (and flying monsters), yellow bullets, space."""

    name = "space"

    MONSTERS = {1: Pikachu, 3: FlyingWave}

    def create_monster_profile(self, behavior_level):
        return self._monster_from(self.MONSTERS, behavior_level)

    def create_weapon(self):
        return Weapon(bullet_color=(255, 220, 60),
                      bullet_speed=7,
                      bullets_allowed=3)

    def create_reward(self):
        return Reward(win_reward=1000, ammo_bonus=50, hit_points=10)

    def create_background(self):
        return BackgroundSpec(
            image=resource("images", "backgrounds", "space.jpg"),
            fallback_color=(10, 10, 35),
            speed=5,
            direction="down",         # exactly as the original game (use "up" to reverse)
            scroll="auto",            # always moving
            ground=None)              # open sky: everybody flies