*This project has been created as part of the 42 curriculum by <your_login>.*

# Fly-in

## Description

Fly-in routes a fleet of drones from a start hub to an end hub through a
network of zones, in the **fewest possible simulation turns**, while
respecting zone types (`normal`, `blocked`, `restricted`, `priority`), zone
capacities (`max_drones`) and connection capacities (`max_link_capacity`).

The project contains: a map parser/validator, a graph model, a scheduler
(pathfinding + conflict avoidance), a turn-by-turn simulation engine that
re-validates every turn, and two visual outputs (coloured turn output and a
terminal map animation). No graph library is used; everything is plain
Python 3.10+, fully typed and object-oriented.

## Instructions

Requirements: Python 3.10+ and `make`.

```bash
make install                                  # venv + flake8 + mypy
make run                                      # shows the list of maps
make run MAP=data/maps/hard/01_maze_nightmare.txt
make run MAP=data/maps/easy/02_simple_fork.txt ARGS=--visual
make test                                     # unit tests
make lint                                     # flake8 + mypy (required flags)
make lint-strict                              # flake8 + mypy --strict
make debug                                    # same as run, under pdb
make clean                                    # remove caches
```

`make run` works from `src/`, so `MAP` is relative to `src/`.
Direct usage: `cd src && python3 main.py [map_file] [--visual]`.
Without `map_file` the program lists the maps in `src/data/maps` and asks
which one to run.

* stdout: one line per turn (`D1-roof1 D2-corridorA`), as the subject asks.
  Colours are only added when stdout is a terminal. The total number of
  turns goes to stderr.
* Errors (bad map, unreadable file, unsolvable map) print `Error: ...` to
  stderr and exit with code 1; they never produce a traceback.

## Algorithm choices and implementation strategy

**Distances.** `Graph.distances_to_end()` computes, for every zone, the
minimum turn cost to reach the end hub (restricted = 2, others = 1,
blocked excluded). It tells us immediately if a map is unsolvable and it
lets the scheduler ignore dead ends.

**Scheduling: cooperative prioritised planning on a time-expanded graph.**

1. A `ReservationTable` stores, per turn, how many drones will be in each
   zone and how many start crossing each connection.
2. Drones are planned one by one. For each one, `Scheduler` searches the
   states `(zone, turn)` layer by layer. From a state a drone can *wait*
   (if the zone still has room next turn) or *move* over a connection (if
   the link has room this turn and the destination has room on arrival;
   restricted zones arrive two turns later). The first turn where the end
   hub appears is the earliest possible arrival for that drone.
3. Tie-breaks among equal arrival times: fewer waits outside the start hub
   (waiting in the start hub is free, waiting elsewhere blocks others),
   then more `priority` zones.
4. The chosen path is written into the reservation table, so the next
   drones automatically route around it: this is what spreads drones over
   several paths, makes them wait strategically and avoids deadlocks
   (a plan is only accepted if it is conflict-free for its whole length).

Rules encoded exactly as in the subject: simultaneous moves decided from
the state at the start of the turn; a space freed this turn can be reused
this turn; a drone heading to a restricted zone is in flight for one turn
and *must* land the next one; the connection is released when the drone
lands, so the next drone may start crossing that same turn; start and end
hubs have no capacity limit.

**Simulation engine.** `Simulation.step()` replays the schedule and, on
every turn, re-checks adjacency, link capacity and zone capacity from the
real drone positions (independent from the scheduler's reservations). A
violation raises `SimulationError`.

**Results.** Every shipped map reaches its exact optimum, including the
optional *Impossible Dream* (43 turns):

| Map | Optimum | Result |
|---|---|---|
| easy: linear / fork / capacity | 4 / 4 / 4 | 4 / 4 / 4 |
| medium: dead end / loop / priority | 8 / 10 / 6 | 8 / 10 / 6 |
| hard: maze / capacity hell / ultimate | 13 / 16 / 26 | 13 / 16 / 26 |
| challenger: impossible dream | 43 | 43 |

Prioritised planning is not guaranteed optimal on every possible map, but
`make test` checks the exact optimum on every official map, checks every
output with an independent checker (`tests/output_checker.py`) and runs
150 random maps to make sure no schedule ever breaks a rule.

**Complexity.** One drone costs O(T · (Z + E)) (T = its arrival turn, Z
zones, E connections), so D drones cost O(D · T · (Z + E)); since T grows
roughly like D when the network is throughput-limited, this is about
O(D² · (Z + E)). Memory is O(T · Z) for one search (freed after each
drone) plus O(D · path length) for the reservation table. Paths are not
recomputed during the simulation: the schedule is computed once and
cached in each drone. Measured on *Capacity hell*: 100 drones ~0.3 s, 300 drones ~1.8 s.

## Visual representation

* **Coloured turn output**: every token takes the colour of its destination
  zone (`color=` metadata); a drone in flight toward a restricted zone is
  shown in yellow as `D1-a-b`.
* **`--visual` map animation**: zones are drawn as coloured boxes with
  their names, connections are routed with box-drawing characters, each
  occupied zone shows `D<number of drones>`, and a status line shows the
  turn, delivered drones and drones in flight. Press Enter to advance one
  turn; the full turn-by-turn output is printed at the end. The routed map is computed
  once and cached; only the drones are redrawn each frame. It helps to see
  bottlenecks (zones that keep a high drone count) and how drones split
  over parallel paths.

## Example

Input (`src/data/maps/easy/02_simple_fork.txt`, 4 drones):

```
nb_drones: 4

start_hub: start 0 0 [color=green]
hub: junction 1 0 [color=yellow max_drones=2]
hub: path_a 2 1 [color=blue]
hub: path_b 2 -1 [color=blue]
end_hub: goal 3 0 [color=red]

connection: start-junction [max_link_capacity=2]
connection: junction-path_a
connection: junction-path_b
connection: path_a-goal
connection: path_b-goal
```

Output of `make run MAP=data/maps/easy/02_simple_fork.txt` (4 turns, the
optimum: `junction` holds at most 2 drones, so the fleet goes through in
two waves that split over `path_a` and `path_b`):

```
D1-junction D2-junction
D1-path_a D2-path_b D3-junction D4-junction
D1-goal D2-goal D3-path_a D4-path_b
D3-goal D4-goal
```

## Resources

* Silver, D. *Cooperative Pathfinding* (cooperative A\* / reservation tables).
* Dijkstra / BFS / time-expanded networks (flow over time), any algorithms
  textbook.
* Python docs: `typing`, `dataclasses`, `argparse`, `unittest`; PEP 8, PEP 257.
* flake8 and mypy documentation.

### Use of AI

<!-- TODO: rewrite this in your own words, it must be true. -->
AI (Claude) was used as a reviewer and tutor during development: to
review the first versions of the parser, the pathfinding and the
simulation, to propose the time-expanded scheduling with a reservation
table, to explain Python concepts (`@property`, docstrings, typing), to
help write the tests in `tests/` and to draft this README. Every change
was applied by hand, tested with `make test` and `make lint`, and is
understood and can be explained by the author.
