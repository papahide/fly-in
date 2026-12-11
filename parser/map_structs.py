from dataclasses import dataclass
from enum import Enum


class ZoneType(Enum):
    """Enumerate the zone types defined by the subject.

    Attributes:
        NORMAL: A zone that can be crossed in one turn.
        BLOCKED: An inaccessible zone.
        RESTRICTED: A zone that takes two turns to cross.
        PRIORITY: A zone preferred during path searches.
    """

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


@dataclass(frozen=True)
class ZoneData:
    """Represent a zone on the map.

    Attributes:
        name: Name of the zone.
        pos_x: Horizontal map coordinate.
        pos_y: Vertical map coordinate.
        z_type: Type of the zone.
        color: Optional display color for the zone.
        max_drones: Maximum drones allowed in the zone; None means unlimited,
            as for start and end zones.
    """

    name: str
    pos_x: int
    pos_y: int
    z_type: ZoneType = ZoneType.NORMAL
    color: str | None = None
    max_drones: int | None = 1


@dataclass(frozen=True)
class ConnectionData:
    """Represent a bidirectional connection between two zones.

    Attributes:
        zone_a: First zone, in the order listed in the map file.
        zone_b: Second zone, in the order listed in the map file.
        max_link_capacity: Maximum drones allowed on the connection at once.
    """

    zone_a: str
    zone_b: str
    max_link_capacity: int = 1


@dataclass(frozen=True)
class MapData:
    """Store all map data validated by the parser.

    Attributes:
        nb_drones: Number of drones to plan for the map.
        start: Starting zone, also included in ``zones``.
        end: Destination zone, also included in ``zones``.
        zones: Map of zone names to their data, including start and end.
        connections: Connections between zones.
    """

    nb_drones: int
    start: ZoneData
    end: ZoneData
    zones: dict[str, ZoneData]
    connections: list[ConnectionData]
