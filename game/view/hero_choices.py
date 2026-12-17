"""The heroes the player can choose from before the game starts.

Two characters:
    Gero    -> the red hero of the game (set "keroro" in theme.HERO_SETS:
               stop.png, fire.png, left.png, right.png, up.png)
    Doro    -> the pictures doro1.png ... doro5.png: these are the MOVES
               (poses) of Doro, not 5 different heroes.

Put the 5 Dororo pictures in:  resources/images/hero/
If they are missing, the selection screen is not shown and Gero is used.
"""

from game.view.theme import resource

# (name of the set, name shown on the screen). The order = the order of the choice.
CHOICES = [
    ("keroro", "Gero"),
    ("dororo", "Doro"),
]

# Doro's poses: doro2 is the sword swing; other images match movement keys.
DORORO_SET = {
    "stop":  resource("images", "hero", "doro1.png"),   # nothing is pressed
    "fire":  resource("images", "hero", "doro2.png"),   # sword attack
    "left":  resource("images", "hero", "doro4.png"),   # left arrow
    "up":    resource("images", "hero", "doro3.png"),   # up arrow (flying)
    "right": resource("images", "hero", "doro5.png"),   # right arrow
}

# Hero sets that are added to theme.HERO_SETS (Giroro is already there).
CHOICE_SETS = {
    "dororo": DORORO_SET,
}

PREVIEW_HEIGHT = 150      # height of the big picture on the selection screen