"""Prints the simulation output, one line per turn, optionally coloured."""

import data.input_config.input_structure as input_config
from models import Graph


class TurnPrinter:
    """Formats the movement tokens of each turn.

    Output follows the subject format (`D1-roof1 D2-corridorA`). When
    colours are enabled every token takes the colour of its destination
    zone; a drone still in flight shows the connection name in yellow.
    """

    RESET = "\033[0m"
    FLIGHT = "\033[38;5;226m"

    def __init__(self, graph: Graph, color: bool = True) -> None:
        """Create a printer for `graph`; `color` toggles ANSI colours."""
        self.graph = graph
        self.color = color

    def _paint(self, token: str) -> str:
        """Return `token` wrapped in the colour of its destination."""
        _, _, target = token.partition("-")
        zone = self.graph.get_zone(target)
        if zone is None:
            return f"{self.FLIGHT}{token}{self.RESET}"
        index = input_config.ANSI_COLORS_NAMES.get(zone.color or "", 15)
        return f"\033[38;5;{index}m{token}{self.RESET}"

    def format_line(self, tokens: list[str]) -> str:
        """Return one output line for the given tokens."""
        if not self.color:
            return " ".join(tokens)
        return " ".join(self._paint(token) for token in tokens)

    def print_turn(self, tokens: list[str]) -> None:
        """Print one turn on stdout."""
        print(self.format_line(tokens))
