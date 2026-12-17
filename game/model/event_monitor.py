from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class GameEvent:
    name: str
    details: Mapping[str, object]


EventHandler = Callable[[GameEvent], None]


class EventMonitor:
    """Dispatch immutable event records to interested observers."""

    def __init__(self):
        self._handlers: dict[str, list[EventHandler]] = {}

    def subscribe(self, event_name: str, handler: EventHandler) -> Callable[[], None]:
        handlers = self._handlers.setdefault(event_name, [])
        if handler not in handlers:
            handlers.append(handler)

        def unsubscribe() -> None:
            self.unsubscribe(event_name, handler)

        return unsubscribe

    def unsubscribe(self, event_name: str, handler: EventHandler) -> None:
        handlers = self._handlers.get(event_name)
        if handlers is None:
            return
        try:
            handlers.remove(handler)
        except ValueError:
            return
        if not handlers:
            del self._handlers[event_name]

    def publish(self, event_name: str, details: Mapping[str, object]) -> None:
        event = GameEvent(event_name, MappingProxyType(dict(details)))
        for handler in tuple(self._handlers.get(event_name, ())):
            handler(event)


EVENT_MONITOR = EventMonitor()
