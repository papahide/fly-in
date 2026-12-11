from graph import Graph
from parser import ConnectionData


class Reservations:
    """Track drone occupancy and check zone and connection capacities per turn.

    Attributes:
        graph: Graph used to look up zone capacities.
        zones: Map each (zone, turn) pair to the number of drones occupying it.
        connections: Map each (connection, turn) pair to the number of drones
            occupying it.
    """

    def __init__(self, graph: Graph) -> None:
        """Create a reservation tracker for a graph.

        Args:
            graph: Graph used to look up zone capacities.
        """
        self.graph = graph
        self.zones: dict[tuple[str, int], int] = {}
        self.connections: dict[tuple[ConnectionData, int], int] = {}

    def is_free_zone(self, z_name: str, turn: int) -> bool:
        """Check whether another drone can occupy a zone during a turn.

        Zones without a capacity limit, such as start and end zones, always
        have room.

        Args:
            z_name: Name of the zone to check.
            turn: Turn to check.

        Returns:
            Whether the zone has room for one more drone.

        Raises:
            GraphError: If the zone does not exist in the graph.
        """
        zone = self.graph.get_zone(z_name)
        free_zone: bool = False
        if zone.max_drones is None:
            free_zone = True
        elif self.zones.get((z_name, turn), 0) < zone.max_drones:
            free_zone = True
        return free_zone

    def reserve_zone(self, z_name: str, turn: int) -> None:
        """Add a drone to a zone's reservation count for a turn.

        Do not check capacity here; the caller must check that the zone has
        room before reserving it.

        Args:
            z_name: Name of the zone to reserve.
            turn: Turn for which to reserve the zone.
        """
        self.zones[(z_name, turn)] = self.zones.get((z_name, turn), 0) + 1

    def is_free_conn(self, conn: ConnectionData, turn: int) -> bool:
        """Check whether another drone can use a connection during a turn.

        Compare its reservation count with ``max_link_capacity``.

        Args:
            conn: Connection to check.
            turn: Turn to check.

        Returns:
            Whether the connection has room for one more drone.
        """
        free_conn: bool = False
        if self.connections.get((conn, turn), 0) < conn.max_link_capacity:
            free_conn = True
        return free_conn

    def reserve_conn(self, conn: ConnectionData, turn: int) -> None:
        """Add a drone to a connection's reservation count for a turn.

        Do not check capacity here; the caller must check that the connection
        has room before reserving it.

        Args:
            conn: Connection to reserve.
            turn: Turn for which to reserve the connection.
        """
        self.connections[(conn, turn)] = self.connections.get(
                                                        (conn, turn), 0) + 1
