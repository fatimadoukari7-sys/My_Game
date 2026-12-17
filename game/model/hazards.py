import random
import pygame


class AcidDrop(pygame.sprite.Sprite):
    def __init__(self, screen_rect):
        super().__init__()
        self.screen_rect = screen_rect
        self.rect = pygame.Rect(
            random.randint(0, max(0, screen_rect.width - 8)),
            -16,
            6,
            16,
        )
        self.speed = random.uniform(360.0, 630.0)

    def update(self, dt=1 / 60):
        self.rect.y += int(self.speed * dt)
        if self.rect.top > self.screen_rect.bottom:
            self.kill()


class VolcanoBurst(pygame.sprite.Sprite):
    def __init__(self, screen_rect, ground_y):
        super().__init__()
        self.screen_rect = screen_rect
        base_y = ground_y if ground_y is not None else screen_rect.bottom
        self.rect = pygame.Rect(
            random.randint(40, max(60, screen_rect.width - 60)),
            base_y - 18,
            18,
            18,
        )
        self.vx = random.uniform(-2.5, 2.5)
        self.vy = random.uniform(-11.0, -6.5)
        self.gravity = 0.35

    def update(self, dt=1 / 60):
        frame_scale = dt * 60
        self.vy += self.gravity * frame_scale
        self.rect.x += int(self.vx * frame_scale)
        self.rect.y += int(self.vy * frame_scale)
        if self.rect.top > self.screen_rect.bottom:
            self.kill()


class Meteor(pygame.sprite.Sprite):
    def __init__(self, screen_rect):
        super().__init__()
        self.screen_rect = screen_rect
        size = random.randint(22, 42)
        self.rect = pygame.Rect(
            random.randint(0, max(0, screen_rect.width - size)),
            -size,
            size,
            size,
        )
        self.vx = random.uniform(-2.5, 2.5)
        self.vy = random.uniform(5.5, 9.5)

    def update(self, dt=1 / 60):
        frame_scale = dt * 60
        self.rect.x += int(self.vx * frame_scale)
        self.rect.y += int(self.vy * frame_scale)
        if (self.rect.top > self.screen_rect.bottom
                or self.rect.right < 0
                or self.rect.left > self.screen_rect.right):
            self.kill()


class HazardManager:
    """Manages Venus acid rain + volcano eruptions and random meteors."""

    def __init__(self, screen, settings):
        self.screen = screen
        self.screen_rect = screen.get_rect()
        self.settings = settings
        self.acid_drops = pygame.sprite.Group()
        self.volcano_bursts = pygame.sprite.Group()
        self.meteors = pygame.sprite.Group()
        self.acid_timer = 0.0
        self.volcano_timer = 0.0
        self.meteor_timer = 0.0

    def reset(self):
        self.acid_drops.empty()
        self.volcano_bursts.empty()
        self.meteors.empty()
        self.acid_timer = 0.0
        self.volcano_timer = 0.0
        self.meteor_timer = 0.0

    def update(self, hero, on_hero_hit, dt=1 / 60):
        world_name = getattr(self.settings.world, "name", "")
        profile_level = getattr(self.settings.monster_profile, "level", None)

        if world_name == "venus":
            self.acid_timer += dt
            self.volcano_timer += dt
            if self.acid_timer >= 0.48:
                self.acid_timer %= 0.48
                self.acid_drops.add(AcidDrop(self.screen_rect))
            if self.volcano_timer >= 3.0:
                self.volcano_timer %= 3.0
                self.volcano_bursts.add(VolcanoBurst(self.screen_rect, self.settings.ground_y))

        if world_name == "mercury" or profile_level == 3:
            self.meteor_timer += dt
            if self.meteor_timer >= 0.7:
                self.meteor_timer %= 0.7
                self.meteors.add(Meteor(self.screen_rect))

        self.acid_drops.update(dt)
        self.volcano_bursts.update(dt)
        self.meteors.update(dt)

        for drop in pygame.sprite.spritecollide(hero, self.acid_drops, True):
            if on_hero_hit():
                return True

        for burst in pygame.sprite.spritecollide(hero, self.volcano_bursts, True):
            if on_hero_hit():
                return True

        for meteor in pygame.sprite.spritecollide(hero, self.meteors, True):
            if on_hero_hit():
                return True

        return False

    def draw(self, acid_color, volcano_color, meteor_color, core_color):
        for drop in self.acid_drops:
            pygame.draw.line(
                self.screen,
                acid_color,
                (drop.rect.centerx, drop.rect.top),
                (drop.rect.centerx, drop.rect.bottom),
                3,
            )

        for burst in self.volcano_bursts:
            pygame.draw.ellipse(self.screen, volcano_color, burst.rect)
            pygame.draw.ellipse(self.screen, core_color, burst.rect.inflate(-6, -6))

        for meteor in self.meteors:
            pygame.draw.ellipse(self.screen, meteor_color, meteor.rect)
            pygame.draw.ellipse(self.screen, core_color, meteor.rect.inflate(-8, -8))