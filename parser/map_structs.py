from dataclasses import dataclass
from enum import Enum


class ZoneType(Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


@dataclass(frozen=True)
class ZoneData:
    name: str
    pos_x: int
    pos_y: int
    z_type: ZoneType = ZoneType.NORMAL
    color: str | None = None
    max_drones: int | None = 1


@dataclass(frozen=True)
class ConnectionData:
    zone_a: str
    zone_b: str
    max_link_capacity: int = 1


@dataclass(frozen=True)
class MapData:
    nb_drones: int
    start: ZoneData
    end: ZoneData
    zones: dict[str, ZoneData]
    connections: list[ConnectionData]
