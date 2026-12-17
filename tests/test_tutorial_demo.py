import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from game.model.tutorial_demo import TutorialDemo
from game.view.theme import TUTORIAL_SCENARIO


class _Hero:
    def __init__(self):
        self.moving_left = False
        self.moving_right = False
        self.moving_up = False
        self.moving_down = False
        self.updated = 0
        self.reset_count = 0

    def update(self):
        self.updated += 1

    def stop_fire(self):
        pass

    def reset(self):
        self.reset_count += 1


class _Monster:
    def __init__(self):
        self.updated = 0
        self.reset_count = 0

    def update(self, bullets, hero):
        self.updated += 1

    def living(self):
        return []

    def reset(self):
        self.reset_count += 1


class TutorialDemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((800, 600))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_scenario_runs_its_actions_then_returns_to_hero_selection(self):
        stats = SimpleNamespace(state="tutorial")
        hero = _Hero()
        monster = _Monster()
        bullets = pygame.sprite.Group()
        shooter = SimpleNamespace(fire=lambda: None)
        tutorial = TutorialDemo(
            TUTORIAL_SCENARIO,
            pygame.display.get_surface(),
            stats,
            hero,
            monster,
            bullets,
            shooter,
        )

        self.assertEqual(tutorial.title, "How to play")
        self.assertEqual(len(tutorial.steps), 6)
        tutorial.advance()
        tutorial.update(0)

        self.assertTrue(hero.moving_right)
        self.assertEqual(hero.updated, 1)
        self.assertEqual(monster.updated, 1)

        tutorial.finish()

        self.assertFalse(tutorial.active)
        self.assertEqual(stats.state, "menu")
        self.assertEqual(hero.reset_count, 1)
        self.assertEqual(monster.reset_count, 1)


if __name__ == "__main__":
    unittest.main()
