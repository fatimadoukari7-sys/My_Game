import pygame
from pygame.sprite import Group, Sprite

from game.model.performance import measure_performance


class Hero(Sprite):
    """The hero: position, health, ammo. Pictures come from HeroImages.

    Open sky (space): the hero moves freely in every direction.
    Ground world (Venus): the hero stands on the ground and walks left and
    right; he FLIES while the up arrow is held and falls back when it is
    released.

    It does not draw itself: the Renderer draws it.
    """

    FIRE_FLASH = 150   # ms to keep the "fire" picture after shooting
    GRAVITY = 3        # pixels per frame the hero falls when he stops flying

    def __init__(self, settings, screen, images):
        super().__init__()
        self.screen_rect = screen.get_rect()
        self.settings = settings
        self.images = images

        self.image = images.default
        self.rect = self.image.get_rect()   # must exist before reset()
        self.sword_slashes = Group()
        self.reset()

    def reset(self):
        self.images.use(self.settings.hero_set)     # the hero look of this level
        self.image = self.images.default
        self.rect = self.image.get_rect()
        self.rect.centerx = self.screen_rect.centerx

        ground = self.settings.ground_y
        if ground is None:
            self.rect.bottom = self.screen_rect.bottom - 10
        else:
            self.rect.bottom = ground               # standing on the ground
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)

        self.facing = 1          # 1 = looks right, -1 = looks left (bullet side)
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False
        self.firing = False
        self.fire_until = 0
        self.last_hit = -10 ** 9
        self.next_sword_attack = 0
        self.sword_slashes.empty()

        self.health = self.settings.hero_health
        self.ammo = self.settings.ammo_limit

    def start_fire(self):
        self.firing = True
        self.fire_until = pygame.time.get_ticks() + self.FIRE_FLASH

    def stop_fire(self):
        self.firing = False

    def take_damage(self):
        """Lose one life. Returns False during the protection time."""
        now = pygame.time.get_ticks()
        if now - self.last_hit < self.settings.hit_cooldown:
            return False
        self.last_hit = now
        self.health -= 1
        return True

    @measure_performance("hero.update", report_every=60)
    def update(self):
        speed = self.settings.hero_speed_factor
        ground = self.settings.ground_y

        if self.moving_right:
            self.x += speed
        if self.moving_left:
            self.x -= speed
        if self.moving_right and not self.moving_left:
            self.facing = 1
        elif self.moving_left and not self.moving_right:
            self.facing = -1

        if ground is None:
            # Open sky: free movement.
            if self.moving_up:
                self.y -= speed
            if self.moving_down:
                self.y += speed
        else:
            # Ground world: up = fly, otherwise fall back to the ground.
            if self.moving_up:
                self.y -= speed
            elif self.moving_down:
                self.y += speed
            else:
                self.y += self.GRAVITY

        self.image = self.images.choose(self, pygame.time.get_ticks())
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        self.sword_slashes.update()

        # Stay inside the screen (and never below the ground).
        self.rect.clamp_ip(self.screen_rect)
        if ground is not None and self.rect.bottom > ground:
            self.rect.bottom = ground
        self.x, self.y = float(self.rect.centerx), float(self.rect.centery)