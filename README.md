*This project has been created as part of the 42 curriculum by dmirkows, oalmadan.*

# A-Maze-ing

## Description

A-Maze-ing is a Python project that generates and displays mazes. The user can choose the maze dimensions, entry, exit and generation mode using a configuration file.

After generating the maze, the program finds the shortest path between the entry and exit, saves the maze in a hexadecimal format and displays it in the terminal.

The project includes two modes:

- **Perfect maze:** There is only one possible path between any two reachable cells.
- **Non-perfect maze:** Extra passages are opened to create loops and reduce dead ends.

The program also places a 42 pattern inside the maze when the dimensions allow it.

## Features

- Generate mazes with different dimensions.
- Set the entry and exit positions.
- Generate perfect and non-perfect mazes.
- Use a seed to generate the same maze again.
- Display the 42 pattern when possible.
- Find the shortest path using BFS.
- Save the maze in the required hexadecimal format.
- Display the maze in the terminal.
- Regenerate the maze while the program is running.
- Show or hide the shortest path.
- Change the wall colours.
- Use the maze generator separately through the `MazeGenerator` class.

## Instructions

The project requires Python 3.10 or later.

The maze application itself does not require external Python packages.

### Install development tools

```bash
make install
```

### Run the project

```bash
make run
```

Or run it directly:

```bash
python3 a_maze_ing.py config.txt
```

### Debug

```bash
make debug
```

### Run checks

```bash
make lint
```

### Controls

While the maze is running, use:

| Key | Action |
|---|---|
| `r` | Generate a new maze |
| `p` | Show or hide the shortest path |
| `c` | Change the wall colour |
| `q` | Quit the program |

The maze is saved to the file specified by `OUTPUT_FILE` in the configuration.

## Configuration

The program reads its settings from `config.txt`.

Each setting uses the following format:

```text
KEY=VALUE
```

Lines starting with `#` and empty lines are ignored.

### Example configuration

```text
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

### Available settings

| Setting | Description |
|---|---|
| `WIDTH` | Maze width |
| `HEIGHT` | Maze height |
| `ENTRY` | Entry coordinates |
| `EXIT` | Exit coordinates |
| `OUTPUT_FILE` | File where the maze is saved |
| `PERFECT` | `True` generates a perfect maze; `False` generates a maze with loops |
| `SEED` | Optional seed for reproducible generation |

Coordinates use the `x,y` format and start at `0,0` in the top-left corner. The entry and exit must be inside the maze and must be different. Width and height must each be between 2 and 200. `PERFECT` accepts `True` or `False`, and `SEED` must be an integer when provided. Invalid configuration values are rejected before generation starts.

## How the maze works

The maze starts as a grid where every cell is surrounded by walls.

The generator uses depth-first search (DFS) with backtracking to carve passages. We chose it because it is straightforward to follow, works naturally on a grid, and visits every reachable cell. The passages carved by DFS form a spanning tree, so perfect mode has no loops and there is one route between any two connected cells. Using a seeded random number generator also makes a maze repeatable when we need to reproduce or debug it.

In non-perfect mode, additional passages are opened through a process called braiding. This helps reduce dead ends and creates alternative routes.

The 42 pattern is placed before maze generation. This is important because placing it afterwards could block existing passages and disconnect parts of the maze.

Breadth-first search (BFS) is used to find the shortest path between the entry and exit.

Each cell is saved as a hexadecimal digit. Its four bits represent the north, east, south and west walls.

## Reusable maze generator

The maze generator is also available as a separate Python module in `maze_generator.py`.

It can be used without running the terminal application.

Example:

```python
from maze_generator import MazeGenerator

maze = MazeGenerator(20, 15, seed=42)

maze.apply_42_pattern(
    reserved_cells=((0, 0), (19, 14))
)

maze.generate(perfect=True)

maze.solve((0, 0), (19, 14))

# The grid is indexed as grid[y][x]. Each integer stores the cell's walls.
print(maze.grid)

# The solution is a list of (x, y) cells, including the entry and exit.
print(maze.solution)

