import pygame
from pygame.sprite import Sprite


class SwordSlash(Sprite):
    """A short-lived melee hitbox and its visible beam."""

    DURATION_MS = 190

    def __init__(self, settings, hero, created_at=None):
        super().__init__()
        self.created_at = pygame.time.get_ticks() if created_at is None else created_at
        self.hit_targets = set()

        if settings.ground_y is None:
            self.orientation = "up"
            self.rect = pygame.Rect(0, 0, 112, max(1, hero.rect.top))
            self.rect.centerx = hero.rect.centerx
            self.rect.bottom = hero.rect.top + 8
            self.start = (hero.rect.centerx, hero.rect.top + 4)
            self.end = (hero.rect.centerx + 40, 8)
        else:
            self.orientation = "right" if hero.facing >= 0 else "left"
            self.rect = pygame.Rect(0, 0, 92, max(64, hero.rect.height + 20))
            self.rect.centery = hero.rect.centery
            if self.orientation == "right":
                self.rect.left = hero.rect.right - 4
                self.start = (hero.rect.right - 4, hero.rect.centery + 16)
                self.end = (self.rect.right - 4, hero.rect.centery - 28)
            else:
                self.rect.right = hero.rect.left + 4
                self.start = (hero.rect.left + 4, hero.rect.centery + 16)
                self.end = (self.rect.left + 4, hero.rect.centery - 28)

    def update(self):
        if pygame.time.get_ticks() - self.created_at >= self.DURATION_MS:
            self.kill()

    def can_hit(self, target):
        return target not in self.hit_targets

    def register_hit(self, target):
        self.hit_targets.add(target)
