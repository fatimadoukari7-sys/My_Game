import pygame
from pygame.sprite import Sprite, Group

from game.model.monster_brain import MonsterBrain
from game.model.performance import measure_performance


class Monster(Sprite):
    """The monster: image, position and health.

    It does not draw itself: the Renderer draws it.

    A monster can SPLIT: when the profile has split_into = 3, the first time
    the hero hurts the (leader) monster two clones appear. The leader keeps
    the list of its clones, so the rest of the game asks it for members().
    """

    HOME_Y = 70

    def __init__(self, settings, screen, is_leader=True):
        super().__init__()

        self.screen = screen          # the ability needs it to create fireballs
        self.settings = settings
        self.screen_rect = screen.get_rect()
        self.is_leader = is_leader    # clones are not leaders (they never split)

        self.reset()

    def reset(self):

        self.profile = self.settings.monster_profile

        self.clones = []              # the monsters created by the split
        self.split_done = False

        self.brain = MonsterBrain(
            self.profile,
            self.screen_rect
        )

        self.entrance = self.profile.make_entrance(
            self.screen_rect
        )

        # Create the monster's ability.
        self.ability = self.profile.make_ability(
            self.screen
        )

        if self.ability is not None:
            self.fires = self.ability.fires
        else:
            self.fires = Group()

        # Create the damage strategy.
        self.damage_strategy = (
            self.profile.make_damage_strategy()
        )

        self.image = self._load_image()
        self.rect = self.image.get_rect()

        # Ground worlds (Venus): the monster stands on the ground.
        self.ground_y = self.settings.ground_y
        if self.ground_y is not None:
            self.home_y = self.ground_y - self.rect.height
        else:
            self.home_y = self.HOME_Y

        self.rect.centerx = self.screen_rect.centerx
        self.rect.top = self.home_y

        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        self.max_health = self.profile.health
        self.health = self.max_health

        if self.ability is not None:
            self.ability.reset(pygame.time.get_ticks())

        self._enter_from_side()

    def _load_image(self):
        """Load the picture: from theme.py if it has one for this level,
        otherwise from the monster profile."""

        look = getattr(self.settings, "monster_look", None)
        if look:
            path, scale = look["image"], look["scale"]
        else:
            path, scale = self.profile.image, self.profile.scale

        image = pygame.image.load(path).convert_alpha()

        if scale != 1:
            width, height = image.get_size()

            image = pygame.transform.smoothscale(
                image,
                (
                    int(width * scale),
                    int(height * scale)
                )
            )

        return image

    # ------------------------------------------------------------------
    # The group of monsters (the leader + its clones)
    # ------------------------------------------------------------------
    def members(self):
        """This monster and its clones (dead ones included)."""
        return [self] + self.clones

    def living(self):
        """The monsters that are still alive."""
        return [m for m in self.members() if not m.is_dead]

    @property
    def squad_defeated(self):
        """True when every monster of the group is dead: the hero wins."""
        return not self.living()

    # ------------------------------------------------------------------
    def take_damage(self, attack=1):
        damage = self.damage_strategy.calculate_damage(attack)
        self.health = max(0, self.health - damage)

        if damage > 0 and self.health > 0:
            self._split_after_first_hit()

        if self.health > 0:
            self._enter_from_side()

    def _split_after_first_hit(self):
        """First hit on the leader: it multiplies (3 monsters in all)."""
        parts = getattr(self.profile, "split_into", 1)
        if not self.is_leader or self.split_done or parts <= 1:
            return

        self.split_done = True
        for _ in range(parts - 1):
            clone = Monster(self.settings, self.screen, is_leader=False)
            clone.max_health = self.max_health
            clone.health = self.health      # the clones are as hurt as the leader
            self.clones.append(clone)

    @property
    def is_dead(self):
        return self.health <= 0

    def _enter_from_side(self):

        self.entrance.start(self)
        self.brain.clear_dodge()

    @measure_performance("monster.update", report_every=60)
    def update(self, bullets, hero):

        now = pygame.time.get_ticks()

        if (
            not self.entrance.active
            and self.entrance.is_time_to_jump(now)
        ):
            self._enter_from_side()

        if self.entrance.active:

            self.entrance.move(self)

        else:

            self.brain.update(
                self,
                bullets,
                hero,
                now
            )

            if self.ability is not None:
                self.ability.update(
                    self,
                    hero,
                    now
                )

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        self.fires.update()