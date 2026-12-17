import random

import pygame
from pygame.sprite import Sprite


class FlyingEnemy(Sprite):
    """A flying monster for wave-mode levels. It enters from the top and flies down,
    drifting toward the hero. One bullet kills it.

    It only holds position and movement: the Renderer draws it.
    Its picture and size come from the level table (through WaveManager).
    """

    _path = None             # picture file of the current level
    _scale = 1.0
    _picture = None          # loaded once, shared by all enemies

    def __init__(self, screen_rect, hero, speed):
        super().__init__()
        self.screen_rect = screen_rect
        self.hero = hero
        self.speed = speed

        self.image = self._get_picture()
        self.rect = self.image.get_rect()
        self.x = float(random.randint(0, max(0, screen_rect.width - self.rect.width)))
        self.y = float(-self.rect.height)
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    @classmethod
    def configure(cls, path, scale):
        """Choose the picture of the flying monsters (called when a level starts)."""
        if (path, scale) != (cls._path, cls._scale):
            cls._path, cls._scale, cls._picture = path, scale, None

    @classmethod
    def _get_picture(cls):
        """The picture of the flying monster, scaled."""
        if cls._picture is None:
            image = pygame.image.load(cls._path).convert_alpha()
            w, h = image.get_size()
            cls._picture = pygame.transform.smoothscale(
                image, (max(1, int(w * cls._scale)), max(1, int(h * cls._scale))))
        return cls._picture

    def update(self):
        self.y += self.speed

        # Drift sideways toward the hero (slower than the fall).
        dx = self.hero.rect.centerx - self.rect.centerx
        step = self.speed * 0.5
        self.x += max(-step, min(step, dx))
        self.x = max(0.0, min(self.x, self.screen_rect.width - self.rect.width))

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    @property
    def is_below_screen(self):
        return self.rect.top > self.screen_rect.bottom