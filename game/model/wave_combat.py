import pygame

from game.model.event_logging import log_events
from game.model.performance import measure_performance


def _wave_defeat_events(_instance, args, _kwargs, _result):
    enemy = args[0]
    return [
        ("monster.hit", {"monster": type(enemy).__name__}),
        ("monster.defeated", {"monster": type(enemy).__name__}),
    ]


class WaveCombat:
    """Wave-mode collisions: bullets kill flying monsters, monsters hurt the hero.

    It is the wave-mode counterpart to CombatSystem.
    """

    def __init__(self, stats, flow, hero, bullets, waves):
        self.stats = stats
        self.flow = flow
        self.hero = hero
        self.bullets = bullets
        self.waves = waves

    @measure_performance("wave_combat.update", report_every=60)
    def update(self):
        self._update_bullets()
        if self.stats.state != "playing":
            return
        self.waves.update()
        self._update_hero_hits()

    def _update_bullets(self):
        self.bullets.update()
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        for enemy in self.waves.enemies.copy():
            if pygame.sprite.spritecollide(enemy, self.bullets, True):
                self._kill_enemy(enemy)
                if self.waves.complete:         # the goal is reached: the hero wins
                    self.bullets.empty()
                    self.waves.enemies.empty()
                    self.flow.win_game()
                    return

        for slash in self.hero.sword_slashes:
            for enemy in self.waves.enemies.copy():
                if slash.can_hit(enemy) and slash.rect.colliderect(enemy.rect):
                    slash.register_hit(enemy)
                    self._kill_enemy(enemy)
                    if self.waves.complete:
                        self.bullets.empty()
                        self.waves.enemies.empty()
                        self.flow.win_game()
                        return

    @log_events(_wave_defeat_events)
    def _kill_enemy(self, enemy):
        enemy.kill()
        self.waves.add_kill()
        self.flow.add_points(self.waves.points_per_kill)

    def _update_hero_hits(self):
        crashed = pygame.sprite.spritecollide(
            self.hero, self.waves.enemies, True, pygame.sprite.collide_rect)
        for _ in crashed:
            if self.hero.take_damage() and self.hero.health <= 0:
                self.flow.lose_game()
                return