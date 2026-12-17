import random
import pygame

from game.model.monsters.rock_monster import RockMonster, RockMonsterProfile
from game.model.worlds.world_factory import (
    AbstractWorldFactory,
    BackgroundSpec,
    Reward,
    Weapon,
)
from game.view import theme

class MercuryWorldFactory(AbstractWorldFactory):
    """Mercury's single-monster encounter, weapon, rewards, and background."""

    name = "mercury"
    MONSTERS = {3: RockMonsterProfile}

    def create_monster_profile(self, behavior_level):
        return self._monster_from(self.MONSTERS, behavior_level)

    def create_weapon(self):
        return Weapon(
            bullet_color=(100, 220, 235),
            bullet_speed=7,
            bullets_allowed=3,
        )

    def create_reward(self):
        return Reward(win_reward=1500, ammo_bonus=40, hit_points=10)

    def create_background(self):
        return BackgroundSpec(
            image=theme.MERCURY_BG_IMAGE,
            fallback_color=(42, 38, 48),
            speed=3,
            direction="left",
            scroll="auto",
            ground=None,
        )


class MercuryWorld:
    """مرحلة كوكب عطارد: خلفية عطارد، تساقط نيازك عشوائي، والوحش الصخري."""

    def __init__(
        self,
        width: int = 800,
        height: int = 600,
        background: pygame.Surface | None = None,
        rock_monster_sprite: pygame.Surface | None = None,
    ) -> None:
        self.width = width
        self.height = height
        self.background = background
        self.rock_monster = RockMonster(width=width, height=height, sprite=rock_monster_sprite)
        self.meteors: list[dict] = []
        self.meteor_timer = 0.0

    def reset_for_level(self) -> None:
        self.rock_monster.reset()
        self.meteors.clear()
        self.meteor_timer = 0.0

    def update(self, dt: float, hero_rect: pygame.Rect | None = None) -> int:
        damage_to_hero = 0

        self.meteor_timer += dt
        if self.meteor_timer >= 0.45:
            self.meteor_timer = 0.0
            self.meteors.append(
                {
                    "x": float(random.randint(30, self.width - 30)),
                    "y": -20.0,
                    "vx": random.uniform(-75.0, 75.0),
                    "vy": random.uniform(250.0, 390.0),
                    "radius": random.randint(10, 18),
                    "damage": 14,
                }
            )

        remaining_meteors = []
        for m in self.meteors:
            m["x"] += m["vx"] * dt
            m["y"] += m["vy"] * dt
            m_rect = pygame.Rect(
                int(m["x"]) - m["radius"],
                int(m["y"]) - m["radius"],
                m["radius"] * 2,
                m["radius"] * 2,
            )
            if hero_rect is not None and m_rect.colliderect(hero_rect):
                damage_to_hero += int(m["damage"])
                continue
            if m["y"] <= self.height + 30:
                remaining_meteors.append(m)
        self.meteors = remaining_meteors

        damage_to_hero += self.rock_monster.update(dt, hero_rect=hero_rect)
        return damage_to_hero

    def draw(self, surface: pygame.Surface) -> None:
        if self.background is not None:
            bg = pygame.transform.smoothscale(self.background, (self.width, self.height))
            surface.blit(bg, (0, 0))
        else:
            surface.fill((38, 36, 42))

        for m in self.meteors:
            cx, cy = int(m["x"]), int(m["y"])
            r = m["radius"]
            pygame.draw.circle(surface, (130, 115, 105), (cx, cy), r)
            pygame.draw.circle(surface, (255, 155, 65), (cx, cy), max(3, r // 2))

        self.rock_monster.draw(surface)