from .zone import Zone
from .action import Action
from .connection import Connection
from typing import Optional


class Drone:
    def __init__(self, drone_id: int, start_zone: Zone):
        self.drone_id = drone_id
        self.zone = start_zone
        self.finished = False
        self.in_transit = False
        self.transit_connection: Optional[Connection] = None
        self.transit_target: Optional[Zone] = None
        self._actions: dict[int, Action] = {}

    @property
    def label(self) -> str:
        return f"D{self.drone_id}"

    def next_zone(self) -> Zone:
        if not self.path or self.index + 1 >= len(self.path):
            return None
        return self.path[self.index + 1]

    def set_actions(self, actions: list[Action]) -> None:
        self._actions = {action.turn: action for action in actions}

    def action_for(self, turn: int) -> Optional[Action]:
        return self._actions.get(turn)

    def occupies_zone(self) -> bool:
        return not self.finished and not self.in_transit

    def apply(self, action: Action) -> str:
        """Execute an action and return its output token."""
        if action.arrives:
            self.zone = action.zone
            self.in_transit = False
            self.transit_connection = None
            self.transit_target = None
            self.finished = action.zone.end
        else:
            self.in_transit = True
            self.transit_connection = action.link
            self.transit_target = action.zone
        return action.token(self.label)

    def begin_transit(
            self,
            connection: Connection,
            target: Zone,
            turns: int = 2
            ) -> None:
        self.in_transit = True
        self.transit_remaining = turns
        self.transit_connection = connection
        self.transit_target = target

    def advance_transit(self) -> str:
        """
        Avança 1 turno em trânsito.
        Devolve o token de output deste turno.
        """
        assert self.in_transit and self.transit_target is not None
        self.transit_remaining -= 1

        if self.transit_remaining > 0:
            # Ainda na connection
            assert self.transit_connection is not None
            conn = self.transit_connection
            return f"{self.label}-{conn.zone1}-{conn.zone2}"

        # Chega agora
        return self._arrive()

    def _arrive(self) -> str:
        assert self.transit_target is not None
        target = self.transit_target
        self.zone = target
        self.index += 1
        self.in_transit = False
        self.transit_remaining = 0
        self.transit_connection = None
        self.transit_target = None
        if target.end:
            self.finished = True
        return f"{self.label}-{target.name}"

    def move_to(self, zone: Zone) -> str:
        """Movimento de 1 turno (normal / priority)."""
        self.zone = zone
        self.index += 1
        if zone.end:
            self.finished = True
        return f"{self.label}-{zone.name}"
