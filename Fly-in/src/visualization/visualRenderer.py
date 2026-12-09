"""Coloured terminal map of the network and of the drone positions."""

import math
from typing import Optional

import data.input_config.input_structure as input_config
from models import Connection, Graph, Simulation, Zone
from .connectionRouter import ConnectionRouter

# (dx_in, dy_in, dx_out, dy_out) -> box-drawing corner
CORNERS: dict[tuple[int, int, int, int], str] = {
    (-1, 0, 0, 1): "┌", (0, -1, 1, 0): "┌",
    (-1, 0, 0, -1): "└", (0, 1, 1, 0): "└",
    (1, 0, 0, 1): "┐", (0, -1, -1, 0): "┐",
    (1, 0, 0, -1): "┘", (0, 1, -1, 0): "┘",
}


class TerminalRenderer:
    """Draws the map once (cached) and the drones on every frame."""

    def __init__(
        self,
        graph: Graph,
        scale_zone_x: int = 6,
        scale_connection: int = 8,
    ) -> None:
        """Create a renderer; scales control the size of the drawing."""
        self.graph = graph
        self.width = 0
        self.height = 0
        self.scale_zone_x = scale_zone_x
        self.scale_zone_y = scale_zone_x // 2
        self.scale_connection = scale_connection
        self.separator = 5
        self.grid: list[list[str]] = []
        self._base: list[list[str]] = []

    # ---- geometry -------------------------------------------------------

    def set_width(self) -> None:
        """Compute the width of the drawing area."""
        xs = [zone.x for zone in self.graph.zones]
        longest_name = max(len(zone.name) for zone in self.graph.zones)
        span_x = max(xs) - min(xs)
        cell = self.scale_zone_x + self.scale_connection
        self.width = (span_x + 1) * cell + longest_name + 2

    def set_height(self) -> None:
        """Compute the height of the drawing area."""
        max_needed = 0
        for zone in self.graph.zones:
            _, start_y = self.zone_map_cord(zone.x, zone.y)
            max_needed = max(max_needed, start_y + self.scale_zone_y + 1)
        self.height = max_needed + 2

    def zone_map_cord(self, x: int, y: int) -> tuple[int, int]:
        """Return the top-left character cell of the zone at (x, y)."""
        min_x = min(zone.x for zone in self.graph.zones)
        min_y = min(zone.y for zone in self.graph.zones)
        start_x = (x - min_x) * (self.scale_zone_x + self.scale_connection)
        start_y = (y - min_y) * (self.scale_zone_y + self.separator)
        return (start_x, start_y)

    def get_all_connection_points(self) -> list[tuple[int, int]]:
        """Return the cells where lines may attach, for every zone."""
        points: list[tuple[int, int]] = []
        for zone in self.graph.zones:
            points.extend(self.get_connection_points(zone.x, zone.y))
        return points

    def get_connection_points(self, x: int, y: int) -> list[tuple[int, int]]:
        """Return the cells left and right of the zone at (x, y)."""
        start_x, start_y = self.zone_map_cord(x, y)
        points: list[tuple[int, int]] = []
        for i in range(self.scale_zone_y):
            points.append((start_x - 1, start_y + i))
        for i in range(self.scale_zone_y):
            points.append((start_x + self.scale_zone_x, start_y + i))
        return points

    def connection_sorter(
        self, connections: list[Connection]
    ) -> list[Connection]:
        """Sort connections longest first (they are routed first)."""
        def get_dist(conn: Connection) -> float:
            """Return the straight-line length of `conn`."""
            zone1 = self.graph.get_zone(conn.zone1)
            zone2 = self.graph.get_zone(conn.zone2)
            if zone1 is None or zone2 is None:
                return 0.0
            return math.dist((zone1.x, zone1.y), (zone2.x, zone2.y))

        return sorted(connections, key=get_dist, reverse=True)

    # ---- static map (built once and cached) -----------------------------

    @staticmethod
    def zone_background(zone: Zone) -> str:
        """Return the ANSI background escape of the zone colour."""
        index = input_config.ANSI_COLORS_NAMES.get(zone.color or "", 15)
        return f"\033[48;5;{index}m"

    def _build_base(self) -> None:
        """Route every connection and paint zones into the cached grid."""
        self.set_width()
        self.set_height()
        grid = [[" "] * self.width for _ in range(self.height)]
        self._mark_zones(grid)

        router = ConnectionRouter(grid, self.width, self.height)
        all_points = set(self.get_all_connection_points())
        for connection in self.connection_sorter(self.graph.connections):
            zone1 = self.graph.get_zone(connection.zone1)
            zone2 = self.graph.get_zone(connection.zone2)
            if zone1 is None or zone2 is None:
                continue
            starts = self.get_connection_points(zone1.x, zone1.y)
            ends = self.get_connection_points(zone2.x, zone2.y)
            blocked = all_points.difference(starts, ends)
            path = router.find_path(starts, ends, blocked)
            if path:
                router.register_path(path)
                self._draw_path(grid, path)
        self._draw_zones(grid)
        self._base = grid

    def _mark_zones(self, grid: list[list[str]]) -> None:
        """Mark zone boxes as obstacles so lines route around them."""
        for zone in self.graph.zones:
            start_x, start_y = self.zone_map_cord(zone.x, zone.y)
            for y in range(self.scale_zone_y):
                for x in range(self.scale_zone_x):
                    grid[start_y + y][start_x + x] = "X"
            for i in range(len(zone.name)):
                grid[start_y + self.scale_zone_y][start_x + i] = "S"

    @staticmethod
    def _draw_path(grid: list[list[str]], path: list[tuple[int, int]]) -> None:
        """Draw a routed path with box-drawing characters."""
        for i, (cx, cy) in enumerate(path):
            if i == 0 or i == len(path) - 1:
                grid[cy][cx] = ":"
                continue
            px, py = path[i - 1]
            nx, ny = path[i + 1]
            d_in = (cx - px, cy - py)
            d_out = (nx - cx, ny - cy)
            if d_in[1] == 0 and d_out[1] == 0:
                grid[cy][cx] = "─"
            elif d_in[0] == 0 and d_out[0] == 0:
                grid[cy][cx] = "│"
            else:
                corner = CORNERS.get((d_in[0], d_in[1], d_out[0], d_out[1]))
                if corner is not None:
                    grid[cy][cx] = corner

    def _draw_zones(self, grid: list[list[str]]) -> None:
        """Paint every zone box with its colour and write its name."""
        reset = "\033[0m"
        for zone in self.graph.zones:
            colour = self.zone_background(zone)
            start_x, start_y = self.zone_map_cord(zone.x, zone.y)
            for y in range(self.scale_zone_y):
                for x in range(self.scale_zone_x):
                    grid[start_y + y][start_x + x] = f"{colour} {reset}"
            for i, char in enumerate(zone.name):
                grid[start_y + self.scale_zone_y][start_x + i] = char

    # ---- per-frame drawing ----------------------------------------------

    def clear_terminal(self) -> None:
        """Clear the terminal and move the cursor to the top-left."""
        print("\x1b[2J\x1b[1;1H", end="")

    def draw_drones(
        self, grid: list[list[str]], simulation: Simulation
    ) -> None:
        """Write `D<count>` in the centre of every occupied zone."""
        reset = "\033[0m"
        for zone in self.graph.zones:
            count = len(simulation.drones_in_zone(zone))
            if count == 0:
                continue
            start_x, start_y = self.zone_map_cord(zone.x, zone.y)
            row = start_y + self.scale_zone_y // 2
            col = start_x + self.scale_zone_x // 2 - 1
            colour = self.zone_background(zone)
            for i, char in enumerate(f"D{count}"):
                grid[row][col + i] = f"{colour}\033[1;97m{char}{reset}"

    @staticmethod
    def status_line(simulation: Simulation) -> str:
        """Return the turn / delivered / in-flight summary."""
        delivered = sum(1 for drone in simulation.drones if drone.finished)
        text = (
            f"Turn {simulation.turn} | delivered "
            f"{delivered}/{len(simulation.drones)}"
        )
        flying = [
            f"{drone.label}-{drone.transit_connection.name}"
            for drone in simulation.drones
            if drone.in_transit and drone.transit_connection is not None
        ]
        if flying:
            text += " | in flight: " + " ".join(flying)
        return text

    def render(
        self,
        simulation: Simulation,
        tokens: Optional[list[str]] = None,
    ) -> None:
        """Draw the map, the drones and a status line."""
        if not self._base:
            self._build_base()
        self.grid = [row[:] for row in self._base]
        self.draw_drones(self.grid, simulation)
        self.clear_terminal()
        for row in self.grid:
            print("".join(row))
        print(self.status_line(simulation))
        if tokens:
            print("Moves: " + " ".join(tokens))
