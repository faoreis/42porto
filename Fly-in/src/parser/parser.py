from models import Graph, Zone, Connection
from exception import InputError
from .validator import (
    ft_validator_nb_drones,
    ft_validator_zone,
    ft_validator_connection,
    ft_connection_exists
)


def open_file(file: str) -> list[tuple[int, str]]:
    lines: list[tuple[int, str]] = []
    try:
        with open(file, "r") as content:
            for idx, raw_line in enumerate(content, start=1):
                if "#" in raw_line:
                    raw_line = raw_line[: raw_line.index("#")]
                cleaned = raw_line.strip()
                if cleaned:
                    lines.append((idx, cleaned))
    except FileNotFoundError as error:
        raise InputError(error)
    except PermissionError as error:
        raise InputError(error)
    except OSError as error:
        raise InputError(error)

    return lines


def _add_zone(
    zones: list[Zone],
    zone: Zone,
    line_number: int
) -> None:
    if any(known.name == zone.name for known in zones):
        raise InputError(f"Zone {zone.name} already exists", line_number)
    zones.append(zone)


def ft_valid_input(inputlines: list[tuple[int, str]]) -> Graph:
    nbdrones = 0
    seen_nb = start_hub = end_hub = False
    zones: list[Zone] = []
    connections: list[Connection] = []

    for index, (line_number, line) in enumerate(inputlines):
        if index == 0 and not line.startswith("nb_drones:"):
            raise InputError(
                "The first line must define 'nb_drones: <number>'",
                line_number
                )

        if line.startswith("nb_drones:"):
            if seen_nb:
                raise InputError("More than one nb_drones", line_number)

            nbdrones = ft_validator_nb_drones(line, line_number)
            seen_nb = True
        elif line.startswith("start_hub:"):
            if start_hub:
                raise InputError("More than one start_hub", line_number)

            _add_zone(
                zones,
                ft_validator_zone(line, line_number, start=True),
                line_number
            )
            start_hub = True
        elif line.startswith("end_hub:"):
            if end_hub:
                raise InputError("More than one end_hub", line_number)

            _add_zone(
                zones,
                ft_validator_zone(line, line_number, end=True),
                line_number
            )

            end_hub = True
        elif line.startswith("hub:"):
            _add_zone(zones, ft_validator_zone(line, line_number), line_number)
        elif line.startswith("connection:"):
            connection = ft_validator_connection(line, zones, line_number)
            if not ft_connection_exists(connection, connections):
                raise InputError(
                    f"Connection: {connection.name} - Already exists",
                    line_number
                )

            connections.append(connection)
        else:
            raise InputError(
                f"Invalid line in input file: {line}",
                line_number
            )

    if not seen_nb:
        raise InputError("Missing required 'nb_drones:' definition")
    if not start_hub:
        raise InputError("Missing required 'start_hub:' definition")
    if not end_hub:
        raise InputError("Missing required 'end_hub:' definition")

    return Graph(nbdrones, zones, connections)


def input_file(namefile: str) -> Graph:
    lines = open_file(namefile)

    if not lines:
        raise InputError(
            "Empty file or file contains only comments/blank lines"
        )

    return ft_valid_input(lines)
