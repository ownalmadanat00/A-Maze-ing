"""A-Maze-Ing — Maze Generator and Solver.

Usage:
    python3 a_maze_ing.py config.txt
    python3 a_maze_ing.py config.txt --debug
"""

import sys

from config_parser import parse_config, ConfigError, MazeConfig
from maze_generator import MazeGenerator


def _render(
    mg: MazeGenerator,
    config: MazeConfig,
    show_path: bool,
    wall_color: str,
) -> None:
    """Print the current maze without regenerating it."""
    print()
    print(
        mg.render_ascii(
            entry=config.entry,
            exit_coords=config.exit_coords,
            solution=mg.solution if show_path else None,
            use_colors=True,
            wall_color=wall_color,
        )
    )
    print()


def _generate_and_show(
    mg: MazeGenerator,
    config: MazeConfig,
    save: bool = False,
    show_path: bool = True,
    wall_color: str = "",
) -> None:
    """Generate, solve, optionally save, and display one maze."""
    mg.grid = [[15 for _ in range(mg.width)] for _ in range(mg.height)]
    mg.solution = []
    mg.blocked = set()
    mg.generated = False
    reserved: tuple[tuple[int, int], ...] = (
        config.entry,
        config.exit_coords,
    )
    if not config.perfect:
        reserved += ((config.width // 2, config.height // 2),)
    mg.apply_42_pattern(reserved_cells=reserved)
    if config.entry in mg.blocked or config.exit_coords in mg.blocked:
        raise ValueError(
            "The configured entry or exit is inside the blocked 42 pattern. "
            "Choose different ENTRY and EXIT coordinates."
        )
    mg.generate(perfect=config.perfect)
    mg.solve(config.entry, config.exit_coords)
    if not mg.solution:
        raise ValueError("No valid path exists between ENTRY and EXIT.")

    if save and mg.solution:
        mg.save_to_file(config.output_file, config.entry, config.exit_coords)
        print(f"Saved: {config.output_file}")

    _render(mg, config, show_path, wall_color)


def _interactive(mg: MazeGenerator, config: MazeConfig) -> None:
    """Generate once, then let the user regenerate/toggle path/recolour."""
    show_path = True
    wall_colors = ["", "\033[36m", "\033[31m", "\033[34m", "\033[32m"]
    color_idx = 0

    _generate_and_show(
        mg,
        config,
        save=True,
        show_path=show_path,
        wall_color=wall_colors[color_idx],
    )

    print("[r] regenerate  [p] toggle path  [c] wall color  [q] quit")
    while True:
        try:
            key = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break

        if key == "q":
            break
        elif key == "r":
            _generate_and_show(
                mg,
                config,
                save=True,
                show_path=show_path,
                wall_color=wall_colors[color_idx],
            )
        elif key == "p":
            show_path = not show_path
            _render(mg, config, show_path, wall_colors[color_idx])
        elif key == "c":
            color_idx = (color_idx + 1) % len(wall_colors)
            _render(mg, config, show_path, wall_colors[color_idx])
        else:
            print(
                "  r — regenerate, p — toggle path, "
                "c — wall color, q — quit"
            )


def main() -> None:
    """Parse arguments and launch the interactive maze application."""
    if len(sys.argv) < 2:
        print("Usage: python3 a_maze_ing.py config.txt [--debug]")
        sys.exit(1)

    config_path = sys.argv[1]

    try:
        config = parse_config(config_path)
    except ConfigError as e:
        print(f"Config error: {e}")
        sys.exit(1)

    if "--debug" in sys.argv:
        print(
            f"[debug] {config.width}x{config.height} "
            f"seed={config.seed} perfect={config.perfect}"
        )

    mg = MazeGenerator(config.width, config.height, seed=config.seed)

    try:
        _interactive(mg, config)
    except (ValueError, OSError) as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
