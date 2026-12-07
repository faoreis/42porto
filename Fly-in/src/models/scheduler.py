from collections import defaultdict
from dataclasses import dataclass
from typing import Optional

from exception import SchedulingError

from .action import Action
from .connection import Connection
from .graph import Graph
from .zone import Zone

Label = tuple[int, int]
Layers = dict[int, dict[str, "_Node"]]


class ReservationTable:
    """Per-turn occupancy of zones and connections."""

    def __init__(self) -> None:
        """Create an empty table."""
        self._zone_use: dict[tuple[str, int], int] = {}
        self._link_use: dict[tuple[str, int], int] = {}

    def zone_has_room(self, zone: Zone, turn: int) -> bool:
        """Return True if one more drone fits in `zone` at end of `turn`."""
        used = self._zone_use.get((zone.name, turn), 0)
        return zone.has_capacity_for(used)

    def link_has_room(self, link: Connection, turn: int) -> bool:
        """Return True if one more drone may start crossing in `turn`."""
        used = self._link_use.get((link.name, turn), 0)
        return used < link.max_link_capacity

    def reserve_zone(self, zone: Zone, turn: int) -> None:
        """Register one drone inside `zone` at the end of `turn`."""
        if zone.capacity is None:
            return
        key = (zone.name, turn)
        self._zone_use[key] = self._zone_use.get(key, 0) + 1

    def reserve_link(self, link: Connection, turn: int) -> None:
        """Register one drone starting to cross `link` during `turn`."""
        key = (link.name, turn)
        self._link_use[key] = self._link_use.get(key, 0) + 1


@dataclass(frozen=True)
class _Node:
    """Search node: best label found for a (zone, turn) state."""

    label: Label
    prev_zone: Optional[Zone]
    prev_turn: int
    link: Optional[Connection]


class Scheduler:
    """Computes a collision-free schedule for every drone."""

    def __init__(self, graph: Graph) -> None:
        """Prepare the scheduler for `graph`."""
        self.graph = graph
        self.start = graph.found_start_zone()
        self.end = graph.found_end_zone()
        self.dist_to_end = graph.distances_to_end()

    def plan(self, nb_drones: int) -> list[list[Action]]:
        """Return one action list per drone (index 0 is drone D1)."""
        if self.start.name not in self.dist_to_end:
            raise SchedulingError("no path from start_hub to end_hub")
        horizon = (nb_drones + 2) * (self.dist_to_end[self.start.name] + 2)
        table = ReservationTable()
        schedules: list[list[Action]] = []
        for _ in range(nb_drones):
            schedules.append(self._plan_drone(table, horizon))
        return schedules

    def _plan_drone(
        self, table: ReservationTable, horizon: int
    ) -> list[Action]:
        """Plan one drone with the earliest possible arrival."""
        layers: Layers = defaultdict(dict)
        layers[0][self.start.name] = _Node((0, 0), None, 0, None)
        for turn in range(horizon + 1):
            layer = layers.get(turn)
            if layer is None:
                if turn + 1 not in layers and turn + 2 not in layers:
                    break
                continue
            if self.end.name in layer:
                return self._extract(layers, turn, table)
            for name, node in list(layer.items()):
                self._expand(table, layers, turn, name, node)
        raise SchedulingError("could not schedule all drones in time")

    def _expand(
        self,
        table: ReservationTable,
        layers: Layers,
        turn: int,
        name: str,
        node: _Node,
    ) -> None:
        """Relax every wait/move leaving the state (name, turn)."""
        zone = self.graph.get_zone(name)
        if zone is None:
            return
        waits, neg_prio = node.label
        if table.zone_has_room(zone, turn + 1):
            penalty = 0 if zone.start else 1
            self._relax(
                layers[turn + 1], zone,
                (waits + penalty, neg_prio), zone, turn, None,
            )
        for other, link in self.graph.neighbors(zone):
            if other.name not in self.dist_to_end:
                continue
            if not table.link_has_room(link, turn + 1):
                continue
            arrival = turn + other.entry_cost
            if not table.zone_has_room(other, arrival):
                continue
            bonus = -1 if other.is_priority else 0
            self._relax(
                layers[arrival], other,
                (waits, neg_prio + bonus), zone, turn, link,
            )

    @staticmethod
    def _relax(
        layer: dict[str, _Node],
        zone: Zone,
        label: Label,
        prev_zone: Zone,
        prev_turn: int,
        link: Optional[Connection],
    ) -> None:
        """Keep the best label for `zone` in `layer`."""
        known = layer.get(zone.name)
        if known is None or label < known.label:
            layer[zone.name] = _Node(label, prev_zone, prev_turn, link)

    def _extract(
        self,
        layers: Layers,
        arrival_turn: int,
        table: ReservationTable,
    ) -> list[Action]:
        """Rebuild the winning path, reserve its resources, return actions."""
        actions: list[Action] = []
        zone = self.end
        turn = arrival_turn
        while True:
            node = layers[turn][zone.name]
            prev = node.prev_zone
            if prev is None:
                break
            table.reserve_zone(zone, turn)
            if node.link is not None:
                table.reserve_link(node.link, node.prev_turn + 1)
                actions.extend(
                    self._move_actions(zone, node.link, node.prev_turn)
                )
            zone, turn = prev, node.prev_turn
        actions.reverse()
        return actions

    @staticmethod
    def _move_actions(
        zone: Zone, link: Connection, depart_turn: int
    ) -> list[Action]:
        """Return the actions of one move, in reverse chronological order."""
        first = depart_turn + 1
        if zone.entry_cost == 1:
            return [Action(first, zone, link, True, True)]
        return [
            Action(first + 1, zone, link, True, False),
            Action(first, zone, link, False, True),
        ]
