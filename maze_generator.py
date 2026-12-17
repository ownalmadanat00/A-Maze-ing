"""Maze generator and solver — reusable module.

Usage:
    from maze_generator import MazeGenerator
    mg = MazeGenerator(20, 15, seed=42)
    mg.apply_42_pattern(reserved_cells=((0, 0), (19, 14)))
                                # optional; call BEFORE generate()
    mg.generate(perfect=False)
    mg.solve((0, 0), (19, 14))
    mg.save_to_file("maze.txt", (0, 0), (19, 14))
    print(mg.render_ascii(entry=(0, 0), exit_coords=(19, 14),
          solution=mg.solution))
"""

import random
from collections import deque

NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3

DIRECTION_DELTAS = {
    NORTH: (0, -1),
    EAST: (1, 0),
    SOUTH: (0, 1),
    WEST: (-1, 0),
}

OPPOSITE = {
    NORTH: SOUTH,
    EAST: WEST,
    SOUTH: NORTH,
    WEST: EAST,
}

PATTERN_42 = [
    "#.. ###",
    "#.. ..#",
    "### ###",
    "..# #..",
    "..# ###",
]


class MazeGenerator:
    """Generate and solve mazes — reusable, importable, single-class."""

    def __init__(
        self, width: int, height: int, seed: int | None = None
    ) -> None:
        """Initialize an enclosed grid and a reproducible random generator."""
        if width < 2 or height < 2:
            raise ValueError("Maze width and height must both be at least 2")
        if width > 200 or height > 200:
            raise ValueError("Maze dimensions cannot exceed 200x200")
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.grid = [[15 for _ in range(width)] for _ in range(height)]
        self.solution: list[tuple[int, int]] = []
        self.blocked: set[tuple[int, int]] = set()
        self.generated = False

    def has_wall(self, x: int, y: int, direction: int) -> bool:
        """Return whether the selected cell has a wall in one direction."""
        return (self.grid[y][x] & (1 << direction)) != 0

    def remove_wall(self, x: int, y: int, direction: int) -> None:
        """Open a wall and its matching wall in the neighbouring cell."""
        dx, dy = DIRECTION_DELTAS[direction]
        nx, ny = x + dx, y + dy
        if not self._in_bounds(nx, ny):
            return
        if (x, y) in self.blocked or (nx, ny) in self.blocked:
            return
        self.grid[y][x] &= ~(1 << direction)
        self.grid[ny][nx] &= ~(1 << OPPOSITE[direction])

    def get_neighbors(self, x: int, y: int) -> list[tuple[int, int, int]]:
        """Return in-bounds neighbouring cells and their direction values."""
        neighbors = []
        for direction in (NORTH, EAST, SOUTH, WEST):
            dx, dy = DIRECTION_DELTAS[direction]
            nx, ny = x + dx, y + dy
            if self._in_bounds(nx, ny):
                neighbors.append((nx, ny, direction))
        return neighbors

    def _in_bounds(self, x: int, y: int) -> bool:
        """Return whether a coordinate is inside this maze."""
        return 0 <= x < self.width and 0 <= y < self.height

    def generate(self, perfect: bool = False) -> None:
        """Generate a fresh maze while preserving the blocked pattern cells."""
        self.grid = [
            [15 for _ in range(self.width)] for _ in range(self.height)
        ]
        self.solution = []
        self.generated = False
        for x, y in self.blocked:
            self.grid[y][x] = 15
        if perfect:
            self.generate_perfect()
        else:
            self.make_non_perfect()

    def generate_perfect(self) -> None:
        """Generate a spanning tree over every non-blocked cell using DFS."""
        available = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.blocked
        ]
        if not available:
            raise ValueError("The 42 pattern blocks every cell")
        start = available[0]
        visited = [
            [False for _ in range(self.width)] for _ in range(self.height)
        ]
        visited[start[1]][start[0]] = True
        stack = [start]

        while stack:
            x, y = stack[-1]
            unvisited = [
                (nx, ny, d)
                for nx, ny, d in self.get_neighbors(x, y)
                if not visited[ny][nx] and (nx, ny) not in self.blocked
            ]
            if unvisited:
                nx, ny, direction = self.rng.choice(unvisited)
                self.remove_wall(x, y, direction)
                visited[ny][nx] = True
                stack.append((nx, ny))
            else:
                stack.pop()

        visited_count = sum(sum(row) for row in visited)
        if visited_count != len(available):
            raise ValueError(
                "The remaining maze cells are disconnected by the 42 pattern"
            )
        self.generated = True

    def make_non_perfect(self) -> None:
        """Perfect maze + braiding: open dead ends to add loops."""
        if not self.generated:
            self.generate_perfect()
        self._braid()
        self._ensure_two_loops()

    def _ensure_two_loops(self) -> None:
        """Ensure the connected playable maze contains at least two cycles."""
        attempts = self.width * self.height * 4
        while self._cycle_count() < 2 and attempts > 0:
            attempts -= 1
            candidates: list[tuple[int, int, int]] = []
            for y in range(self.height):
                for x in range(self.width):
                    if (x, y) in self.blocked:
                        continue
                    for nx, ny, direction in self.get_neighbors(x, y):
                        if (nx, ny) in self.blocked:
                            continue
                        if (x, y) < (nx, ny) and self.has_wall(
                            x, y, direction
                        ):
                            candidates.append((x, y, direction))
            self.rng.shuffle(candidates)
            opened = False
            for x, y, direction in candidates:
                self.remove_wall(x, y, direction)
                if not self._has_3x3_open():
                    opened = True
                    break
                self._restore_wall(x, y, direction)
            if not opened:
                break
        if self._cycle_count() < 2:
            raise ValueError(
                "Could not create the two independent routes required "
                "for non-perfect mode at this maze size."
            )

    def _cycle_count(self) -> int:
        """Return the graph cycle rank for the accessible maze cells."""
        vertices = self.width * self.height - len(self.blocked)
        edges = 0
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.blocked:
                    continue
                if x + 1 < self.width and not self.has_wall(x, y, EAST):
                    edges += 1
                if y + 1 < self.height and not self.has_wall(x, y, SOUTH):
                    edges += 1
        return edges - vertices + 1

    def _braid(self) -> None:
        """Open dead ends until none remain (never 3x3, never the '42')."""
        for _ in range(self.width * self.height * 4):
            dead = self._find_dead_ends()
            if not dead:
                return
            self.rng.shuffle(dead)
            progress = False
            for x, y in dead:
                if self._open_dead_end(x, y):
                    progress = True
            if not progress:
                return

    def _open_dead_end(self, x: int, y: int) -> bool:
        """Open one wall of a dead end; roll back if it forms a 3x3."""
        if self._open_count(x, y) != 1:
            return False
        directions = [NORTH, EAST, SOUTH, WEST]
        self.rng.shuffle(directions)
        for d in directions:
            dx, dy = DIRECTION_DELTAS[d]
            nx, ny = x + dx, y + dy
            if not self._in_bounds(nx, ny):
                continue
            if (nx, ny) in self.blocked:
                continue
            if not self.has_wall(x, y, d):
                continue
            self.remove_wall(x, y, d)
            if self._has_3x3_open():
                self._restore_wall(x, y, d)
                continue
            return True
        return False

    def _open_count(self, x: int, y: int) -> int:
        """Count open passages leading from a cell to its neighbours."""
        return sum(
            1
            for _, _, d in self.get_neighbors(x, y)
            if not self.has_wall(x, y, d)
        )

    def _find_dead_ends(self) -> list[tuple[int, int]]:
        """Return unblocked cells that have exactly one open passage."""
        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.blocked and self._open_count(x, y) == 1
        ]

    def _restore_wall(self, x: int, y: int, d: int) -> None:
        """Close a wall and its matching wall in the neighbouring cell."""
        dx, dy = DIRECTION_DELTAS[d]
        nx, ny = x + dx, y + dy
        self.grid[y][x] |= 1 << d
        self.grid[ny][nx] |= 1 << OPPOSITE[d]

    def _has_3x3_open(self) -> bool:
        """Return whether any fully connected open 3-by-3 area exists."""
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                if self._is_3x3_open(x, y):
                    return True
        return False

    def _is_3x3_open(self, x: int, y: int) -> bool:
        """Check whether the 3-by-3 area at x,y is fully open."""
        for yy in range(3):
            for xx in range(3):
                cx, cy = x + xx, y + yy
                if (cx, cy) in self.blocked:
                    return False
                if xx < 2 and self.has_wall(cx, cy, EAST):
                    return False
                if yy < 2 and self.has_wall(cx, cy, SOUTH):
                    return False
        return True

    def solve(
        self,
        entry: tuple[int, int],
        exit_coords: tuple[int, int],
    ) -> None:
        """BFS from entry to exit. Stores path in self.solution."""
        for label, point in (("ENTRY", entry), ("EXIT", exit_coords)):
            if not self._in_bounds(*point):
                raise ValueError(f"{label} {point} is outside maze bounds")
            if point in self.blocked:
                raise ValueError(
                    f"{label} {point} is inside the blocked 42 pattern"
                )
        if entry == exit_coords:
            raise ValueError("ENTRY and EXIT must be different cells")
        if not self.generated:
            raise RuntimeError("Generate the maze before solving it")

        ex, ey = entry
        sx, sy = exit_coords

        queue: deque[tuple[int, int]] = deque([(ex, ey)])
        visited = {(ex, ey)}
        parent: dict[tuple[int, int], tuple[int, int] | None]
        parent = {(ex, ey): None}

        while queue:
            x, y = queue.popleft()
            if (x, y) == (sx, sy):
                break
            for nx, ny, direction in self.get_neighbors(x, y):
                if (
                    not self.has_wall(x, y, direction)
                    and (nx, ny) not in visited
                ):
                    visited.add((nx, ny))
                    parent[(nx, ny)] = (x, y)
                    queue.append((nx, ny))

        if (sx, sy) not in parent:
            self.solution = []
            return

        path: list[tuple[int, int]] = []
        current: tuple[int, int] | None = (sx, sy)
        while current is not None:
            path.append(current)
            current = parent[current]
        path.reverse()
        self.solution = path

    def get_solution_direction(self) -> str:
        """Encode the stored shortest path as N, E, S and W letters."""
        if not self.solution or len(self.solution) < 2:
            return ""
        directions = []
        for (x1, y1), (x2, y2) in zip(self.solution, self.solution[1:]):
            dx, dy = x2 - x1, y2 - y1
            if dx == 0 and dy == -1:
                directions.append("N")
            elif dx == 1 and dy == 0:
                directions.append("E")
            elif dx == 0 and dy == 1:
                directions.append("S")
            elif dx == -1 and dy == 0:
                directions.append("W")
        return "".join(directions)

    def save_to_file(
        self,
        filepath: str,
        entry: tuple[int, int],
        exit_coords: tuple[int, int],
    ) -> None:
        """Save maze in hex format (one digit per cell, one row per line)."""
        if not self.solution:
            raise RuntimeError(
                "No solution — call solve() before save_to_file()"
            )
        output_path = filepath
        with open(output_path, "w", encoding="utf-8") as f:
            for y in range(self.height):
                line = "".join(
                    f"{self.grid[y][x]:X}" for x in range(self.width)
                )
                f.write(line + "\n")
            f.write("\n")
            f.write(f"{entry[0]},{entry[1]}\n")
            f.write(f"{exit_coords[0]},{exit_coords[1]}\n")
            f.write(self.get_solution_direction() + "\n")

    def apply_42_pattern(
        self,
        reserved_cells: tuple[tuple[int, int], ...] = (),
    ) -> bool:
        """Place the closed-cell 42 pattern without disconnecting the grid.

        Candidate placements are tested before being accepted. If no placement
        preserves connectivity and avoids reserved cells, the pattern is
        omitted and False is returned.
        """
        pattern_h = len(PATTERN_42)
        pattern_w = len(PATTERN_42[0])
        if self.width < pattern_w or self.height < pattern_h:
            print(
                f"Error: maze too small for the '42' pattern "
                f"({self.width}x{self.height}; need at least "
                f"{pattern_w}x{pattern_h})"
            )
            self.blocked = set()
            return False

        candidates: list[tuple[int, int]] = []
        for start_y in range(self.height - pattern_h + 1):
            for start_x in range(self.width - pattern_w + 1):
                blocked = {
                    (start_x + px, start_y + py)
                    for py, row in enumerate(PATTERN_42)
                    for px, char in enumerate(row)
                    if char == "#"
                }
                if any(point in blocked for point in reserved_cells):
                    continue
                if self._remaining_cells_connected(blocked):
                    candidates.append((start_x, start_y))

        if not candidates:
            print(
                "Error: no safe placement for the '42' pattern; "
                "omitting it to preserve maze connectivity."
            )
            self.blocked = set()
            return False

        center_x = (self.width - pattern_w) / 2
        center_y = (self.height - pattern_h) / 2
        start_x, start_y = min(
            candidates,
            key=lambda point: (
                abs(point[0] - center_x) + abs(point[1] - center_y)
            ),
        )
        self.blocked = {
            (start_x + px, start_y + py)
            for py, row in enumerate(PATTERN_42)
            for px, char in enumerate(row)
            if char == "#"
        }
        return True

    def _remaining_cells_connected(
        self,
        blocked: set[tuple[int, int]],
    ) -> bool:
        """Check connectivity of all cells outside a proposed pattern."""
        available = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in blocked
        }
        if not available:
            return False
        start = next(iter(available))
        visited = {start}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for nx, ny, _ in self.get_neighbors(x, y):
                point = (nx, ny)
                if point in available and point not in visited:
                    visited.add(point)
                    queue.append(point)
        return visited == available

    def render_ascii(
        self,
        entry: tuple[int, int] | None = None,
        exit_coords: tuple[int, int] | None = None,
        solution: list[tuple[int, int]] | None = None,
        use_colors: bool = True,
        wall_color: str = "",
    ) -> str:
        """Render maze as ASCII (+, -, |), optionally recolouring the walls."""
        if use_colors:
            RED = "\033[91m"
            GREEN = "\033[92m"
            YELLOW = "\033[93m"
            MAGENTA = "\033[95m"
            RESET = "\033[0m"
            BOLD = "\033[1m"
        else:
            RED = GREEN = YELLOW = MAGENTA = RESET = BOLD = ""

        def wall(s: str) -> str:
            """Apply the selected terminal colour to one wall character."""
            return f"{wall_color}{s}{RESET}" if wall_color else s

        solution_set = set(solution) if solution else set()
        lines = [wall("+") + wall("--+") * self.width]

        for y in range(self.height):
            cell_line = wall("|")
            for x in range(self.width):
                if (x, y) == entry:
                    cell_line += f"{GREEN}{BOLD}I{RESET} "
                elif (x, y) == exit_coords:
                    cell_line += f"{RED}{BOLD}O{RESET} "
                elif self.grid[y][x] == 15:
                    cell_line += f"{MAGENTA}##{RESET}"
                elif (x, y) in solution_set:
                    cell_line += f"{YELLOW}·{RESET} "
                else:
                    cell_line += "  "
                cell_line += wall("|") if self.has_wall(x, y, EAST) else " "
            lines.append(cell_line)

            wall_line = wall("+")
            for x in range(self.width):
                if self.has_wall(x, y, SOUTH):
                    wall_line += wall("--+")
                else:
                    wall_line += "  +"
            lines.append(wall_line)

        return "\n".join(lines)
