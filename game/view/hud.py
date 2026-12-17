from game.view.score_display import ScoreDisplay
from game.view.status_display import StatusDisplay
from game.view.message_display import MessageDisplay
from game.view.monster_bar_display import MonsterBarDisplay
from game.view.wave_display import WaveDisplay



class HUD:
    """The information panel: puts the display parts together."""

    def __init__(self, settings, screen, stats, hero, monster, waves=None):
        self.stats = stats
        self.waves = waves

        self.score = ScoreDisplay(screen, stats)
        self.status = StatusDisplay(settings, screen, stats, hero)
        self.messages = MessageDisplay(settings, screen, stats, hero)
        self.monster_bar = MonsterBarDisplay(screen, stats, monster)
        self.wave_display = WaveDisplay(screen, stats, waves) if waves else None
        

    def prep_images(self):
        self.score.prep_score()
        self.score.prep_high_score()

    def prep_score(self):
        self.score.prep_score()

    def prep_high_score(self):
        self.score.prep_high_score()

    def show_notification(self, text):
        self.messages.show_notification(text)

    def show(self):
        self.score.draw()
        self.status.draw(self.score.score_rect)
        if self.waves and self.waves.active:
            self.wave_display.draw(self.score.high_score_rect)
        else:
            self.monster_bar.draw(self.score.high_score_rect)
        self.messages.draw()
       # menu / between levels only