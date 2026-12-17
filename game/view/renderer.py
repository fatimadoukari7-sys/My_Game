import pygame

from game.view import theme


class ScrollingBackground:
    """The background of the current world, scrolling without visible edges.

    The picture is repeated as a mirrored strip (picture, flipped picture),
    so where two copies meet there is never a visible seam.

    The world decides (BackgroundSpec):
        scroll = "auto"  -> always moving (space, exactly like the original)
        scroll = "key"   -> moves only while `moving` is True (> / right arrow)
        direction        -> "down", "up", "left" or "right"
    """

    def __init__(self, screen, spec):
        self.screen = screen
        self.moving = False
        self.offset = 0
        self.set_world(spec)

    def set_world(self, spec):
        """Change the picture when a new level (world) starts."""
        self.spec = spec
        self.vertical = spec.direction in ("down", "up")
        # "down" and "right" make the offset grow, "up" and "left" shrink it.
        self.step = spec.speed if spec.direction in ("down", "right") \
            else -spec.speed
        self.strip = self._make_strip(self._load(spec))
        self.period = self.strip.get_height() if self.vertical \
            else self.strip.get_width()
        self.offset = 0

    def _load(self, spec):
        size = self.screen.get_size()
        try:
            image = pygame.image.load(spec.image).convert()
            if image.get_size() != size:
                image = pygame.transform.smoothscale(image, size)
            return image
        except (pygame.error, FileNotFoundError):
            print("Background: could not load '%s' - using a plain color."
                  % spec.image)
            image = pygame.Surface(size).convert()
            image.fill(spec.fallback_color)
            return image

    def _make_strip(self, image):
        """The picture followed by its mirror image (a seamless loop)."""
        width, height = image.get_size()
        if self.vertical:
            strip = pygame.Surface((width, height * 2)).convert()
            strip.blit(image, (0, 0))
            strip.blit(pygame.transform.flip(image, False, True), (0, height))
        else:
            strip = pygame.Surface((width * 2, height)).convert()
            strip.blit(image, (0, 0))
            strip.blit(pygame.transform.flip(image, True, False), (width, 0))
        return strip

    def draw(self):
        if self.spec.scroll == "auto" or self.moving:
            self.offset = (self.offset + self.step) % self.period

        if self.vertical:
            self.screen.blit(self.strip, (0, self.offset))
            self.screen.blit(self.strip, (0, self.offset - self.period))
        else:
            self.screen.blit(self.strip, (self.offset, 0))
            self.screen.blit(self.strip, (self.offset - self.period, 0))


