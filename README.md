*This project has been created as part of the 42 curriculum by paapahid.*

# Fly-in: Drone Fleet Simulation

## Description

Fly-in routes a drone fleet from `start` to `end` in as few turns as possible,
respecting capacities and movement rules. `normal` and `priority` zones take
one turn; `restricted` zones take two, with a connection transit; `blocked`
zones cannot be used. The program parses the map, builds a graph, plans paths
and schedules, validates the schedule by simulation, then prints the result.

## Instructions

### Requirements

- Python 3.12+ and [uv](https://docs.astral.sh/uv/).
- `pyproject.toml` and `uv.lock` require Python >=3.12. Flake8 7.5.0 did
  not resolve in the Python 3.10 environment used for this project.
- Run commands from the repository root.
### Make targets

| Target | Action |
| --- | --- |
| `install` | Sync dependencies with `uv sync`. |
| `run` | Run the default map. |
| `debug` | Run under `pdb`. |
| `clean` | Remove mypy, pytest, and Python bytecode caches. |
| `fclean` | Run `clean` and remove `.venv`. |
| `oclean` | Remove generated `output/`. |
| `lint` | Run configured mypy checks and Flake8. |
| `lint-strict` | Run strict mypy checks and Flake8. |

### CLI

- `--map-path`: input map; default
  `maps/easy/01_linear_path.txt`.
- `--output`: file name saved under `output/`; default `data_output.txt`.
- `--visual`: open the map menu and interactive visualization.
```bash
make install
make run
uv run python3 __main__.py \
  --map-path maps/easy/03_basic_capacity.txt --output capacity.txt
uv run python3 __main__.py --visual
```
## Algorithm Choices and Implementation

### Parsing

The parser skips blank lines and comments, validates each declaration, and
reports the line and cause for line-specific errors. It requires `nb_drones`
first and once, unique `start_hub`/`end_hub`, and zone names without `-`.
It checks positive capacities, valid connection endpoints, and duplicate
connections. A `frozenset` detects both `a-b` and `b-a` as duplicates.
`max_drones` is ignored for start and end, which have unlimited capacity.
### Graph and reference path

The graph is an adjacency list (`zone -> neighbors`); each neighbor retains
its connection and capacity. Each connection is registered at both ends.
Construction is expected `O(Z + C)` for `Z` zones and `C` connections.
Blocked zones are retained for display but excluded from search. Neighbor
lookup is `O(degree)`, fitting maps with few links per zone.

`PathFinder` runs Dijkstra for one drone. Entering a normal or priority zone
costs one turn; entering a restricted zone costs two. Heap keys are
`(turns, -priority_count)`, so equal-turn paths prefer more priority zones
without changing travel time. It checks reachability and supplies the
reference route cost used by the planner. Complexity: `O((Z + C) log Z)`.
### Fleet planning and reservations

Giving every drone the same static shortest path creates queues and can leave
alternate routes unused. The planner instead schedules drones one at a time
in ascending ID order. A shared table counts occupancy for each `(zone, turn)`
and `(connection, turn)`. A time-expanded search explores `(zone, turn)`:

- Wait one turn if the current zone has room.
- Move to a normal/priority neighbor in one turn if its zone and connection
  have room.
- Enter a restricted neighbor in two turns if its zone and connection have
  room for the required turns.

Each drone avoids earlier drones' reservations; available alternate routes
and useful waits emerge from the search. The turn limit is the latest
previously planned arrival plus the static route cost. Earlier reservations
have then expired, and the unlimited start lets the next drone wait before
following the reference path, so this bound is sufficient.

The zone left is free in the departure turn. A restricted transit reserves
its connection during both transit turns; a drone cannot wait in a
connection. Start and end have no capacity limit. The first prototype used
one path with staggered departures; it was replaced because it queued the
fleet instead of using alternate paths. Prioritized planning is order-
dependent and is not a guarantee of a globally optimal joint schedule.
### Simulation and errors

The simulator independently checks each move's adjacency, capacities, and
transit rules using its own reservation table. Invalid moves or capacity
violations raise `SimulationError` with the drone ID and turn.

`FlyinError` is the base for parsing, graph, path, blocked-endpoint,
simulation, and output errors. The CLI catches expected project errors,
prints a message to stderr, and exits with status 1 instead of a traceback.
An empty visual map menu also reports an error and exits.
### Verified results

All bundled maps were rerun with the CLI; every supplied target is met.
The Impossible Dream finishes in 43 turns, two below the 45-turn record.

| Map | Drones | Turns | Target |
| --- | ---: | ---: | ---: |
| Linear path | 2 | 4 | <= 6 |
| Simple fork | 4 | 4 | <= 8 |
| Basic capacity | 4 | 4 | <= 6 |
| Dead end trap | 5 | 8 | <= 12 |
| Circular loop | 6 | 15 | <= 15 |
| Priority puzzle | 5 | 7 | <= 12 |
| Maze nightmare | 8 | 13 | <= 30 |
| Capacity hell | 12 | 16 | <= 35 |
| Ultimate challenge | 15 | 26 | <= 45 |
| The Impossible Dream | 25 | 43 | Record: 45 |
## Visual Representation

Normal mode prints map-colored zones in the terminal and saves the plan
without ANSI codes to `output/<filename>`. `--visual` offers maps grouped by
difficulty, then draws zones at their coordinates with drone counts (`[n]`),
colors, a name/coordinate legend, and blocked zones (`[X]`). The y-axis is
inverted so larger y-values appear higher. It shows transits, each turn's
movements, and the total at the end. Press D for next, A for previous, and
E to exit; Ctrl+D also exits. Stepping through turns reveals queues and
capacity use and helps check the subject's rules.

## Example Input and Output

Bundled linear map (`maps/easy/01_linear_path.txt`):

```text
nb_drones: 2
start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue]
hub: waypoint2 2 0 [color=blue]
end_hub: goal 3 0 [color=red]
connection: start-waypoint1
connection: waypoint1-waypoint2
connection: waypoint2-goal
```

```bash
uv run python3 __main__.py \
  --map-path maps/easy/01_linear_path.txt --output linear.txt
```

Exact uncolored output:

```text
D1-waypoint1
D1-waypoint2 D2-waypoint1
D1-goal D2-waypoint2
D2-goal
```

Restricted-zone example and output (the connection is a transit position):

```text
nb_drones: 1
start_hub: start 0 0
hub: slow 1 0 [zone=restricted]
end_hub: goal 2 0
connection: start-slow
connection: slow-goal
```

```text
D1-start-slow
D1-slow
D1-goal
```

## Resources and AI Use

- Dijkstra, E. W. (1959), *A note on two problems in connexion with graphs*,
  *Numerische Mathematik, 1*, 269–271.
  [DOI](https://doi.org/10.1007/BF01386390).
- Silver, D. (2005), *Cooperative Pathfinding*, AAAI Conference on AI and
  Interactive Digital Entertainment, 1(1), 117–122.
  [DOI](https://doi.org/10.1609/aiide.v1i1.18726).
- Python docs consulted:
  [`heapq`](https://docs.python.org/3/library/heapq.html),
  [`dataclasses`](https://docs.python.org/3/library/dataclasses.html),
  [`enum`](https://docs.python.org/3/library/enum.html),
  [`argparse`](https://docs.python.org/3/library/argparse.html), and
  [`pathlib`](https://docs.python.org/3/library/pathlib.html).

AI helped review and explain the parser, graph, Dijkstra search,
reservations, simulation, output, and visualization; and address two
edge cases (empty map menu and wide drone-count labels). Targeted checks
covered those fixes, and all ten maps were rerun. The algorithmic design
and original core implementation are the author's; AI was a
documentation and review aid, not the source of the planner's design.
