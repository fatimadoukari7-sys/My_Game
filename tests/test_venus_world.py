import os
import json
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from game.model.monsters.fire_monster import FireMonster
from game.model.hazards import AcidDrop, HazardManager
from game.model.hero_selector import HeroSelector
from game.model.monster import Monster
from game.model.settings import Settings
from game.model.level_table import _load_level_data
from game.model.monsters.rock_monster import RockAttack, RockSphere
from game.model.hazards import Meteor
from game.model.worlds.venus_world import VenusWorld, VenusWorldFactory
from game.view.status_display import StatusDisplay


class VenusWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_factory_creates_all_venus_products(self):
        factory = VenusWorldFactory()

        self.assertIsInstance(factory.create_monster_profile(2), FireMonster)
        self.assertIsInstance(factory.create_monster_profile(level=2), FireMonster)
        self.assertIsNotNone(factory.create_weapon())
        self.assertIsNotNone(factory.create_reward())
        self.assertIsNotNone(factory.create_background())

    def test_reset_and_damage_use_valid_monster_health(self):
        world = VenusWorld()
        world.fire_monster_hp = 25
        world.ai_timer = 3.0

        world.reset_for_level()

        self.assertEqual(world.fire_monster_hp, world.fire_monster_max_hp)
        self.assertEqual(world.ai_timer, 0.0)

        world.damage_fire_monster(-50)
        self.assertEqual(world.fire_monster_hp, world.fire_monster_max_hp)
        world.damage_fire_monster(250)
        self.assertTrue(world.is_fire_monster_defeated())

    def test_acid_drop_can_damage_hero_once(self):
        world = VenusWorld()
        hero = pygame.Rect(100, 100, 40, 40)
        world.acid_drops = [{"x": 120, "y": 120, "vy": 0, "damage": 12}]

        damage = world.update(0.01, hero)

        self.assertEqual(damage, 12)
        self.assertGreater(world.hero_invuln_timer, 0.0)

    def test_gameplay_hazards_damage_hero_on_acid_collision(self):
        screen = pygame.display.set_mode((320, 240))
        settings = SimpleNamespace(
            world=SimpleNamespace(name="venus"),
            monster_profile=SimpleNamespace(level=2),
            ground_y=210,
        )
        hazards = HazardManager(screen, settings)
        hero = SimpleNamespace(rect=pygame.Rect(100, 100, 40, 40))
        drop = AcidDrop(screen.get_rect())
        drop.rect = hero.rect.copy()
        hazards.acid_drops.add(drop)
        hits = []

        defeated = hazards.update(hero, lambda: hits.append(True) or False, dt=0)

        self.assertFalse(defeated)
        self.assertEqual(len(hits), 1)

    def test_monster_loses_health_once_per_hit(self):
        monster = object.__new__(Monster)
        monster.damage_strategy = SimpleNamespace(calculate_damage=lambda hit: hit)
        monster.health = 5
        monster.profile = SimpleNamespace(split_into=1)
        monster.is_leader = True
        monster.split_done = False
        monster.clones = []
        monster.entrance = SimpleNamespace(start=lambda _monster: None)
        monster.brain = SimpleNamespace(clear_dodge=lambda: None)

        monster.take_damage(1)

        self.assertEqual(monster.health, 4)

    def test_hero_selector_cycles_and_keeps_selection(self):
        class FakeImages:
            labels = {"one": "Hero One", "two": "Hero Two"}

            def available_choices(self):
                return ["one", "two"]

            def choose_hero(self, name):
                self.chosen = name

        stats = SimpleNamespace(state="menu")
        images = FakeImages()
        selector = HeroSelector(stats, images)

        selector.update(5.1)
        self.assertEqual(selector.current, "two")
        selector.confirm()

        self.assertEqual(images.chosen, "two")

    def test_venus_level_is_more_forgiving(self):
        settings = Settings()

        settings.apply_level(1)

        self.assertEqual(settings.hero_health, 5)
        self.assertEqual(settings.monster_profile.fire_interval, 2200)
        self.assertEqual(settings.monster_profile.fire_speed, 3.5)

    def test_level_table_loads_each_level_with_its_world_products(self):
        settings = Settings()

        self.assertEqual(settings.levels, [1, 2, 3])
        expected_worlds = ["space", "venus", "mercury"]
        expected_monsters = ["Pikachu", "FireMonster", "RockMonsterProfile"]

        for index, (world_name, monster_name) in enumerate(
            zip(expected_worlds, expected_monsters)
        ):
            settings.apply_level(index)
            self.assertEqual(settings.world.name, world_name)
            self.assertEqual(type(settings.monster_profile).__name__, monster_name)

        settings.apply_level(2)
        self.assertFalse(settings.wave_mode)
        self.assertEqual(settings.monster_profile.health, 20)
        self.assertEqual(settings.monster_look["scale"], 0.1)
        self.assertTrue(settings.monster_look["image"].endswith("rock_monster.png"))
        self.assertTrue(settings.background_spec.image.endswith("mercury.jpeg"))

    def test_behaves_like_overrides_a_registered_level_profile(self):
        from game.model.level_table import LEVEL_TABLE

        original = LEVEL_TABLE[1].get("behaves_like")
        LEVEL_TABLE[1]["behaves_like"] = 2
        try:
            behavior = Settings._behavior_class(1)
            self.assertEqual(behavior.__name__, "FireMonster")
        finally:
            if original is None:
                LEVEL_TABLE[1].pop("behaves_like", None)
            else:
                LEVEL_TABLE[1]["behaves_like"] = original

    def test_apply_level_rejects_invalid_indexes(self):
        settings = Settings()

        with self.assertRaises(IndexError):
            settings.apply_level(-1)
        with self.assertRaises(IndexError):
            settings.apply_level(len(settings.levels))
        with self.assertRaises(TypeError):
            settings.apply_level("1")

    def test_mercury_level_moves_background_and_uses_rock_attack(self):
        settings = Settings()
        settings.apply_level(2)
        screen = pygame.display.set_mode((320, 240))
        hero = SimpleNamespace(rect=pygame.Rect(40, 180, 40, 40))
        monster = SimpleNamespace(rect=pygame.Rect(220, 80, 60, 60))

        self.assertFalse(settings.wave_mode)
        self.assertFalse(settings.background_spec.ground is not None)
        self.assertEqual(settings.background_spec.direction, "left")
        self.assertEqual(settings.background_spec.scroll, "auto")
        self.assertGreater(settings.background_spec.speed, 0)

        attack = RockAttack(settings.monster_profile, screen)
        attack.reset(pygame.time.get_ticks())
        attack.update(monster, hero, pygame.time.get_ticks() + 5000)

        self.assertEqual(len(attack.fires), 1)
        sphere = next(iter(attack.fires))
        self.assertIsInstance(sphere, RockSphere)
        sphere.update()
        self.assertTrue(pygame.Rect(0, 0, 320, 240).colliderect(sphere.rect))

    def test_mercury_meteor_hazards_spawn_and_collide_with_hero(self):
        screen = pygame.display.set_mode((320, 240))
        settings = Settings()
        settings.apply_level(2)
        manager = HazardManager(screen, settings)
        hero = SimpleNamespace(rect=pygame.Rect(150, 100, 40, 40))
        meteor = Meteor(screen.get_rect())
        meteor.rect = hero.rect.copy()
        manager.meteors.add(meteor)
        hits = []

        defeated = manager.update(
            hero,
            lambda: hits.append(True) or False,
            dt=0,
        )

        self.assertFalse(defeated)
        self.assertEqual(len(hits), 1)

    def test_new_level_data_file_is_discovered_without_enabling_disabled_levels(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            (directory / "defaults.json").write_text(
                json.dumps({"hero_lives": 3, "world": "space"}),
                encoding="utf-8",
            )
            (directory / "5.json").write_text(
                json.dumps(
                    {
                        "world": "venus",
                        "behaves_like": 2,
                        "monster_image": "images/monsters/new_boss.png",
                    }
                ),
                encoding="utf-8",
            )
            (directory / "6.json").write_text(
                json.dumps({"enabled": False, "world": "space"}),
                encoding="utf-8",
            )

            defaults, levels = _load_level_data(directory)

        self.assertEqual(defaults["hero_lives"], 3)
        self.assertEqual(list(levels), [5])
        self.assertEqual(levels[5]["world"], "venus")
        self.assertTrue(levels[5]["monster_image"].endswith("new_boss.png"))

    def test_status_shows_lives_without_a_health_bar(self):
        screen = pygame.display.set_mode((320, 240))
        settings = SimpleNamespace(
            infinite_ammo=True,
            levels=[1, 2, 3],
        )
        stats = SimpleNamespace(level=0)
        hero = SimpleNamespace(
            images=SimpleNamespace(
                name="keroro",
                default=pygame.Surface((24, 32), pygame.SRCALPHA),
            ),
            health=3,
            ammo=20,
        )
        status = StatusDisplay(settings, screen, stats, hero)

        status.draw(pygame.Rect(0, 0, 100, 20))

        self.assertFalse(hasattr(status, "health_bar"))


if __name__ == "__main__":
    unittest.main()
