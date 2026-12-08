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

    def set_actions(self, actions: list[Action]) -> None:
        self._actions = {action.turn: action for action in actions}

    def action_for(self, turn: int) -> Optional[Action]:
        return self._actions.get(turn)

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

