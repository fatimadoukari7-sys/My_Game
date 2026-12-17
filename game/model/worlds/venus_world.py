import random
import pygame

from game.view.theme import resource
from game.model.monsters.fire_monster import FireMonster
from game.model.worlds.world_factory import (
    AbstractWorldFactory,
    Weapon,
    Reward,
    BackgroundSpec,
)


class VenusWorld:
    """المستوى الثاني: كوكب الزهرة (أمطار حمض الكبريت، براكين، والوحش الناري)."""

    def __init__(
        self,
        width: int = 800,
        height: int = 600,
        background: pygame.Surface | None = None,
        fire_monster_sprite: pygame.Surface | None = None,
    ) -> None:
        self.width = width
        self.height = height
        self.background = background
        self.fire_monster_sprite = fire_monster_sprite

        # وحش ناري واحد فقط لمنع التضاعف
        self.fire_monster_rect = pygame.Rect(width - 150, height - 150, 96, 96)
        self.fire_monster_hp = 200
        self.fire_monster_max_hp = 200
        self.ai_timer = 0.0
        self.mode = "ground"  # "ground" أو "fly"
        self.vel_x = -140.0
        self.vel_y = 0.0

        # أمطار حمض الكبريت وانفجارات البراكين
        self.acid_drops: list[dict] = []
        self.volcano_eruptions: list[dict] = []
        self.spawn_timer = 0.0
        self.eruption_timer = 0.0
        self.hero_invuln_timer = 0.0

    def reset_for_level(self) -> None:
        self.fire_monster_hp = self.fire_monster_max_hp
        self.fire_monster_rect.topleft = (self.width - 150, self.height - 150)
        self.mode = "ground"
        self.vel_x = -140.0
        self.vel_y = 0.0
        self.ai_timer = 0.0
        self.acid_drops.clear()
        self.volcano_eruptions.clear()
        self.spawn_timer = 0.0
        self.eruption_timer = 0.0
        self.hero_invuln_timer = 0.0

    def damage_fire_monster(self, amount: int) -> None:
        amount = max(0, int(amount))
        if self.fire_monster_hp > 0:
            self.fire_monster_hp = max(0, self.fire_monster_hp - amount)

    def is_fire_monster_defeated(self) -> bool:
        return self.fire_monster_hp <= 0

    def update(self, dt: float, hero_rect: pygame.Rect | None = None) -> int:
        """تحديث البيئة والوحش الناري وإرجاع مقدار الضرر الذي لحق بالبطل في هذا الإطار."""
        damage_to_hero = 0
        if self.hero_invuln_timer > 0:
            self.hero_invuln_timer = max(0.0, self.hero_invuln_timer - dt)

        # توليد أمطار حمض الكبريت
        self.spawn_timer += dt
        if self.spawn_timer >= 0.14:
            self.spawn_timer = 0.0
            self.acid_drops.append(
                {
                    "x": random.randint(20, self.width - 20),
                    "y": -10,
                    "vy": random.uniform(240, 380),
                    "damage": 12,
                }
            )

        # توليد انفجارات البراكين أسفل الشاشة
        self.eruption_timer += dt
        if self.eruption_timer >= 1.6:
            self.eruption_timer = 0.0
            self.volcano_eruptions.append(
                {
                    "x": random.randint(60, self.width - 60),
                    "y": self.height - 24,
                    "life": 0.75,
                    "max_life": 0.75,
                }
            )

        # تحديث قطرات الحمض وفحص اصطدامها بالبطل
        remaining_drops = []
        for drop in self.acid_drops:
            drop["y"] += drop["vy"] * dt
            drop_rect = pygame.Rect(int(drop["x"]) - 3, int(drop["y"]) - 8, 6, 16)
            if (
                hero_rect is not None
                and self.hero_invuln_timer <= 0.0
                and drop_rect.colliderect(hero_rect)
            ):
                damage_to_hero += int(drop["damage"])
                self.hero_invuln_timer = 0.65
                continue
            if drop["y"] <= self.height + 20:
                remaining_drops.append(drop)
        self.acid_drops = remaining_drops

        # تحديث انفجارات البراكين
        active_eruptions = []
        for er in self.volcano_eruptions:
            er["life"] -= dt
            if (
                hero_rect is not None
                and self.hero_invuln_timer <= 0.0
                and er["life"] > 0
            ):
                eruption_rect = pygame.Rect(
                    int(er["x"]) - 32,
                    int(er["y"]) - 48,
                    64,
                    48,
                )
                if eruption_rect.colliderect(hero_rect):
                    damage_to_hero += 18
                    self.hero_invuln_timer = 0.65
            if er["life"] > 0:
                active_eruptions.append(er)
        self.volcano_eruptions = active_eruptions

        # تحديث الوحش الناري (هجوم أرضي وطيران عشوائي)
        if not self.is_fire_monster_defeated():
            self.ai_timer += dt
            if self.ai_timer >= 1.8:
                self.ai_timer = 0.0
                self.mode = random.choice(["ground", "fly"])
                if self.mode == "ground":
                    self.vel_x = random.choice([-190.0, 190.0])
                    self.vel_y = 0.0
                else:
                    self.vel_x = random.uniform(-220.0, 220.0)
                    self.vel_y = random.uniform(-170.0, 150.0)

            self.fire_monster_rect.x += int(self.vel_x * dt)
            if self.mode == "ground":
                ground_y = self.height - self.fire_monster_rect.height - 16
                self.fire_monster_rect.y += int(
                    (ground_y - self.fire_monster_rect.y) * min(1.0, dt * 8.0)
                )
            else:
                self.fire_monster_rect.y += int(self.vel_y * dt)

            # إبقاء الوحش الناري داخل حدود الشاشة
            if self.fire_monster_rect.left < 16:
                self.fire_monster_rect.left = 16
                self.vel_x = abs(self.vel_x)
            elif self.fire_monster_rect.right > self.width - 16:
                self.fire_monster_rect.right = self.width - 16
                self.vel_x = -abs(self.vel_x)

            top_limit = 60
            bottom_limit = self.height - self.fire_monster_rect.height - 16
            if self.fire_monster_rect.top < top_limit:
                self.fire_monster_rect.top = top_limit
                self.vel_y = abs(self.vel_y)
            elif self.fire_monster_rect.top > bottom_limit:
                self.fire_monster_rect.top = bottom_limit
                self.vel_y = -abs(self.vel_y)

        return damage_to_hero

    def draw(self, surface: pygame.Surface) -> None:
        if self.background is not None:
            bg = pygame.transform.smoothscale(self.background, (self.width, self.height))
            surface.blit(bg, (0, 0))
        else:
            surface.fill((65, 28, 12))

        # رسم انفجارات البراكين
        for er in self.volcano_eruptions:
            ratio = max(0.0, er["life"] / er["max_life"])
            radius = int(18 + 38 * (1.0 - ratio))
            pygame.draw.circle(surface, (255, 110, 20), (er["x"], er["y"]), radius)
            pygame.draw.circle(
                surface, (255, 230, 90), (er["x"], er["y"]), max(4, radius // 2)
            )

        # رسم أمطار حمض الكبريت
        for drop in self.acid_drops:
            pygame.draw.line(
                surface,
                (165, 255, 55),
                (int(drop["x"]), int(drop["y"])),
                (int(drop["x"]), int(drop["y"]) + 12),
                3,
            )

        # رسم الوحش الناري وشريط حياته
        if not self.is_fire_monster_defeated():
            if self.fire_monster_sprite is not None:
                spr = pygame.transform.smoothscale(
                    self.fire_monster_sprite,
                    (self.fire_monster_rect.width, self.fire_monster_rect.height),
                )
                surface.blit(spr, self.fire_monster_rect)
            else:
                pygame.draw.rect(surface, (230, 75, 25), self.fire_monster_rect, border_radius=12)

            hp_bar_bg = pygame.Rect(
                self.fire_monster_rect.x,
                self.fire_monster_rect.y - 12,
                self.fire_monster_rect.width,
                7,
            )
            hp_ratio = self.fire_monster_hp / self.fire_monster_max_hp
            pygame.draw.rect(surface, (40, 40, 40), hp_bar_bg, border_radius=3)
            pygame.draw.rect(
                surface,
                (255, 65, 45),
                pygame.Rect(
                    hp_bar_bg.x,
                    hp_bar_bg.y,
                    int(hp_bar_bg.width * hp_ratio),
                    hp_bar_bg.height,
                ),
                border_radius=3,
            )


class VenusWorldFactory(AbstractWorldFactory):
    """Venus world: FireMonster, red/orange weapon, and volcanic background."""

    name = "venus"

    MONSTERS = {2: FireMonster}

    def create_monster_profile(self, behavior_level=None, level=None):
        if behavior_level is None:
            behavior_level = level if level is not None else 2
        return self._monster_from(self.MONSTERS, behavior_level)

    def create(self, width=800, height=600, background=None,
               fire_monster_sprite=None):
        return VenusWorld(
            width=width,
            height=height,
            background=background,
            fire_monster_sprite=fire_monster_sprite,
        )

    def create_weapon(self):
        return Weapon(
            bullet_color=(255, 95, 35),
            bullet_speed=7,
            bullets_allowed=3,
        )

    def create_reward(self):
        return Reward(
            win_reward=1500,
            ammo_bonus=40,
            hit_points=10,
        )

    def create_background(self):
        return BackgroundSpec(
            image=resource("images", "backgrounds", "background_venus.jpg"),
            fallback_color=(65, 28, 12),
            speed=3,
            direction="down",
            scroll="auto",
            ground=0.82,
        )