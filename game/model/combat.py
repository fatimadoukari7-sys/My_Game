import pygame

from game.model.event_logging import log_events
from game.model.performance import measure_performance


def _damage_events(_instance, args, kwargs, defeated):
    member = args[0]
    attack = args[1] if len(args) > 1 else kwargs.get("attack", 1)
    events = [
        ("monster.hit", {"monster": type(member).__name__, "damage": attack})
    ]
    if defeated:
        events.append(("monster.defeated", {"monster": type(member).__name__}))
    return events


class CombatSystem:
    """Moves bullets and checks every collision between the game objects.

    Single-monster encounters (or groups created by splitting). Wave-mode
    encounters are handled by WaveCombat.
    """

    def __init__(self, stats, flow, hero, monster, bullets):
        self.stats = stats
        self.flow = flow
        self.hero = hero
        self.monster = monster          # the leader: it knows its clones
        self.bullets = bullets

    @measure_performance("combat.update_bullets", report_every=60)
    def update_bullets(self):
        self.bullets.update()

        for bullet in self.bullets.copy():
            if bullet.is_off_screen():
                self.bullets.remove(bullet)

        # Bullets that hit a monster disappear and take away its health.
        for member in self.monster.living():
            hits = pygame.sprite.spritecollide(member, self.bullets, True)
            if not hits:
                continue

            # Points for every bullet that hit (the score goes up while playing).
            points = getattr(self.flow.settings, "hit_points", 10)
            self.flow.add_points(len(hits) * points)

            self._damage_monster(member, len(hits))
            if member.is_dead:
                member.fires.empty()

        for slash in self.hero.sword_slashes:
            for member in self.monster.living():
                if slash.can_hit(member) and slash.rect.colliderect(member.rect):
                    slash.register_hit(member)
                    self._damage_monster(member)
                    self.flow.add_points(getattr(self.flow.settings, "hit_points", 10))
                    if member.is_dead:
                        member.fires.empty()

        # Every monster is dead: the hero wins.
        if self.monster.squad_defeated:
            self.bullets.empty()
            for member in self.monster.members():
                member.fires.empty()
            self.flow.win_game()

    @log_events(_damage_events)
    def _damage_monster(self, member, attack=1):
        was_alive = not member.is_dead
        member.take_damage(attack)
        return was_alive and member.is_dead

    @measure_performance("combat.update_monster", report_every=60)
    def update_monster(self):
        for member in self.monster.living():
            member.update(self.bullets, self.hero)

            # The monster touched the hero.
            if pygame.sprite.collide_rect(self.hero, member):
                if self.hero_hit():
                    return

            # A fireball hit the hero.
            for fire in member.fires.copy():
                if pygame.sprite.collide_rect(self.hero, fire):
                    fire.kill()
                    if self.hero_hit():
                        return

    def hero_hit(self):
        if self.hero.take_damage() and self.hero.health <= 0:
            self.flow.lose_game()
            return True
        return False