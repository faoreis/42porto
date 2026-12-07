class Connection:
    def __init__(
        self,
        zone1: str,
        zone2: str,
        max_link_capacity: int = 1
    ) -> None:
        self.zone1 = zone1
        self.zone2 = zone2
        self.max_link_capacity = max_link_capacity

    @property
    def name(self) -> str:
        """Return the connection name used in the simulation output."""
        return f"{self.zone1}-{self.zone2}"

    def other(self, zone_name: str) -> str:
        return self.zone2 if zone_name == self.zone1 else self.zone1

    def links(self, name_a: str, name_b: str) -> bool:
        """Return True if this connection joins the two named zones."""
        return {self.zone1, self.zone2} == {name_a, name_b}

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Connection):
            return NotImplemented
        return self.links(other.zone1, other.zone2)

    def __hash__(self) -> int:
        return hash(frozenset((self.zone1, self.zone2)))
