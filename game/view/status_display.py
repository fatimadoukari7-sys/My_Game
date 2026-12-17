import pygame.font
import pygame.transform

from game.view import theme
from game.view.colors import RED, TEXT_COLOR


class StatusDisplay:
    """Draws remaining hero lives, ammo and the level number."""

    def __init__(self, settings, screen, stats, hero):
        self.screen = screen
        self.screen_rect = screen.get_rect()
        self.settings = settings
        self.stats = stats
        self.hero = hero
        self.font = pygame.font.SysFont(None, theme.FONT_SMALL)

        self.heart_set = None
        self.heart = None
        self._update_heart()

    def _update_heart(self):
        name = self.hero.images.name
        if name == self.heart_set:
            return
        size = theme.HEART_HEIGHT
        w, h = self.hero.images.default.get_size()
        self.heart = pygame.transform.smoothscale(
            self.hero.images.default, (max(1, int(w * size / h)), size))
        self.heart_set = name

    def draw(self, anchor_rect):
        self._update_heart()
        self._draw_hearts()
        self._draw_level()
        self._draw_ammo(anchor_rect)

    def _draw_hearts(self):
        y_pos = 12
        for i in range(max(self.hero.health, 0)):
            self.screen.blit(self.heart, (12 + i * 35, y_pos))

    def _draw_level(self):
        y_pos = 12 + theme.HEART_HEIGHT + 8
        text = theme.TEXTS["level"].format(
            self.stats.level + 1, len(self.settings.levels))
        self.screen.blit(self.font.render(text, True, TEXT_COLOR), (12, y_pos))

    def _draw_ammo(self, anchor_rect):
        if self.settings.infinite_ammo:
            return
        ammo = self.hero.ammo
        color = RED if ammo < 3 else TEXT_COLOR
        image = self.font.render(theme.TEXTS["ammo"].format(ammo), True, color)
        rect = image.get_rect()
        rect.right = self.screen_rect.right - 20
        rect.top = anchor_rect.bottom + 10
        self.screen.blit(image, rect)