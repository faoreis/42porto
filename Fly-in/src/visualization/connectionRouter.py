"""Routing of the connection lines drawn on the terminal map."""

from collections import deque
from typing import Iterator, Optional

import data.input_config.input_structure as input_structure


class ConnectionRouter:
    """Finds orthogonal character paths between two zone boxes (BFS)."""

    def __init__(
        self, grid: list[list[str]], width: int, height: int
    ) -> None:
        """Create a router working on `grid` (rows of one-cell strings)."""
        self.grid = grid
        self.width = width
        self.height = height
        self.occupied_edges: set[frozenset[tuple[int, int]]] = set()
        self.occupied_zone_connection: set[tuple[int, int]] = set()

    def set_grid(self, grid: list[list[str]]) -> None:
        """Replace the grid used for routing."""
        self.grid = grid

    def neighbours(
        self,
        x: int,
        y: int,
        ends: set[tuple[int, int]],
        blocked_points: set[tuple[int, int]],
    ) -> Iterator[tuple[int, int]]:
        """Yield the free cells next to (x, y)."""
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < self.width and 0 <= ny < self.height):
                continue
            if (nx, ny) in blocked_points:
                continue
            if frozenset({(x, y), (nx, ny)}) in self.occupied_edges:
                continue
            cell = self.grid[ny][nx]
            if (
                cell == " "
                or cell in input_structure.PATH_CHARS
                or (nx, ny) in ends
            ):
                yield (nx, ny)

    def find_path(
        self,
        starts: list[tuple[int, int]],
        ends: list[tuple[int, int]],
        blocked_points: set[tuple[int, int]],
    ) -> list[tuple[int, int]]:
        """Return the shortest free path from any start to any end."""
        blocked = set(blocked_points) | self.occupied_zone_connection
        queue: deque[tuple[int, int]] = deque()
        visited: set[tuple[int, int]] = set()
        parent: dict[tuple[int, int], Optional[tuple[int, int]]] = {}
        ends_set = set(ends)

        for start in starts:
            if start not in self.occupied_zone_connection:
                queue.append(start)
                visited.add(start)
                parent[start] = None

        while queue:
            current = queue.popleft()
            if current in ends_set:
                return self._finish(current, parent)
            for neighbour in self.neighbours(
                current[0], current[1], ends_set, blocked
            ):
                if neighbour in visited:
                    continue
                visited.add(neighbour)
                parent[neighbour] = current
                queue.append(neighbour)
        return []

    def _finish(
        self,
        end: tuple[int, int],
        parent: dict[tuple[int, int],
        Optional[tuple[int, int]]]
    ) -> list[tuple[int, int]]:
        """Rebuild the path ending at `end` and mark its end cells used."""
        path: list[tuple[int, int]] = []
        cell: Optional[tuple[int, int]] = end
        while cell is not None:
            path.append(cell)
            cell = parent[cell]
        path.reverse()
        self.occupied_zone_connection.add(end)
        self.occupied_zone_connection.add(path[0])
        return path

    def register_path(self, path: list[tuple[int, int]]) -> None:
        """Remember the edges of `path` so other lines do not reuse them."""
        for index in range(len(path) - 1):
            edge = frozenset({path[index], path[index + 1]})
            self.occupied_edges.add(edge)