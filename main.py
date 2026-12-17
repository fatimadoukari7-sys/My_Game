import pygame
from pygame.sprite import Group

from game.view import theme
from game.model.settings import Settings
from game.model.high_score_storage import HighScoreStorage
from game.model.stats import GameStats
from game.view.hero_images import HeroImages
from game.view.hero_select_display import HeroSelectDisplay
from game.model.hero_selector import HeroSelector
from game.model.hero import Hero
from game.model.monster import Monster
from game.view.button import Button
from game.view.hud import HUD
from game.model.game_flow import GameFlow
from game.model.event_logging import configure_event_logging
from game.model.event_monitor import EVENT_MONITOR
from game.model.performance import configure_performance_logging
from game.model.shooter import Shooter
from game.controller.input_handler import InputHandler
from game.model.combat import CombatSystem
from game.view.renderer import Renderer, ScrollingBackground
from game.model.wave_manager import WaveManager
from game.model.wave_combat import WaveCombat
from game.model.hazards import HazardManager
from game.view.transition_video import TransitionVideo
from game.model.tutorial_demo import TutorialDemo
from game.controller.event_actions import register_game_event_actions


def create_screen(settings, background_size):
    """The game is drawn at the background size and pygame scales it."""
    try:
        screen = pygame.display.set_mode(
            background_size, pygame.SCALED | pygame.RESIZABLE)
    except pygame.error:
        screen = pygame.display.set_mode(background_size)
    settings.screen_width, settings.screen_height = background_size
    pygame.display.set_caption(theme.WINDOW_CAPTION)
    return screen


def load_shoot_sound():
    try:
        return pygame.mixer.Sound(theme.SHOOT_SOUND)
    except (pygame.error, FileNotFoundError):
        return None


def run_game():
    configure_event_logging()
    configure_performance_logging()
    pygame.init()
    settings = Settings()

    background_image = pygame.image.load(theme.BACKGROUND_IMAGE)
    screen = create_screen(settings, background_image.get_size())
    shoot_sound = load_shoot_sound()

    # Objects.
    storage = HighScoreStorage()
    stats = GameStats(settings, storage)
    hero_images = HeroImages()
    hero = Hero(settings, screen, hero_images)
    monster = Monster(settings, screen)
    bullets = Group()
    play_button = Button(settings, screen)
    waves = WaveManager(settings, screen, hero)      # optional wave-mode levels
    hazards = HazardManager(screen, settings)
    # The background of the first level's world (it changes with the world).
    background = ScrollingBackground(screen, settings.world.create_background())
    hud = HUD(settings, screen, stats, hero, monster, waves)
    register_game_event_actions(EVENT_MONITOR, stats, hud)

    # Systems.
    flow = GameFlow(settings, stats, storage, hud, hero, monster, bullets, waves,
                    background, hazards)
    shooter = Shooter(settings, screen, stats, hero, bullets, shoot_sound)
    tutorial = TutorialDemo(
        theme.TUTORIAL_SCENARIO,
        screen,
        stats,
        hero,
        monster,
        bullets,
        shooter,
    )
    stats.state = "tutorial"
    selector = HeroSelector(stats, hero_images)       # choose the hero first
    select_display = HeroSelectDisplay(
        screen,
        selector,
        hero_images,
        play_button,
        space_bg=background_image,
    )
    inputs = InputHandler(stats, hero, flow, shooter, play_button, background,
                          selector, select_display, tutorial)
    combat = CombatSystem(stats, flow, hero, monster, bullets)
    wave_combat = WaveCombat(stats, flow, hero, bullets, waves)
    renderer = Renderer(screen, stats, background,
                        hud, hero, monster, bullets, play_button, waves,
                        select_display, hazards, tutorial)
    transition_video = TransitionVideo(
        screen,
        theme.LEVEL_WIN_VIDEO,
        theme.VENUS_INTRO_SOUND,
    )
    mercury_intro_video = TransitionVideo(screen, theme.MERCURY_VIDEO)

    clock = pygame.time.Clock()
    while True:
        dt = clock.tick(60) / 1000.0
        previous_state = stats.state
        previous_level = stats.level
        inputs.process()

        entered_new_level = (
            stats.state == "playing"
            and (
                previous_state != "playing"
                or previous_level != stats.level
            )
        )
        if (
            entered_new_level
            and settings.levels[stats.level] == 3
        ):
            renderer.draw()
            mercury_intro_video.play()

        if tutorial.active:
            tutorial.update(dt)
        elif selector.active:
            select_display.update(dt)

        if stats.state == "level_complete" and stats.level == 0:
            transition_video.play()
            flow.press_play()

        if stats.state == "playing":
            hero.update()
            hero_was_defeated = hazards.update(
                hero,
                combat.hero_hit,
                dt,
            )
            if not hero_was_defeated:
                if waves.active:                 # wave-mode levels
                    wave_combat.update()
                else:                            # levels 1-2: one monster
                    combat.update_bullets()
                    if stats.state == "playing":
                        combat.update_monster()

        renderer.draw()


if __name__ == "__main__":
    run_game()