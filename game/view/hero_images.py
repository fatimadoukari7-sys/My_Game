import pygame

from game.view import theme
from game.view.hero_choices import CHOICES, CHOICE_SETS, PREVIEW_HEIGHT


class HeroImages:
    """Loads the hero pictures (every set of theme.HERO_SETS and the
    Dororo set of hero_choices.py) and chooses which one to show.

    use(name) switches the hero look; the level table says which set a
    level uses, unless the player chose his own hero (choose_hero): then
    the chosen hero is used in every level.
    """

    def __init__(self):
        self.height = theme.HERO_HEIGHT
        all_sets = dict(theme.HERO_SETS)
        all_sets.update(CHOICE_SETS)
        self.sets = {name: self._load_set(paths)
                     for name, paths in all_sets.items()}
        self.name = theme.HERO_DEFAULT_SET
        self.chosen = None          # the hero chosen by the player (or None)

        # For the selection screen: the name shown for each hero, and a big
        # picture of it (None = its picture file is missing).
        self.labels = dict(CHOICES)
        self.previews = {}
        for name, _label in CHOICES:
            path = all_sets.get(name, {}).get("stop")
            self.previews[name] = (self._load(path, PREVIEW_HEIGHT, quiet=True)
                                   if path else None)

    # ------------------------------------------------------------------
    def available_choices(self):
        """Names of the heroes whose pictures exist, in the order of CHOICES."""
        return [name for name, image in self.previews.items() if image is not None]

    def choose_hero(self, name):
        """The player's hero: it is used in every level."""
        self.chosen = name if name in self.sets else None
        if self.chosen:
            self.name = self.chosen

    def use(self, name):
        """Switch to another set of pictures (unknown name: keep the current)."""
        if self.chosen:             # the player's hero wins over the level's set
            name = self.chosen
        if name in self.sets:
            self.name = name
        else:
            print("HeroImages: no hero set called '%s'" % name)

    @property
    def pictures(self):
        return self.sets[self.name]

    @property
    def default(self):
        return self.pictures['stop']

    # ------------------------------------------------------------------
    def _load(self, path, height=None, quiet=False):
        """Load one picture scaled to a height, or None if it cannot be loaded."""
        height = height or self.height
        try:
            raw = pygame.image.load(path).convert_alpha()
        except (pygame.error, FileNotFoundError) as error:
            if not quiet:
                print("HeroImages: could not load '%s' (%s)" % (path, error))
            return None
        w, h = raw.get_size()
        return pygame.transform.smoothscale(
            raw, (max(1, int(w * height / h)), height))

    def _load_set(self, paths):
        pictures = {name: self._load(path) for name, path in paths.items()}

        if pictures.get('stop') is None:    # safety net: the game still runs
            fallback = pygame.Surface((60, self.height), pygame.SRCALPHA)
            pygame.draw.ellipse(fallback, theme.HERO_FALLBACK_COLOR,
                                fallback.get_rect())
            pictures['stop'] = fallback

        for pose in ('fire', 'left', 'right', 'up'):   # a missing picture -> stop
            if pictures.get(pose) is None:
                pictures[pose] = pictures['stop']
        return pictures

    def choose(self, hero, now):
        """Choose the picture: fire > right > left > up > stop."""
        if hero.firing or now < hero.fire_until:
            name = 'fire'
        elif hero.moving_right and not hero.moving_left:
            name = 'right'
        elif hero.moving_left and not hero.moving_right:
            name = 'left'
        elif hero.moving_up and not hero.moving_down:
            name = 'up'
        else:
            name = 'stop'
        return self.pictures[name]