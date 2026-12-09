from parser import input_file
from visualization import TerminalRenderer, TurnPrinter
from exception import InputError, SimulationError
from models import Simulation, Graph
import sys
from typing import Optional
import argparse
from pathlib import Path


def choose_map() -> str:
    """List the maps found in data/maps and let the user pick one."""
    maps_dir = Path(__file__).resolve().parent / "data" / "maps"
    maps = sorted(maps_dir.glob("*/*.txt"))
    if not maps:
        raise InputError(f"no maps found in {maps_dir}")
    for number, path in enumerate(maps, start=1):
        print(f"{number:2d}) {path.relative_to(maps_dir)}")
    while True:
        answer = input("Choose a map number: ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(maps):
            return str(maps[int(answer) - 1])
        print("Invalid choice.")


def run_text(graph: Graph, simulation: Simulation) -> None:
    """Print one line of movements per turn."""
    printer = TurnPrinter(graph, color=sys.stdout.isatty())
    while not simulation.finished():
        printer.print_turn(simulation.step())


def run_visual(graph: Graph, simulation: Simulation) -> None:
    """Draw the network every turn; Enter advances to the next turn."""
    renderer = TerminalRenderer(graph, 8, 12)
    renderer.render(simulation)
    print("Press Enter to advance each turn...")
    wait_for_enter()
    while not simulation.finished():
        renderer.render(simulation, simulation.step())
        wait_for_enter()
    print("\n".join(simulation.history))


def wait_for_enter() -> None:
    """Pause until Enter is pressed (does nothing if stdin is closed)."""
    try:
        input()
    except EOFError:
        pass


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="fly-in")
    parser.add_argument(
        "map_file", nargs="?",
        help="map file (omit it to choose from a list)",
    )
    parser.add_argument(
        "--visual", action="store_true",
        help="animate the network in the terminal (Enter = next turn)",
    )
    args = parser.parse_args(argv)
    try:
        graph = input_file(args.map_file or choose_map())
        simulation = Simulation(graph)
        simulation.prepare()
        if args.visual:
            run_visual(graph, simulation)
        else:
            run_text(graph, simulation)
    except (InputError, SimulationError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nInterrupted.", file=sys.stderr)
        return 130
    print(f"Total turns: {simulation.turn}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
