import pygame

from game.model.bullet import Bullet
from game.model.event_logging import log_events
from game.model.performance import measure_performance
from game.model.sword_slash import SwordSlash


class Shooter:
    """Creates the hero's bullets and uses up ammo."""

    def __init__(self, settings, screen, stats, hero, bullets, shoot_sound):
        self.settings = settings
        self.screen = screen
        self.stats = stats
        self.hero = hero
        self.bullets = bullets
        self.shoot_sound = shoot_sound

    @log_events(
        lambda self, _args, _kwargs, fired: [
            (
                "player.shot",
                {
                    "weapon": (
                        "sword"
                        if getattr(self.hero.images, "chosen", None) == "dororo"
                        else "bullet"
                    ),
                    "ammo_remaining": self.hero.ammo,
                },
            )
        ] if fired else []
    )
    @measure_performance("player.shoot")
    def fire(self):
        """Fire one bullet if the hero still has ammo (always, if unlimited)."""
        if self.stats.state not in ("playing", "tutorial"):
            return False
        if getattr(self.hero.images, "chosen", None) == "dororo":
            now = pygame.time.get_ticks()
            if now < self.hero.next_sword_attack:
                return False
            self.hero.start_fire()
            self.hero.sword_slashes.add(SwordSlash(self.settings, self.hero, now))
            self.hero.next_sword_attack = now + 360
            return True

        self.hero.start_fire()                       # show the "fire" picture
        if self.hero.ammo > 0 and len(self.bullets) < self.settings.bullets_allowed:
            self.bullets.add(Bullet(self.settings, self.screen, self.hero))
            if not self.settings.infinite_ammo:
                self.hero.ammo -= 1
            if self.shoot_sound:
                self.shoot_sound.play()
            return True
        return False