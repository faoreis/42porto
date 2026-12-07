from exception import InputError
from models import Zone, Connection
import data.input_config.input_structure as input_config
from typing import Optional


def ft_validator_nb_drones(line: str, line_number: int) -> int:
    parts = line.split(":", 1)

    if len(parts) != 2:
        raise InputError(
            "nb_drones - Invalid format. Expected 'nb_drones: <number>'",
            line_number
        )

    number_part = parts[1].strip()

    try:
        nbrones = int(number_part)
    except ValueError as error:
        raise InputError(
            f"nb_drones '{number_part}' is not a valid number, {error}",
            line_number
        )

    if nbrones <= 0:
        raise InputError(
            "nb_drones - The number of drones must be greater than 0",
            line_number
        )

    return nbrones


def ft_valid_name(name: str, line_number: int) -> str:
    name_clean = name.strip()

    if not name_clean:
        raise InputError(
            f"Zone name '{name_clean}' cannot be empty",
            line_number
        )

    if "-" in name_clean:
        raise InputError(
            f"Zone name '{name_clean}' cannot contain dashes",
            line_number
        )

    if " " in name_clean:
        raise InputError(
            f"Zone name '{name_clean}' cannot contain spaces",
            line_number
        )

    return name_clean


def _split_metadata(text: str, line_number: int) -> tuple[str, Optional[str]]:
    text = text.strip()
    if "[" not in text and "]" not in text:
        return text, None
    if (
        not text.endswith("]")
        or text.count("[") != 1
        or text.count("]") != 1
    ):
        raise InputError(
            "Invalid metadata block. Expected '[key=value ...]' "
            "at the end of the line",
            line_number,
        )
    start = text.index("[")
    return text[:start].strip(), text[start + 1:-1]


def _positive_int(key: str, value: str, line_number: int) -> int:
    """Convert `value` to a strictly positive integer."""
    try:
        number = int(value)
    except ValueError:
        raise InputError(
            f"Invalid metadata {key} - '{value}' is not an integer",
            line_number,
        )
    if number <= 0:
        raise InputError(
            f"Invalid metadata {key} - must be a positive integer",
            line_number,
        )
    return number


def _metadata_pairs(metadata: str, line_number: int) -> list[tuple[str, str]]:
    """Split 'a=1 b=2' into [('a', '1'), ('b', '2')]."""
    pairs: list[tuple[str, str]] = []
    for param in metadata.split():
        key, sep, value = param.partition("=")
        if not sep or not key or not value:
            raise InputError(
                f"Invalid metadata format: '{param}'. Expected 'key=value'",
                line_number,
            )
        pairs.append((key.strip().lower(), value.strip()))
    return pairs


def ft_validator_metadata_zone(
    metadata: str,
    line_number: int
) -> tuple[Optional[str], int, str]:
    color: Optional[str] = None
    max_drones: int = 1
    type_zone: str = "normal"

    for key, value in _metadata_pairs(metadata, line_number):
        if key == "color":
            color = value.lower()
        elif key == "max_drones":
            max_drones = _positive_int(key, value, line_number)
        elif key == "zone":
            if value not in input_config.zone_types:
                raise InputError(
                    f"Invalid metadata zone - Invalid zone type: {value}. "
                    f"Expected one of {', '.join(input_config.zone_types)}",
                    line_number)
            type_zone = value
        else:
            raise InputError(
                f"Invalid metadata '{key}'. "
                "Expected 'color', 'max_drones', or 'zone'",
                line_number)

    return color, max_drones, type_zone


def ft_validator_zone(
    line_zone: str,
    line_number: int,
    start: bool = False,
    end: bool = False
) -> Zone:

    try:
        prefix, data_zone = line_zone.split(":", 1)
    except ValueError:
        raise InputError(
            "format is invalid - Zone line missing ':'",
            line_number
        )

    body, metadata = _split_metadata(data_zone, line_number)

    if not body:
        raise InputError(
            f"{prefix.strip()} - missing name and coordinates",
            line_number
        )

    params = body.split()
    if len(params) != 3:
        raise InputError(
            f"{prefix.strip()} - Invalid format. Expected '<name> <x> <y>'",
            line_number
        )

    name = ft_valid_name(params[0], line_number)

    try:
        x = int(params[1])
        y = int(params[2])
    except ValueError as error:
        raise InputError(f"Invalid coordinates: {error}", line_number)

    color: Optional[str] = None
    max_drones = 1
    type_zone = "normal"

    if metadata is not None:
        color, max_drones, type_zone = ft_validator_metadata_zone(
            metadata, line_number
        )

    return Zone(name, x, y, start, end, color, max_drones, type_zone)


def ft_validator_metadata_connection(metadata: str, line_number: int) -> int:
    max_link_capacity = 1

    for key, value in _metadata_pairs(metadata, line_number):
        if key != "max_link_capacity":
            raise InputError(
                f"Unknown connection metadata key '{key}'. "
                "Only 'max_link_capacity' is allowed",
                line_number,
            )

        max_link_capacity = _positive_int(key, value, line_number)

    return max_link_capacity


def ft_validator_connection(
    connection: str,
    zones: list[Zone],
    line_number: int
) -> Connection:
    try:
        _, connection_params = connection.split(":", 1)
    except ValueError:
        raise InputError("Connection line missing ':'", line_number)

    body, metadata = _split_metadata(connection_params, line_number)

    if not body:
        raise InputError("Connection - missing zone names", line_number)

    names = body.split("-")

    if len(names) != 2:
        raise InputError(
            "Connection - Invalid format. Expected 'zone1-zone2'",
            line_number
        )

    zone1, zone2 = names[0].strip(), names[1].strip()

    if not zone1 or not zone2:
        raise InputError(
            "Connection - Zone names cannot be empty",
            line_number
        )

    known_zone_names = {zone.name for zone in zones}

    for name in (zone1, zone2):
        if name not in known_zone_names:
            raise InputError(
                f"Connection - Zone '{name}' does not exist",
                line_number
            )

    if zone1 == zone2:
        raise InputError(
            "Connection - Zone names cannot be the same",
            line_number
        )

    max_link_capacity = 1

    if metadata is not None:
        max_link_capacity = ft_validator_metadata_connection(
            metadata, line_number
        )

    return Connection(zone1, zone2, max_link_capacity)


def ft_connection_exists(
    connection: Connection,
    connections: list[Connection]
) -> bool:
    return connection not in connections
