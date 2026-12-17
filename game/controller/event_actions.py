from collections.abc import Callable

from game.model.event_monitor import EventMonitor, GameEvent
from game.model.stats import GameStats
from game.view.hud import HUD


def register_game_event_actions(
    event_monitor: EventMonitor,
    stats: GameStats,
    hud: HUD,
) -> Callable[[], None]:
    """Attach UI and statistics reactions to gameplay events."""
    def on_monster_defeated(event: GameEvent) -> None:
        stats.monsters_defeated += 1
        monster = event.details.get("monster", "Monster")
        hud.show_notification("{} defeated!".format(monster))

    return event_monitor.subscribe("monster.defeated", on_monster_defeated)
