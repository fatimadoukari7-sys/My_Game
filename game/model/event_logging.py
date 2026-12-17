import logging
from collections.abc import Callable, Iterable, Mapping
from functools import wraps
from pathlib import Path
from typing import Any, ParamSpec, TypeVar

from game.model.event_monitor import EVENT_MONITOR


EVENT_LOGGER = logging.getLogger("game.events")
P = ParamSpec("P")
R = TypeVar("R")
EventRecord = tuple[str, Mapping[str, object]]
EventFactory = Callable[
    [Any, tuple[Any, ...], dict[str, Any], Any], Iterable[EventRecord]
]


def log_events(
    event_factory: EventFactory,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Log the event records produced after a successful service operation."""
    def decorate(method: Callable[P, R]) -> Callable[P, R]:
        @wraps(method)
        def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
            result = method(*args, **kwargs)
            instance = args[0] if args else None
            for name, details in event_factory(
                instance, args[1:], kwargs, result
            ):
                fields = " ".join(
                    "{}={!r}".format(key, value)
                    for key, value in details.items()
                )
                EVENT_LOGGER.info("%s%s", name, " " + fields if fields else "")
                EVENT_MONITOR.publish(name, details)
            return result

        return wrapped

    return decorate


def configure_event_logging(log_file: str | Path = "game_events.log") -> None:
    """Write gameplay events to a file without configuring other loggers."""
    path = str(Path(log_file).resolve())
    if any(
        isinstance(handler, logging.FileHandler)
        and handler.baseFilename == path
        for handler in EVENT_LOGGER.handlers
    ):
        return

    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    EVENT_LOGGER.addHandler(handler)
    EVENT_LOGGER.setLevel(logging.INFO)
    EVENT_LOGGER.propagate = False
