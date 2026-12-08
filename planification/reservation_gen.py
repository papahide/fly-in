from graph import Graph
from parser import ConnectionData


class Reservations:
    def __init__(self, graph: Graph) -> None:
        self.graph = graph
        self.zones: dict[tuple[str, int], int] = {}
        self.connections: dict[tuple[ConnectionData, int], int] = {}

    def is_free_zone(self, z_name: str, turn: int) -> bool:
        zone = self.graph.get_zone(z_name)
        free_zone: bool = False
        if zone.max_drones is None:
            free_zone = True
        elif self.zones.get((z_name, turn), 0) < zone.max_drones:
            free_zone = True
        return free_zone

    def reserve_zone(self, z_name: str, turn: int) -> None:
        self.zones[(z_name, turn)] = self.zones.get((z_name, turn), 0) + 1

    def is_free_conn(self, conn: ConnectionData, turn: int) -> bool:
        free_conn: bool = False
        if self.connections.get((conn, turn), 0) < conn.max_link_capacity:
            free_conn = True
        return free_conn

    def reserve_conn(self, conn: ConnectionData, turn: int) -> None:
        self.connections[(conn, turn)] = self.connections.get(
                                                        (conn, turn), 0) + 1
