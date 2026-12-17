HERO_STATS = {
    "keroro": {"name": "Gero", "speed": 85, "power": 80, "agility": 75},
    "dororo": {"name": "Doro", "speed": 95, "power": 75, "agility": 95},
}


class HeroSelector:
    SELECTING_STATES = ("menu", "lost")
    CYCLE_SECONDS = 5.0

    def __init__(self, stats, images):
        self.stats = stats
        self.images = images
        self.names = images.available_choices()
        self.index = 0
        self.rotation_angle = 0.0
        self.elapsed_in_slot = 0.0

    @property
    def active(self):
        return len(self.names) > 1 and self.stats.state in self.SELECTING_STATES

    @property
    def current(self):
        return self.names[self.index]

    @property
    def label(self):
        return self.images.labels[self.current]

    @property
    def current_stats(self):
        return HERO_STATS.get(
            self.current,
            {"name": self.label, "speed": 80, "power": 80, "agility": 80},
        )

    def next(self):
        if self.names:
            self.index = (self.index + 1) % len(self.names)
            self.elapsed_in_slot = 0.0

    def previous(self):
        if self.names:
            self.index = (self.index - 1) % len(self.names)
            self.elapsed_in_slot = 0.0

    def update(self, dt_seconds=1 / 60):
        if self.active:
            self.rotation_angle = (self.rotation_angle + 90.0 * dt_seconds) % 360.0
            self.elapsed_in_slot += dt_seconds
            if self.elapsed_in_slot >= self.CYCLE_SECONDS:
                self.elapsed_in_slot %= self.CYCLE_SECONDS
                self.index = (self.index + 1) % len(self.names)

    def confirm(self):
        if self.names:
            self.images.choose_hero(self.current)