# Or get the route as N, E, S and W direction letters.
print(maze.get_solution_direction())
```

The constructor takes the width, height and an optional seed, so you can use different maze sizes or repeat a particular random result. Call `generate()` before `solve()`. The generated wall data is available in `grid`; after `solve()`, the route is available in `solution` or as direction letters through `get_solution_direction()`.

The module can be packaged and installed separately.

To build the package:

```bash
python3 -m pip install build
python3 -m build
```

The generated package can then be installed with pip.

## Team contributions

### dmirkows

- Developed the three main Python files: `config_parser.py`, `maze_generator.py` and `a_maze_ing.py`.
- Implemented the configuration parser and maze generation logic.
- Worked on DFS, BFS, the 42 pattern and non-perfect maze generation.
- Implemented the terminal application and its interactive controls.
- Used AI assistance during development, reviewed the suggestions and corrected issues.

### oalmadan

- Worked on the remaining project setup and supporting files.
- Added the Makefile, packaging configuration, license and `.gitignore`.
- Worked on making the maze generator reusable and installable.
- Worked on the README and project documentation.
- Tested and debugged the project and fixed issues found during checks.
- Checked the package build and installation process.

### How we planned and worked

We split the work into two main areas: the maze application and the project setup, packaging and documentation. That gave each of us a clear place to start. As the project developed, we also explored an MLX display. We decided to keep the terminal version in the final submission: it already covered the required display and controls, and finishing that version well was a better use of the time we had.

Dividing the work helped us make progress on the generator and the supporting files at the same time. Bringing the pieces back together and testing them was important, especially for checking that the configuration, generated maze, saved output and reusable module all agreed.

### What worked well and what we would improve

The clearest win was having a working maze generator and terminal interface while also preparing the module for reuse. Testing the pieces together helped us catch integration issues instead of treating the parser, generator and output file as separate tasks.

If we did the project again, we would start a small repeatable test suite earlier and keep a clearer record of how the plan changed. We would also leave more time to polish the display. The MLX version was an interesting direction, but we would only add it after the required terminal version and its checks were comfortably finished.

## Tools and resources

We used:

- Python for the implementation.
- Git and GitHub to manage the project.
- Flake8 to check code style.
- Mypy to check type hints.
- The `maze_analyzer.py` file supplied with the project to help check maze output.
- AI assistance to discuss algorithms, understand errors and review possible improvements.

We also referred to documentation and explanations about DFS, BFS and maze generation.


## Resources

- [Depth-first search (DFS)](https://en.wikipedia.org/wiki/Depth-first_search)
- [Breadth-first search (BFS)](https://en.wikipedia.org/wiki/Breadth-first_search)
- [The Python Tutorial](https://docs.python.org/3/tutorial/) — Python syntax, functions, classes and modules used throughout the project.
- [Python `random` module](https://docs.python.org/3/library/random.html) — seeded randomness used to make maze generation repeatable.
- [Python `collections` module](https://docs.python.org/3/library/collections.html) — includes `deque`, used as the queue for breadth-first search.
- [Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/) — background on building the reusable `mazegen` distribution.
- [Flake8 documentation](https://flake8.pycqa.org/en/latest/) — the style checks used by the project.
- [Mypy documentation](https://mypy.readthedocs.io/en/stable/) — the static type checks used by the project.

## AI usage
We used AI as a helper for testing ideas, understanding errors and reviewing possible issues in the maze code. We also explored using it while working on an MLX version of the display. We reviewed the suggestions, checked them against the project and made the final decisions ourselves. We did not include the MLX version because the terminal interface already met the requirements and we wanted to keep the final project focused.

## What we learned
During this project, we learned more about maze generation, graph traversal and pathfinding. We also got more experience with Python modules, configuration files, testing, type checking and packaging.

One important thing we learned was that the order of operations matters. For example, the 42 pattern needs to be placed before generating the maze to avoid disconnecting the paths.

If we had more time, we would improve the terminal display further and revisit the MLX version.
