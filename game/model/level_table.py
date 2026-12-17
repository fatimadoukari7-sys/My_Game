"""Load level data from game/model/levels/*.json.

Add a numbered JSON file to define a level. Set ``enabled`` to false to keep a
definition available without including it in the active game.
"""

import json
from pathlib import Path, PurePosixPath

from game.view.theme import resource


LEVELS_DIRECTORY = Path(__file__).with_name("levels")


def _read_json(path: Path) -> dict:
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in level data file {path}: {error}") from error
    except OSError as error:
        raise OSError(f"Could not read level data file {path}: {error}") from error

    if not isinstance(data, dict):
        raise ValueError(f"Level data file must contain a JSON object: {path}")
    return data


def _resolve_resource_path(value: str, level_number: int) -> str:
    path = PurePosixPath(value)
    if not path.parts or path.is_absolute() or ".." in path.parts:
        raise ValueError(
            f"Level {level_number}: monster_image must be a relative resource path"
        )
    return resource(*path.parts)


def _load_level_data(directory: Path = LEVELS_DIRECTORY) -> tuple[dict, dict]:
    defaults_path = directory / "defaults.json"
    defaults = _read_json(defaults_path)
    levels = {}

    for path in sorted(directory.glob("*.json")):
        if path.name == "defaults.json":
            continue

        try:
            level_number = int(path.stem)
        except ValueError as error:
            raise ValueError(
                f"Level data file must have a numeric filename: {path.name}"
            ) from error

        row = _read_json(path)
        enabled = row.pop("enabled", True)
        if not isinstance(enabled, bool):
            raise ValueError(
                f"Level {level_number}: 'enabled' must be true or false"
            )
        if not enabled:
            continue

        monster_image = row.get("monster_image")
        if monster_image is not None:
            if not isinstance(monster_image, str):
                raise ValueError(
                    f"Level {level_number}: 'monster_image' must be a string"
                )
            row["monster_image"] = _resolve_resource_path(
                monster_image, level_number
            )
        levels[level_number] = row

    if not levels:
        raise ValueError(f"No enabled level JSON files found in {directory}")

    return defaults, levels


DEFAULTS, LEVEL_TABLE = _load_level_data()
