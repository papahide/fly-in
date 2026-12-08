from parser import ZoneData, MapData, ZoneType
from .graph_structs import Neighbor
import errors


class Graph:
    def __init__(self, the_map: MapData) -> None:
        self.valid_zones: dict[str, ZoneData] = {}
        self.blocked_zones: dict[str, ZoneData] = {}
        self._organize_zones(the_map)
        self.neighbors = self._calc_neighbors(the_map, self.valid_zones)
        self.start: str = the_map.start.name
        self.end: str = the_map.end.name
        self._validate_start_end()

    def _organize_zones(self, the_map: MapData) -> None:
        for name, zone in the_map.zones.items():
            if zone.z_type is ZoneType.BLOCKED:
                self.blocked_zones[name] = zone
            else:
                self.valid_zones[name] = zone

    def _validate_zone(self,
                       zone: str,
                       info: str) -> None:
        if zone not in self.valid_zones:
            raise errors.GraphError(f"Error getting {info} for "
                                    f"'{zone}' zone:\n"
                                    f"'{zone}' zone does not exist, "
                                    "is invalid or is blocked")

    def _validate_start_end(self) -> None:
        if self.start not in self.valid_zones:
            raise errors.BlockedEndpointError(f"Start zone {self.start} "
                                              "is not a valid zone\n"
                                              "Start zone can't be BLOCKED")
        if self.end not in self.valid_zones:
            raise errors.BlockedEndpointError(f"End zone {self.end} is not "
                                              "a valid zone\n"
                                              "End zone can't be BLOCKED")

    @staticmethod
    def _calc_neighbors(the_map: MapData,
                        v_zones: dict[str, ZoneData]) -> dict[str,
                                                              list[Neighbor]]:
        neighbors: dict[str, list[Neighbor]] = {
            name: [] for name in v_zones
        }
        for conex in the_map.connections:
            if conex.zone_a not in v_zones or conex.zone_b not in v_zones:
                continue
            neighbors[conex.zone_a].append(Neighbor(conex.zone_b, conex))
            neighbors[conex.zone_b].append(Neighbor(conex.zone_a, conex))
        return neighbors

    def get_neighbors(self, zone: str) -> list[Neighbor]:
        self._validate_zone(zone, "neighbors")
        return self.neighbors[zone].copy()

    def get_zone(self, zone: str) -> ZoneData:
        self._validate_zone(zone, "zone data")
        return self.valid_zones[zone]
