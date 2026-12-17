from game.model.monster_profile import MonsterProfile, register
from game.model.abilities.fire_attack import FireAttack
from game.model.damage.damage_strategy import NormalDamage


@register
class FireMonster(MonsterProfile):
    """المستوى 2: وحش ناري لا يتضاعف، يتحرك على الأرض ويطير عشوائياً، وتنقص صحته عند إصابته."""

    level = 2
    health = 10
    speed = 3.5
    chase_speed = 5.0
    dodge_chance = 0.25
    ammo = 30
    infinite_ammo = True
    split_into = 1          # لا يتضاعف أبداً
    fire_speed = 3.5
    fire_interval = 2200

    image = "images/monster_lev2.png"
    scale = 0.25

    def make_ability(self, screen):
        return FireAttack(self, screen)

    def make_damage_strategy(self):
        return NormalDamage()