class SimulationError(Exception):
    """Raised when a simulation rule is violated."""


class SchedulingError(SimulationError):
    """Raised when no valid schedule can be produced for a map."""
