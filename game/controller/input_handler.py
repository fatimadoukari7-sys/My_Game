import sys

import pygame


class InputHandler:
    """Reads keyboard and mouse events and calls the right object."""

    def __init__(self, stats, hero, flow, shooter, play_button, background=None,
                 selector=None, selection=None, tutorial=None):
        self.stats = stats
        self.hero = hero
        self.flow = flow
        self.shooter = shooter
        self.play_button = play_button
        self.background = background
        self.selector = selector      # the hero selection (before a new game)
        self.selection = selection
        self.tutorial = tutorial

    # The keys that move the background: right arrow and the > key.
    SCROLL_KEYS = (pygame.K_RIGHT, pygame.K_PERIOD, pygame.K_GREATER)

    def process(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
            elif event.type == pygame.KEYDOWN:
                self._keydown(event)
            elif event.type == pygame.KEYUP:
                self._keyup(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._mouse_down(event)

    def _keydown(self, event):
        hero = self.hero

        if self.tutorial and self.tutorial.active:
            if event.key == pygame.K_ESCAPE:
                self.tutorial.finish()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.tutorial.advance()
            elif event.key == pygame.K_q:
                self._quit()
            elif event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            return

        # Hero selection screen: the arrows change the hero picture.
        if self.selector and self.selector.active:
            if event.key == pygame.K_LEFT:
                self.selector.previous()
            elif event.key == pygame.K_RIGHT:
                self.selector.next()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.selector.confirm()
                self.flow.start_game()
            elif event.key == pygame.K_q:
                self._quit()
            elif event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            return

        if self.background and (event.key in self.SCROLL_KEYS
                                or event.unicode == ">"):
            self.background.moving = True
        if event.key == pygame.K_RIGHT:
            hero.moving_right = True
        elif event.key == pygame.K_LEFT:
            hero.moving_left = True
        elif event.key == pygame.K_UP:
            hero.moving_up = True
        elif event.key == pygame.K_DOWN:
            hero.moving_down = True
        elif event.key == pygame.K_SPACE:
            self.shooter.fire()
        elif (event.key in (pygame.K_p, pygame.K_RETURN, pygame.K_KP_ENTER)
              and self.stats.state != "playing"):
            self._press_play()
        elif event.key in (pygame.K_F11, pygame.K_f):
            pygame.display.toggle_fullscreen()
        elif event.key == pygame.K_q:
            self._quit()

    def _keyup(self, event):
        if self.tutorial and self.tutorial.active:
            return
        hero = self.hero
        if self.background and event.key in self.SCROLL_KEYS:
            self.background.moving = False
        if event.key == pygame.K_RIGHT:
            hero.moving_right = False
        elif event.key == pygame.K_LEFT:
            hero.moving_left = False
        elif event.key == pygame.K_UP:
            hero.moving_up = False
        elif event.key == pygame.K_DOWN:
            hero.moving_down = False
        elif event.key == pygame.K_SPACE:
            hero.stop_fire()

    def _mouse_down(self, event):
        if self.tutorial and self.tutorial.active:
            if self.tutorial.next_rect.collidepoint(event.pos):
                self.tutorial.advance()
            elif self.tutorial.skip_rect.collidepoint(event.pos):
                self.tutorial.finish()
            return
        if self.selector and self.selector.active:
            if self.selection and self.selection.handle_event(event):
                self.flow.start_game()
            return
        if (self.stats.state != "playing"
                and self.play_button.rect.collidepoint(event.pos)):
            self._press_play()

    def _press_play(self):
        """Start (or continue). A new game first takes the chosen hero."""
        if self.selector and self.selector.active:
            self.selector.confirm()
        if self.stats.state == "level_complete":
            return
        self.flow.start_game()

    def _quit(self):
        self.flow.save_high_score()
        sys.exit()