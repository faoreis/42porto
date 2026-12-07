from dataclasses import dataclass
from .connection import Connection
from .zone import Zone


@dataclass(frozen=True)
class Action:
    turn: int
    zone: Zone
    link: Connection
    arrives: bool
    departs: bool

    def token(self, label: str) -> str:
        """Return the output token, e.g. `D1-roof1` or `D1-a-b`."""
        if self.arrives:
            return f"{label}-{self.zone.name}"
        return f"{label}-{self.link.name}"