class Renderer:
    """Draws EVERYTHING on the screen, once per frame (the View).

    The game objects (Hero, Monster, Bullet, MonsterFire) only hold
    position, health and movement. How they look is decided here and in theme.py.
    """

    def __init__(self, screen, stats, background, hud, hero, monster,
                 bullets, play_button, waves=None, selection=None,
                 hazards=None, tutorial=None):
        self.selection = selection  # the hero selection screen, optional
        self.waves = waves          # optional wave-mode encounters
        self.hazards = hazards
        self.tutorial = tutorial
        self.screen = screen
        self.stats = stats
        self.background = background
        self.hud = hud
        self.hero = hero
        self.monster = monster
        self.bullets = bullets
        self.play_button = play_button

        self.bullet_picture = self._load_bullet_picture()
        self.tutorial_title_font = pygame.font.SysFont(None, 30)
        self.tutorial_text_font = pygame.font.SysFont(None, 26)
        self.tutorial_button_font = pygame.font.SysFont(None, 22)

    # ------------------------------------------------------------------
    # The frame
    # ------------------------------------------------------------------
    def draw(self):
        self.background.draw()

        if self.hazards and self.stats.state == "playing":
            self.hazards.draw(
                theme.ACID_RAIN_COLOR,
                theme.VOLCANO_COLOR,
                theme.METEOR_COLOR,
                theme.METEOR_CORE_COLOR,
            )

        selecting = self.selection and self.selection.selector.active
        if selecting:
            self.selection.draw()
            pygame.display.flip()
            return

        for bullet in self.bullets.sprites():
            self._draw_bullet(bullet)
        for member in self.monster.members():         # the monster and its clones
            for fire in member.fires.sprites():
                self._draw_fireball(fire)

        self._draw_sprite(self.hero)
        for slash in getattr(self.hero, "sword_slashes", ()):
            self._draw_sword_slash(slash)
        if self.waves and self.waves.active:
            for enemy in self.waves.enemies.sprites():
                self._draw_sprite(enemy)
        else:
            for member in self.monster.living():            # levels 1-2
                self._draw_sprite(member)
        self.hud.show()
        if self.tutorial and self.tutorial.active:
            self._draw_tutorial()
        if self.stats.state not in ("playing", "level_complete", "tutorial"):
            self.play_button.draw_button()

        pygame.display.flip()

    def _draw_tutorial(self):
        tutorial = self.tutorial
        panel = pygame.Surface(tutorial.panel_rect.size, pygame.SRCALPHA)
        panel.fill((8, 14, 30, 225))
        self.screen.blit(panel, tutorial.panel_rect)
        pygame.draw.rect(
            self.screen,
            (100, 175, 255),
            tutorial.panel_rect,
            width=2,
            border_radius=12,
        )

        title = self.tutorial_title_font.render(
            "%s - Step %d/%d"
            % (tutorial.title, tutorial.step_index + 1, len(tutorial.steps)),
            True,
            (255, 255, 255),
        )
        self.screen.blit(title, (tutorial.panel_rect.x + 16, tutorial.panel_rect.y + 12))

        step_text = tutorial.current_step["text"]
        lines = self._wrap_tutorial_text(
            step_text,
            self.tutorial_text_font,
            tutorial.panel_rect.width - 32,
        )
        for line_index, line in enumerate(lines[:2]):
            text = self.tutorial_text_font.render(line, True, (220, 232, 250))
            self.screen.blit(
                text,
                (
                    tutorial.panel_rect.x + 16,
                    tutorial.panel_rect.y + 48 + line_index * 25,
                ),
            )

        self._draw_tutorial_button(tutorial.next_rect, "Next", (45, 115, 195))
        self._draw_tutorial_button(tutorial.skip_rect, "Skip", (145, 65, 75))

    def _draw_tutorial_button(self, rect, label, color):
        pygame.draw.rect(self.screen, color, rect, border_radius=7)
        text = self.tutorial_button_font.render(label, True, (255, 255, 255))
        self.screen.blit(text, text.get_rect(center=rect.center))

    def _wrap_tutorial_text(self, text, font, max_width):
        lines = []
        current = ""
        for word in text.split():
            candidate = f"{current} {word}".strip()
            if current and font.size(candidate)[0] > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines

    # ------------------------------------------------------------------
    # How each object looks
    # ------------------------------------------------------------------
    def _draw_sprite(self, sprite):
        """The hero and the monster: their current picture at their position."""
        self.screen.blit(sprite.image, sprite.rect)

    def _draw_bullet(self, bullet):
        """A picture if theme.BULLET_IMAGE is set, otherwise a colored ball."""
        if self.bullet_picture:
            self.screen.blit(self.bullet_picture, bullet.rect)
        else:
            pygame.draw.ellipse(self.screen, bullet.color, bullet.rect)

    def _draw_fireball(self, fire):
        if getattr(fire, "is_rock_sphere", False):
            pygame.draw.circle(
                self.screen,
                (105, 112, 108),
                fire.rect.center,
                max(4, fire.rect.width // 2),
            )
            pygame.draw.circle(
                self.screen,
                (190, 205, 190),
                (fire.rect.centerx - 3, fire.rect.centery - 3),
                max(2, fire.rect.width // 7),
            )
            return
        pygame.draw.ellipse(self.screen, theme.FIREBALL_OUTER_COLOR, fire.rect)
        pygame.draw.ellipse(self.screen, theme.FIREBALL_INNER_COLOR,
                            fire.rect.inflate(-10, -10))

    def _draw_sword_slash(self, slash):
        pygame.draw.line(self.screen, (35, 155, 255), slash.start, slash.end, 12)
        pygame.draw.line(self.screen, (225, 250, 255), slash.start, slash.end, 4)
        pygame.draw.circle(self.screen, (255, 255, 255), slash.end, 5)

    @staticmethod
    def _load_bullet_picture():
        """The bullet picture from the theme, or None (draw a ball)."""
        if not theme.BULLET_IMAGE:
            return None
        try:
            image = pygame.image.load(theme.BULLET_IMAGE).convert_alpha()
            return pygame.transform.smoothscale(image, theme.BULLET_SIZE)
        except (pygame.error, FileNotFoundError) as error:
            print("Renderer: could not load '%s' (%s)" % (theme.BULLET_IMAGE, error))
            return None