import math
import random
import pygame
from pygame.sprite import Group, Sprite

from game.model.monster_profile import MonsterProfile, register
from game.view.theme import resource


@register
class RockMonsterProfile(MonsterProfile):
    """Single rock-monster profile used by the Mercury level."""

    level = 3
    health = 20
    speed = 3
    chase_speed = 4
    dodge_chance = 0.1
    ammo = 20
    infinite_ammo = True
    image = resource("images", "monsters", "rock_monster.png")
    scale = 0.1
    wave_mode = False
    fire_size = 26
    fire_speed = 5.5
    fire_interval = 1700

    def make_ability(self, screen):
        return RockAttack(self, screen)


class RockSphere(Sprite):
    """A rock sphere launched toward the hero by the Mercury monster."""

    def __init__(self, profile, screen, monster, hero):
        super().__init__()
        self.is_rock_sphere = True
        self.screen_rect = screen.get_rect()
        size = getattr(profile, "fire_size", 24)
        self.rect = pygame.Rect(0, 0, size, size)
        self.rect.center = monster.rect.center

        dx = hero.rect.centerx - self.rect.centerx
        dy = hero.rect.centery - self.rect.centery
        dist = max(1.0, math.hypot(dx, dy))
        speed = getattr(profile, "fire_speed", 5)
        self.vx = dx / dist * speed
        self.vy = dy / dist * speed
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        if not self.screen_rect.colliderect(self.rect):
            self.kill()


class RockAttack:
    """Periodically launches rock spheres at the hero."""

    FIRST_SHOT_DELAY = 1200

    def __init__(self, profile, screen):
        self.profile = profile
        self.screen = screen
        self.fires = Group()
        self.next_shot = 0

    def reset(self, now):
        self.fires.empty()
        self.next_shot = now + self.FIRST_SHOT_DELAY

    def update(self, monster, hero, now):
        if now >= self.next_shot:
            self.fires.add(RockSphere(
                self.profile,
                self.screen,
                monster,
                hero,
            ))
            self.next_shot = now + getattr(
                self.profile,
                "fire_interval",
                1500,
            )


class RockMonster:
    """وحش كوكب عطارد الصخري الذي يتحرك ويطلق أحجاراً صخرية بيده."""

    def __init__(
        self,
        width: int = 800,
        height: int = 600,
        sprite: pygame.Surface | None = None,
    ) -> None:
        self.width = width
        self.height = height
        self.sprite = sprite
        self.rect = pygame.Rect(width - 170, height - 170, 110, 110)
        self.hp = 260
        self.max_hp = 260
        self.move_timer = 0.0
        self.throw_timer = 0.0
        self.vx = -120.0
        self.projectiles: list[dict] = []

    def reset(self) -> None:
        self.hp = self.max_hp
        self.rect.topleft = (self.width - 170, self.height - 170)
        self.move_timer = 0.0
        self.throw_timer = 0.0
        self.vx = -120.0
        self.projectiles.clear()

    def take_damage(self, amount: int) -> None:
        if self.hp > 0:
            self.hp = max(0, self.hp - int(amount))

    def is_defeated(self) -> bool:
        return self.hp <= 0

    def _throw_rock_from_hand(self, target_pos: tuple[int, int]) -> None:
        # نقطة إطلاق قريبة من يد الوحش الصخري
        hand_x = self.rect.centerx - 25
        hand_y = self.rect.centery - 10
        dx = target_pos[0] - hand_x
        dy = target_pos[1] - hand_y
        dist = max(1.0, math.hypot(dx, dy))
        speed = 310.0
        self.projectiles.append(
            {
                "x": float(hand_x),
                "y": float(hand_y),
                "vx": (dx / dist) * speed,
                "vy": (dy / dist) * speed,
                "angle": random.uniform(0, 360),
                "radius": 12,
                "damage": 15,
            }
        )

    def update(self, dt: float, hero_rect: pygame.Rect | None = None) -> int:
        damage_to_hero = 0

        if not self.is_defeated():
            self.move_timer += dt
            if self.move_timer >= 2.0:
                self.move_timer = 0.0
                self.vx = random.choice([-150.0, 150.0])

            self.rect.x += int(self.vx * dt)
            if self.rect.left < 20:
                self.rect.left = 20
                self.vx = abs(self.vx)
            elif self.rect.right > self.width - 20:
                self.rect.right = self.width - 20
                self.vx = -abs(self.vx)

            self.throw_timer += dt
            if self.throw_timer >= 1.35:
                self.throw_timer = 0.0
                target = hero_rect.center if hero_rect is not None else (120, self.height - 90)
                self._throw_rock_from_hand(target)

        remaining = []
        for rock in self.projectiles:
            rock["x"] += rock["vx"] * dt
            rock["y"] += rock["vy"] * dt
            rock["angle"] = (rock["angle"] + 260.0 * dt) % 360.0

            rock_rect = pygame.Rect(
                int(rock["x"]) - rock["radius"],
                int(rock["y"]) - rock["radius"],
                rock["radius"] * 2,
                rock["radius"] * 2,
            )
            if hero_rect is not None and rock_rect.colliderect(hero_rect):
                damage_to_hero += int(rock["damage"])
                continue

            if -40 <= rock["x"] <= self.width + 40 and -40 <= rock["y"] <= self.height + 40:
                remaining.append(rock)
        self.projectiles = remaining

        return damage_to_hero

    def draw(self, surface: pygame.Surface) -> None:
        if not self.is_defeated():
            if self.sprite is not None:
                img = pygame.transform.smoothscale(self.sprite, (self.rect.width, self.rect.height))
                surface.blit(img, self.rect)
            else:
                pygame.draw.rect(surface, (110, 125, 115), self.rect, border_radius=14)

            hp_bg = pygame.Rect(self.rect.x, self.rect.y - 12, self.rect.width, 7)
            ratio = self.hp / self.max_hp
            pygame.draw.rect(surface, (40, 40, 40), hp_bg, border_radius=3)
            pygame.draw.rect(
                surface,
                (70, 215, 225),
                pygame.Rect(hp_bg.x, hp_bg.y, int(hp_bg.width * ratio), hp_bg.height),
                border_radius=3,
            )

        for rock in self.projectiles:
            cx, cy = int(rock["x"]), int(rock["y"])
            r = rock["radius"]
            pygame.draw.circle(surface, (95, 105, 100), (cx, cy), r)
            pygame.draw.circle(surface, (70, 225, 235), (cx, cy), max(3, r // 3))