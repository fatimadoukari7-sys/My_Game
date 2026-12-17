import logging
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from time import perf_counter_ns
from typing import ParamSpec, TypeVar


PERFORMANCE_LOGGER = logging.getLogger("game.performance")
P = ParamSpec("P")
R = TypeVar("R")


def measure_performance(
    operation: str,
    *,
    report_every: int = 1,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Measure a method and log average and maximum duration periodically."""
    if report_every < 1:
        raise ValueError("report_every must be at least 1")

    def decorate(method: Callable[P, R]) -> Callable[P, R]:
        calls = 0
        total_ns = 0
        maximum_ns = 0

        @wraps(method)
        def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
            nonlocal calls, total_ns, maximum_ns
            started_at = perf_counter_ns()
            try:
                return method(*args, **kwargs)
            finally:
                elapsed_ns = perf_counter_ns() - started_at
                calls += 1
                total_ns += elapsed_ns
                maximum_ns = max(maximum_ns, elapsed_ns)
                if calls == report_every:
                    PERFORMANCE_LOGGER.info(
                        "%s calls=%d average_ms=%.3f max_ms=%.3f",
                        operation,
                        calls,
                        total_ns / calls / 1_000_000,
                        maximum_ns / 1_000_000,
                    )
                    calls = 0
                    total_ns = 0
                    maximum_ns = 0

        return wrapped

    return decorate


def configure_performance_logging(
    log_file: str | Path = "game_performance.log",
) -> None:
    """Write timing summaries to a dedicated file."""
    path = str(Path(log_file).resolve())
    if any(
        isinstance(handler, logging.FileHandler)
        and handler.baseFilename == path
        for handler in PERFORMANCE_LOGGER.handlers
    ):
        return

    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    PERFORMANCE_LOGGER.addHandler(handler)
    PERFORMANCE_LOGGER.setLevel(logging.INFO)
    PERFORMANCE_LOGGER.propagate = False
