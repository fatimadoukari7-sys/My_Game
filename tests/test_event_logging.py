import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import pygame
from pygame.sprite import Group, Sprite

from game.model.combat import CombatSystem
from game.model.event_logging import EVENT_LOGGER, configure_event_logging
from game.model.game_flow import GameFlow
from game.model.shooter import Shooter


class EventLoggingTests(unittest.TestCase):
    def test_event_logger_writes_to_the_configured_file(self):
        original_handlers = set(EVENT_LOGGER.handlers)
        original_level = EVENT_LOGGER.level
        original_propagate = EVENT_LOGGER.propagate

        with TemporaryDirectory() as directory:
            log_file = Path(directory) / "events.log"
            try:
                configure_event_logging(log_file)
                EVENT_LOGGER.info("game.started level=1")

                self.assertIn("game.started level=1", log_file.read_text())
            finally:
                for handler in tuple(EVENT_LOGGER.handlers):
                    if handler not in original_handlers:
                        EVENT_LOGGER.removeHandler(handler)
                        handler.close()
                EVENT_LOGGER.setLevel(original_level)
                EVENT_LOGGER.propagate = original_propagate

    def test_only_successful_shots_are_logged(self):
        hero = SimpleNamespace(
            images=SimpleNamespace(chosen="hero"),
            ammo=1,
            start_fire=lambda: None,
        )
        shooter = Shooter(
            SimpleNamespace(bullets_allowed=1, infinite_ammo=False),
            None,
            SimpleNamespace(state="playing"),
            hero,
            Group(),
            None,
        )

        with patch("game.model.shooter.Bullet", return_value=Sprite()):
            with self.assertLogs("game.events", level="INFO") as records:
                self.assertTrue(shooter.fire())
                self.assertFalse(shooter.fire())

        self.assertEqual(len(records.output), 1)
        self.assertIn("player.shot", records.output[0])
        self.assertIn("ammo_remaining=0", records.output[0])

    def test_monster_hit_and_defeat_are_logged_after_damage(self):
        class Target:
            health = 1

            @property
            def is_dead(self):
                return self.health <= 0

            def take_damage(self, amount=1):
                self.health = max(0, self.health - amount)

        target = Target()
        combat = CombatSystem(None, None, None, None, None)

        with self.assertLogs("game.events", level="INFO") as records:
            self.assertTrue(combat._damage_monster(target))

        self.assertIn("monster.hit", records.output[0])
        self.assertIn("monster.defeated", records.output[1])
        self.assertTrue(target.is_dead)

    def test_game_start_and_reward_events_are_logged(self):
        class Stats:
            def __init__(self):
                self.level = 0
                self.score = 0
                self.high_score = 0
                self.last_reward = 0
                self.state = "menu"

            def reset_stats(self):
                self.level = 0
                self.score = 0
                self.last_reward = 0

        class HUD:
            def prep_images(self):
                pass

            def prep_score(self):
                pass

            def prep_high_score(self):
                pass

        stats = Stats()
        settings = SimpleNamespace(
            levels=[1],
            infinite_ammo=False,
            win_reward=20,
            ammo_bonus=5,
            apply_level=lambda _index: None,
        )
        hero = SimpleNamespace(reset=lambda: None, ammo=2)
        monster = SimpleNamespace(reset=lambda: None)
        storage = SimpleNamespace(save=lambda _score: None)
        flow = GameFlow(
            settings, stats, storage, HUD(), hero, monster, Group()
        )

        with patch("game.model.game_flow.pygame.mouse.set_visible"):
            with self.assertLogs("game.events", level="INFO") as records:
                flow.start_game()
                flow.win_game()

        self.assertIn("game.started", records.output[0])
        self.assertIn("reward.collected", records.output[1])
        self.assertIn("amount=30", records.output[1])


if __name__ == "__main__":
    unittest.main()
