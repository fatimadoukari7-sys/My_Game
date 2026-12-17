from game.view import theme
from game.view.health_bar import HealthBar


class MonsterBarDisplay:
    """Draws a health bar above EVERY living monster and follows it.

    Knows where to put the bars, not how to draw them."""

    def __init__(self, screen, stats, monster):
        self.stats = stats
        self.monster = monster
        self.bar = HealthBar(screen, 0, 0, theme.MONSTER_BAR_WIDTH)

    def draw(self, anchor_rect):
        """anchor_rect is not used any more: the bars follow the monsters."""
        if self.stats.state != "playing":
            return
        screen_rect = self.bar.screen.get_rect()
        for member in self.monster.living():
            if not screen_rect.colliderect(member.rect):
                continue                      # still walking in from outside
            self.bar.rect.centerx = member.rect.centerx
            self.bar.rect.bottom = member.rect.top - 8
            self.bar.rect.clamp_ip(screen_rect)      # stay on the screen
            self.bar.draw(member.health, member.max_health)