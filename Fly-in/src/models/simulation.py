from .graph import Graph
from .drone import Drone
from .zone import Zone
from .connection import Connection
from exception import SchedulingError, SimulationError
from .scheduler import Scheduler


class Simulation:
    def __init__(self, graph: Graph) -> None:
        self.graph = graph
        self.drones = self.create_drones()
        self.turn: int = 0
        self.history: list[str] = []
        self._prepared = False

    def create_drones(self) -> list[Drone]:
        start_zone = self.graph.found_start_zone()

        return [
            Drone(index + 1, start_zone) 
            for index in range(self.graph.nb_drones)
        ]
    
    def finished(self) -> bool:
        return all(drone.finished for drone in self.drones)

    def drones_in_zone(self, zone: Zone) -> list[Drone]:
        return [
            drone for drone in self.drones 
            if drone.zone == zone and not drone.in_transit
        ]

    def drones_on_connection(self, conn: Connection) -> list[Drone]:
        return [
            drone for drone in self.drones
            if drone.in_transit and drone.transit_connection == conn
        ]

    def prepare(self) -> None:
        if self.graph.found_end_zone().is_blocked:
            raise SchedulingError("the end_hub is blocked")

        schedules = Scheduler(self.graph).plan(len(self.drones))

        for drone, actions in zip(self.drones, schedules):
            drone.set_actions(actions)

        self._prepared = True

    def step(self) -> list[str]:
        if not self._prepared:
            self.prepare()

        self.turn += 1

        tokens: list[str] = []
        link_use: dict[str, int] = {}

        for drone in self.drones:
            action = drone.action_for(self.turn)

            if action is None or drone.finished:
                continue

            if action.departs:
                if not action.link.links(drone.zone.name, action.zone.name):
                    raise SimulationError(
                        f"{drone.label}: {drone.zone.name} is not linked "
                        f"to {action.zone.name}"
                    )

                name = action.link.name
                link_use[name] = link_use.get(name, 0) + 1

                if link_use[name] > action.link.max_link_capacity:
                   raise SimulationError(
                        f"link {name} over capacity in turn {self.turn}"
                    )

            tokens.append(drone.apply(action))

        self._check_zone_capacity()
        self.history.append(" ".join(tokens))
        return tokens

    def _check_zone_capacity(self) -> None:
        for zone in self.graph.zones:
            limit = zone.capacity
            if limit is None:
                continue
            if len(self.drones_in_zone(zone)) > limit:
                raise SimulationError(
                    f"zone {zone.name} over capacity in turn {self.turn}"
                )

    def run(self) -> list[str]:
        """Corre até todos terminarem; devolve o histórico completo."""
        self.prepare()
        while not self.finished():
            self.step()
        return self.history
