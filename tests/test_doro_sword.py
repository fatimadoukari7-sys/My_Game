import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
from pygame.sprite import Group, Sprite

from game.model.combat import CombatSystem
from game.model.shooter import Shooter
from game.model.sword_slash import SwordSlash
from game.model.wave_combat import WaveCombat
from game.view.hero_choices import DORORO_SET


class _Target(Sprite):
    def __init__(self, rect, health=3):
        super().__init__()
        self.rect = rect
        self.health = health
        self.max_health = health
        self.fires = Group()

    @property
    def is_dead(self):
        return self.health <= 0

    def take_damage(self, amount=1):
        self.health = max(0, self.health - amount)


class _Hero:
    def __init__(self):
        self.rect = pygame.Rect(100, 200, 40, 40)
        self.facing = 1
        self.images = SimpleNamespace(chosen="dororo")
        self.sword_slashes = Group()
        self.next_sword_attack = 0
        self.fire_started = False

    def start_fire(self):
        self.fire_started = True


class _Monster:
    def __init__(self, target):
        self.target = target

    def living(self):
        return [] if self.target.is_dead else [self.target]

    @property
    def squad_defeated(self):
        return self.target.is_dead


class _Flow:
    def __init__(self):
        self.settings = SimpleNamespace(hit_points=10)
        self.points = 0
        self.won = False

    def add_points(self, points):
        self.points += points

    def win_game(self):
        self.won = True


class DoroSwordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen = pygame.display.set_mode((800, 600))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_doro_uses_requested_pose_files(self):
        self.assertTrue(DORORO_SET["fire"].endswith("doro2.png"))
        self.assertTrue(DORORO_SET["left"].endswith("doro4.png"))
        self.assertTrue(DORORO_SET["right"].endswith("doro5.png"))
        self.assertTrue(DORORO_SET["up"].endswith("doro3.png"))

    def test_doro_attack_creates_sword_slash_without_bullets_or_ammo_use(self):
        hero = _Hero()
        bullets = Group()
        settings = SimpleNamespace(
            ground_y=400,
            bullet_width=12,
            bullet_height=12,
            bullet_speed_factor=7,
            bullet_color=(255, 255, 0),
            bullets_allowed=3,
            infinite_ammo=False,
        )
        hero.ammo = 10
        shooter = Shooter(
            settings,
            self.screen,
            SimpleNamespace(state="playing"),
            hero,
            bullets,
            None,
        )

        shooter.fire()

        self.assertEqual(len(bullets), 0)
        self.assertEqual(hero.ammo, 10)
        self.assertEqual(len(hero.sword_slashes), 1)
        self.assertTrue(hero.fire_started)

    def test_sword_slash_damages_regular_monsters(self):
        hero = _Hero()
        slash = SwordSlash(SimpleNamespace(ground_y=400), hero)
        hero.sword_slashes.add(slash)
        target = _Target(pygame.Rect(170, 190, 30, 50))
        flow = _Flow()
        combat = CombatSystem(
            SimpleNamespace(state="playing"),
            flow,
            hero,
            _Monster(target),
            Group(),
        )

        combat.update_bullets()

        self.assertEqual(target.health, 2)
        self.assertEqual(flow.points, 10)

    def test_sword_slash_reaches_airborne_targets(self):
        hero = _Hero()
        slash = SwordSlash(SimpleNamespace(ground_y=None), hero)
        target = _Target(pygame.Rect(100, 80, 40, 35))

        self.assertTrue(slash.rect.colliderect(target.rect))
        self.assertEqual(slash.orientation, "up")

    def test_sword_slash_can_defeat_wave_enemies(self):
        hero = _Hero()
        hero.sword_slashes.add(SwordSlash(SimpleNamespace(ground_y=400), hero))
        enemy = _Target(pygame.Rect(170, 190, 30, 50))
        enemies = Group(enemy)
        waves = SimpleNamespace(
            enemies=enemies,
            points_per_kill=50,
            kills=0,
            complete=False,
            add_kill=lambda: setattr(waves, "kills", waves.kills + 1),
        )
        flow = _Flow()
        stats = SimpleNamespace(state="playing")
        combat = WaveCombat(stats, flow, hero, Group(), waves)

        combat._update_bullets()

        self.assertNotIn(enemy, enemies)
        self.assertEqual(waves.kills, 1)
        self.assertEqual(flow.points, 50)


if __name__ == "__main__":
    unittest.main()
