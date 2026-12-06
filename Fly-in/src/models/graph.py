from collections import deque
from typing import Optional
from .connection import Connection
from .zone import Zone


class Graph:
    def __init__(
            self,
            nb_drones: int,
            zones: list[Zone],
            connections: list[Connection]
            ):
        self.nb_drones = nb_drones
        self.zones = zones
        self.connections = connections
        self._zone_index: dict[str, Zone] = {}
        self._adjacency: dict[str, list[tuple[Zone, Connection]]] = {}
        self._build()

    def add_zone(self, zone: Zone):
        self.zones.append(zone)

    def found_start_zone(self):
        return next(zone for zone in self.zones if zone.start)

    def found_end_zone(self):
        return next(zone for zone in self.zones if zone.end)

    def get_zone(self, name: str) -> Zone:
        return next((zone for zone in self.zones if zone.name == name), None)

    def get_connection(self, name_a: str, name_b: str) -> Connection:
        for conn in self.connections:
            if (conn.zone1 == name_a and conn.zone2 == name_b) or (
                conn.zone1 == name_b and conn.zone2 == name_a
            ):
                return conn
        return None

    def movement_cost(self, destination: Zone) -> Optional[int]:
        """Return the turns needed to enter `destination` (None if blocked)."""
        if destination.is_blocked:
            return None
        return destination.entry_cost

    def neighbors(self, zone: Zone) -> list[tuple[Zone, Connection]]:
        """Return the enterable neighbours of `zone` (blocked excluded)."""
        self._build()
        return [
            (other, conn)
            for other, conn in self._adjacency.get(zone.name, [])
            if not other.is_blocked
        ]

    def distances_to_end(self) -> dict[str, int]:
        self._build()
        end = self.found_end_zone()
        dist: dict[str, int] = {end.name: 0}
        queue: deque[str] = deque([end.name])
        while queue:
            current = queue.popleft()
            for other, _conn in self.neighbors(self._zone_index[current]):
                # Moving other -> current costs entry_cost(current).
                cost = dist[current] + self._zone_index[current].entry_cost
                if cost < dist.get(other.name, cost + 1):
                    dist[other.name] = cost
                    queue.append(other.name)
        return dist

    def _build(self) -> None:
        self._zone_index = {zone.name: zone for zone in self.zones}
        self._adjacency = {zone.name: [] for zone in self.zones}

        for conn in self.connections:
            z1 = self._zone_index.get(conn.zone1)
            z2 = self._zone_index.get(conn.zone2)
            if z1 is None or z2 is None:
                continue
            self._adjacency[z1.name].append((z2, conn))
            self._adjacency[z2.name].append((z1, conn))

    def is_solvable(self) -> bool:
        """Return True if a path links the start hub to the end hub."""
        return self.found_start_zone().name in self.distances_to_end()
