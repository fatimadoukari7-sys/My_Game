import pygame
from pygame.sprite import Sprite


class Bullet(Sprite):
    """A bullet fired by the hero.

    Open sky (space): it flies straight up.
    Ground world (Venus): it flies sideways, in the direction the hero faces.

    It does not draw itself: the Renderer draws it (the color comes from
    the weapon of the level's world).
    """

    def __init__(self, settings, screen, hero):
        super().__init__()

        self.screen_rect = screen.get_rect()
        self.rect = pygame.Rect(0, 0, settings.bullet_width, settings.bullet_height)

        self.speed_factor = settings.bullet_speed_factor
        self.color = settings.bullet_color      # the weapon of the world

        if settings.ground_y is None:
            # Straight up from the top of the hero.
            self.rect.centerx = hero.rect.centerx
            self.rect.bottom = hero.rect.top
            self.vx, self.vy = 0.0, -self.speed_factor
        else:
            # Sideways, from the front of the hero, toward the monsters.
            facing = getattr(hero, "facing", 1)
            self.rect.centery = hero.rect.centery
            if facing >= 0:
                self.rect.left = hero.rect.right
            else:
                self.rect.right = hero.rect.left
            self.vx, self.vy = facing * self.speed_factor, 0.0

        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def update(self):
        """Move the bullet."""
        self.x += self.vx
        self.y += self.vy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def is_off_screen(self):
        return not self.screen_rect.colliderect(self.rect)