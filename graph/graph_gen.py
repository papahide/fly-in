from parser import ZoneData, MapData, ZoneType
from .graph_structs import Neighbor
import errors


class Graph:
    """Build a self-contained adjacency list from validated map data.

    Keep blocked zones separately and exclude them from searches. Store the
    map data needed by later steps in the graph.

    Attributes:
        valid_zones: Zones available to graph searches.
        blocked_zones: Blocked zones excluded from searches.
        neighbors: Adjacency list of neighboring zones and connections.
        start: Name of the start zone.
        end: Name of the end zone.
    """

    def __init__(self, the_map: MapData) -> None:
        """Create a graph from validated map data.

        Args:
            the_map: Validated map data used to build the graph.

        Raises:
            BlockedEndpointError: If the start or end zone is blocked.
        """
        self.valid_zones: dict[str, ZoneData] = {}
        self.blocked_zones: dict[str, ZoneData] = {}
        self._organize_zones(the_map)
        self.neighbors = self._calc_neighbors(the_map, self.valid_zones)
        self.start: str = the_map.start.name
        self.end: str = the_map.end.name
        self._validate_start_end()

    def _organize_zones(self, the_map: MapData) -> None:
        """Separate blocked zones from zones available to searches.

        Args:
            the_map: Map data containing the zones to organize.
        """
        for name, zone in the_map.zones.items():
            if zone.z_type is ZoneType.BLOCKED:
                self.blocked_zones[name] = zone
            else:
                self.valid_zones[name] = zone

    def _validate_zone(self,
                       zone: str,
                       info: str) -> None:
        """Check that a zone is available in the graph.

        Args:
            zone: Name of the zone to validate.
            info: Context to include in a validation error.

        Raises:
            GraphError: If the zone is missing or blocked.
        """
        if zone not in self.valid_zones:
            raise errors.GraphError(f"Error getting {info} for "
                                    f"'{zone}' zone:\n"
                                    f"'{zone}' zone does not exist, "
                                    "is invalid or is blocked")

    def _validate_start_end(self) -> None:
        """Check that the start and end zones are available for searches.

        Raises:
            BlockedEndpointError: If either endpoint is blocked or invalid.
        """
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
        """Build an adjacency list for connections between available zones.

        Register each connection at both endpoints and omit connections that
        touch blocked zones.

        Args:
            the_map: Map data containing the connections.
            v_zones: Zones available to graph searches.

        Returns:
            An adjacency list indexed by zone name.
        """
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
        """Get a copy of a zone's neighboring zones and connections.

        Args:
            zone: Name of the zone to look up.

        Returns:
            A copy of the zone's neighbors.

        Raises:
            GraphError: If the zone is missing or blocked.
        """
        self._validate_zone(zone, "neighbors")
        return self.neighbors[zone].copy()

    def get_zone(self, zone: str) -> ZoneData:
        """Get the data for an available zone.

        Args:
            zone: Name of the zone to look up.

        Returns:
            The zone data.

        Raises:
            GraphError: If the zone is missing or blocked.
        """
        self._validate_zone(zone, "zone data")
        return self.valid_zones[zone]
