from typing import Optional


class Zone:
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        start: bool = False,
        end: bool = False,
        color: Optional[str] = None,
        max_drones: Optional[int] = 1,
        type_zone: str = "normal"
    ) -> None:
        self.name = name
        self.x = x
        self.y = y
        self.start = start
        self.end = end
        self.color = color
        self.max_drones = max_drones
        self.type_zone = type_zone

    @property
    def is_blocked(self) -> bool:
        return self.type_zone == "blocked"

    @property
    def is_restricted(self) -> bool:
        return self.type_zone == "restricted"

    @property
    def is_priority(self) -> bool:
        return self.type_zone == "priority"

    @property
    def entry_cost(self) -> int:
        return 2 if self.is_restricted else 1

    @property
    def capacity(self) -> Optional[int]:
        if self.start or self.end:
            return None
        return self.max_drones

    def has_capacity_for(self, current_count: int) -> bool:
        limit = self.capacity
        return limit is None or current_count < limit
