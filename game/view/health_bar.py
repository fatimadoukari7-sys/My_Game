import pygame


class HealthBar:
    """شريط حياة البطل ثابت في الشاشة عبر جميع المستويات."""

    def __init__(
        self,
        screen: pygame.Surface | None = None,
        x: int = 20,
        y: int = 20,
        width: int = 220,
        height: int = 22,
        max_hp: int = 100,
        left: int | None = None,
        top: int | None = None,
        **kwargs,
    ) -> None:
        self.screen = screen
        pos_x = left if left is not None else x
        pos_y = top if top is not None else y
        self.rect = pygame.Rect(int(pos_x), int(pos_y), int(width), int(height))
        self.max_hp = max(1, int(max_hp))
        self.current_hp = max(0, int(max_hp))
        self.extra = kwargs

    def set_hp(self, hp: int, max_hp: int | None = None) -> None:
        if max_hp is not None and max_hp > 0:
            self.max_hp = int(max_hp)
        self.current_hp = max(0, min(self.max_hp, int(hp)))

    def update(self, hp: int | None = None, max_hp: int | None = None) -> None:
        if hp is not None:
            self.set_hp(hp, max_hp)

    def draw(
        self,
        arg1: pygame.Surface | int | float | None = None,
        arg2: int | float | None = None,
        arg3: int | float | None = None,
        surface: pygame.Surface | None = None,
    ) -> None:
        if isinstance(arg1, pygame.Surface):
            target = arg1
            hp = arg2
            max_hp = arg3
        else:
            target = surface if surface is not None else (self.screen or pygame.display.get_surface())
            hp = arg1
            max_hp = arg2

        if not isinstance(target, pygame.Surface):
            return

        if hp is not None or max_hp is not None:
            self.set_hp(
                int(hp) if hp is not None else self.current_hp,
                int(max_hp) if max_hp is not None else self.max_hp,
            )

        pygame.draw.rect(target, (25, 25, 35), self.rect.inflate(4, 4), border_radius=6)
        pygame.draw.rect(target, (55, 55, 70), self.rect, border_radius=5)

        ratio = self.current_hp / self.max_hp
        fill_width = int(self.rect.width * ratio)
        if fill_width > 0:
            if ratio > 0.5:
                color = (46, 204, 113)
            elif ratio > 0.25:
                color = (241, 196, 15)
            else:
                color = (231, 76, 60)
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)
            pygame.draw.rect(target, color, fill_rect, border_radius=5)

        pygame.draw.rect(target, (235, 240, 245), self.rect, width=2, border_radius=5)