import unittest
from types import SimpleNamespace

from game.controller.event_actions import register_game_event_actions
from game.model.event_logging import log_events
from game.model.event_monitor import EVENT_MONITOR, EventMonitor
from game.model.stats import GameStats


class EventMonitorTests(unittest.TestCase):
    def test_log_aspect_publishes_only_after_the_operation(self):
        order = []

        def on_event(event):
            order.append((event.name, event.details["value"]))

        unsubscribe = EVENT_MONITOR.subscribe("test.finished", on_event)

        @log_events(
            lambda _self, _args, _kwargs, result: [
                ("test.finished", {"value": result})
            ]
        )
        def operation():
            order.append("operation")
            return 42

        try:
            self.assertEqual(operation(), 42)
        finally:
            unsubscribe()

        self.assertEqual(order, ["operation", ("test.finished", 42)])

    def test_observers_receive_immutable_events_and_can_unsubscribe(self):
        monitor = EventMonitor()
        received = []
        unsubscribe = monitor.subscribe("monster.defeated", received.append)

        monitor.publish("monster.defeated", {"monster": "Monster"})

        event = received[0]
        self.assertEqual(event.name, "monster.defeated")
        self.assertEqual(event.details["monster"], "Monster")
        with self.assertRaises(TypeError):
            event.details["monster"] = "changed"

        unsubscribe()
        monitor.publish("monster.defeated", {"monster": "Other"})
        self.assertEqual(len(received), 1)

    def test_monster_defeat_action_updates_stats_and_notifies_hud(self):
        stats = GameStats(
            SimpleNamespace(),
            SimpleNamespace(load=lambda: 0),
        )

        class HUD:
            def __init__(self):
                self.notifications = []

            def show_notification(self, text):
                self.notifications.append(text)

        hud = HUD()
        monitor = EventMonitor()
        unsubscribe = register_game_event_actions(monitor, stats, hud)

        monitor.publish("monster.defeated", {"monster": "Monster"})

        self.assertEqual(stats.monsters_defeated, 1)
        self.assertEqual(hud.notifications, ["Monster defeated!"])

        stats.reset_stats()
        self.assertEqual(stats.monsters_defeated, 0)
        unsubscribe()


if __name__ == "__main__":
    unittest.main()
