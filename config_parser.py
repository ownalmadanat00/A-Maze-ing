"""Configuration file parser for A-Maze-Ing.

Required keys: WIDTH, HEIGHT, ENTRY, EXIT, OUTPUT_FILE, PERFECT.
Optional key: SEED.
"""

import re
from dataclasses import dataclass


class ConfigError(Exception):
    """Raised when a configuration file is missing or invalid."""


@dataclass
class MazeConfig:
    """Validated maze-generation settings."""

    width: int
    height: int
    entry: tuple[int, int]
    exit_coords: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None


def parse_config(filepath: str) -> MazeConfig:
    """Read and validate a KEY=VALUE configuration file."""
    raw: dict[str, str] = {}
    try:
        with open(filepath, "r", encoding="utf-8") as config_file:
            for line_num, original_line in enumerate(config_file, 1):
                line = original_line.strip()
                if not line or line.startswith("#"):
                    continue
                match = re.fullmatch(r"([A-Za-z_]+)\s*=\s*(.+)", line)
                if not match:
                    raise ConfigError(
                        f"Line {line_num}: expected KEY=VALUE, got {line!r}"
                    )
                key, value = match.groups()
                key = key.upper()
                if key in raw:
                    raise ConfigError(
                        f"Line {line_num}: duplicate configuration key {key}"
                    )
                raw[key] = value.strip()
    except FileNotFoundError as error:
        raise ConfigError(
            f"Configuration file not found: {filepath}"
        ) from error
    except OSError as error:
        raise ConfigError(
            f"Cannot read configuration file: {error}"
        ) from error

    required = {
        "WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"
    }
    missing = sorted(required - raw.keys())
    if missing:
        raise ConfigError(f"Missing required key(s): {', '.join(missing)}")

    try:
        width = int(raw["WIDTH"])
        height = int(raw["HEIGHT"])
        entry = _parse_coords(raw["ENTRY"])
        exit_coords = _parse_coords(raw["EXIT"])
        seed = int(raw["SEED"]) if "SEED" in raw else None
    except ValueError as error:
        raise ConfigError(
            f"Invalid numeric value or coordinate: {error}"
        ) from error

    perfect_raw = raw["PERFECT"].lower()
    if perfect_raw not in {"true", "false"}:
        raise ConfigError("PERFECT must be either True or False")
    output_file = raw["OUTPUT_FILE"]
    if not output_file:
        raise ConfigError("OUTPUT_FILE cannot be empty")

    _validate(width, height, entry, exit_coords)
    return MazeConfig(
        width, height, entry, exit_coords, output_file,
        perfect_raw == "true", seed
    )


def _parse_coords(raw: str) -> tuple[int, int]:
    """Parse a coordinate pair in x,y format."""
    parts = raw.split(",")
    if len(parts) != 2:
        raise ValueError(f"coordinates must use x,y format: {raw!r}")
    return int(parts[0].strip()), int(parts[1].strip())


def _validate(
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_coords: tuple[int, int],
) -> None:
    """Validate dimensions and configured endpoint coordinates."""
    if width < 2 or height < 2:
        raise ConfigError("Maze width and height must both be at least 2")
    if width > 200 or height > 200:
        raise ConfigError("Maze dimensions cannot exceed 200x200")
    for label, point in (("ENTRY", entry), ("EXIT", exit_coords)):
        if not (0 <= point[0] < width and 0 <= point[1] < height):
            raise ConfigError(
                f"{label} {point} is outside maze bounds {width}x{height}"
            )
    if entry == exit_coords:
        raise ConfigError("ENTRY and EXIT must be different cells")
