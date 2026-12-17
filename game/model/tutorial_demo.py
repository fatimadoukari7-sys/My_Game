import json
from pathlib import Path

import pygame


class TutorialDemo:
    """Runs a file-defined, skippable demonstration before hero selection."""

    ACTIONS = {
        "idle": None,
        "move_left": "moving_left",
        "move_right": "moving_right",
        "move_up": "moving_up",
        "move_down": "moving_down",
        "shoot": None,
    }

    def __init__(self, path, screen, stats, hero, monster, bullets, shooter):
        self.path = Path(path)
        self.screen = screen
        self.stats = stats
        self.hero = hero
        self.monster = monster
        self.bullets = bullets
        self.shooter = shooter

        scenario = self._read_scenario(self.path)
        self.title = scenario.get("title", "Tutorial")
        self.steps = scenario["steps"]
        self.step_index = 0
        self.step_elapsed = 0.0
        self.shoot_elapsed = 0.0
        self.active = True

        width, height = screen.get_size()
        panel_width = min(760, width - 32)
        panel_height = 142
        panel_x = (width - panel_width) // 2
        panel_y = min(110, max(12, height - panel_height - 12))
        self.panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        self.next_rect = pygame.Rect(panel_x + panel_width - 210, panel_y + 96, 92, 34)
        self.skip_rect = pygame.Rect(panel_x + panel_width - 108, panel_y + 96, 92, 34)

    @classmethod
    def _read_scenario(cls, path):
        try:
            with path.open(encoding="utf-8") as file:
                scenario = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid tutorial scenario JSON at {path}: {error}") from error
        except OSError as error:
            raise OSError(f"Could not read tutorial scenario {path}: {error}") from error

        if not isinstance(scenario, dict):
            raise ValueError("Tutorial scenario must be a JSON object")
        if not isinstance(scenario.get("title", "Tutorial"), str):
            raise ValueError("Tutorial scenario title must be a string")
        steps = scenario.get("steps")
        if not isinstance(steps, list) or not steps:
            raise ValueError("Tutorial scenario must contain a non-empty 'steps' list")

        for index, step in enumerate(steps, start=1):
            if not isinstance(step, dict):
                raise ValueError(f"Tutorial step {index} must be a JSON object")
            action = step.get("action")
            if not isinstance(action, str) or action not in cls.ACTIONS:
                raise ValueError(f"Tutorial step {index} has unsupported action {action!r}")
            duration = step.get("duration")
            if (
                not isinstance(duration, (int, float))
                or isinstance(duration, bool)
                or duration <= 0
            ):
                raise ValueError(f"Tutorial step {index} needs a positive duration")
            if not isinstance(step.get("text"), str):
                raise ValueError(f"Tutorial step {index} needs instructional text")
            if action == "shoot":
                interval = step.get("interval", 0.65)
                if (
                    not isinstance(interval, (int, float))
                    or isinstance(interval, bool)
                    or interval <= 0
                ):
                    raise ValueError(f"Tutorial step {index} needs a positive shoot interval")
        return scenario

    @property
    def current_step(self):
        if not self.active:
            return None
        return self.steps[self.step_index]

    def update(self, dt):
        if not self.active:
            return

        step = self.current_step
        self.step_elapsed += max(0.0, dt)
        if self.step_elapsed >= step["duration"]:
            self.advance()
            if not self.active:
                return
            step = self.current_step

        self._set_movement(step["action"])
        if step["action"] == "shoot":
            self.shoot_elapsed += max(0.0, dt)
            interval = step.get("interval", 0.65)
            if self.shoot_elapsed >= interval:
                self.shoot_elapsed %= interval
                self.shooter.fire()
        else:
            self.hero.stop_fire()

        self.hero.update()
        self.bullets.update()
        for bullet in self.bullets.copy():
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
        for member in self.monster.living():
            hits = pygame.sprite.spritecollide(member, self.bullets, True)
            if hits:
                member.take_damage(len(hits))
        self.monster.update(self.bullets, self.hero)

    def _set_movement(self, action):
        for attribute in (
            "moving_left",
            "moving_right",
            "moving_up",
            "moving_down",
        ):
            setattr(self.hero, attribute, self.ACTIONS[action] == attribute)

    def advance(self):
        if not self.active:
            return
        self.step_index += 1
        self.step_elapsed = 0.0
        self.shoot_elapsed = 0.0
        if self.step_index >= len(self.steps):
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        self._set_movement("idle")
        self.hero.stop_fire()
        self.bullets.empty()
        self.hero.reset()
        self.monster.reset()
        self.stats.state = "menu"
        pygame.mouse.set_visible(True)
