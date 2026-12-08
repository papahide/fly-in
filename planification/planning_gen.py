from .reservation_gen import Reservations
from graph import Graph, Route
from drones import DroneData
from parser import ConnectionData
from parser import ZoneType


class Planner:
    def __init__(self,
                 graph: Graph,
                 route: Route,
                 drones: dict[int, DroneData]) -> None:
        self.graph = graph
        self.route = route
        self.r_conn = self.get_route_connections()
        self.drones = drones
        self.reserv = Reservations(graph)
        self.plan: dict[int, list[str]] = {}

    def get_route_connections(self) -> list[ConnectionData]:
        conn_limit: list[ConnectionData] = []
        for curr_zone, next_zone in zip(self.route.path, self.route.path[1:]):
            neighbors = self.graph.get_neighbors(curr_zone)
            for neighbor in neighbors:
                if neighbor.name == next_zone:
                    conn_limit.append(neighbor.connection)
                    break
        return conn_limit

    def can_depart(self, d: int) -> bool:
        turn = d
        for conn, z_name in zip(self.r_conn, self.route.path[1:]):
            zone = self.graph.get_zone(z_name)
            if zone.z_type is not ZoneType.RESTRICTED:
                if (self.reserv.is_free_conn(conn, turn + 1)
                        and self.reserv.is_free_zone(zone.name, turn + 1)):
                    turn += 1
                else:
                    return False
            else:
                if ((self.reserv.is_free_conn(conn, turn + 1)
                        and self.reserv.is_free_conn(conn, turn + 2))
                        and self.reserv.is_free_zone(zone.name, turn + 2)):
                    turn += 2
                else:
                    return False
        return True

    def create_drone_plan(self, d: int) -> list[str]:
        turn = d
        drone_plan: list[str] = [self.graph.start] * (d + 1)
        for conn, z_name in zip(self.r_conn, self.route.path[1:]):
            zone = self.graph.get_zone(z_name)
            if zone.z_type is not ZoneType.RESTRICTED:
                self.reserv.reserve_conn(conn, turn + 1)
                self.reserv.reserve_zone(z_name, turn + 1)
                drone_plan.append(z_name)
                turn += 1
            else:
                self.reserv.reserve_conn(conn, turn + 1)
                self.reserv.reserve_conn(conn, turn + 2)
                self.reserv.reserve_zone(z_name, turn + 2)
                drone_plan.append(f"{conn.zone_a}-{conn.zone_b}")
                drone_plan.append(z_name)
                turn += 2
        return drone_plan

    def create_plan(self) -> dict[int, list[str]]:
        for drone_id in self.drones:
            d = 0
            while not self.can_depart(d):
                d += 1
            self.plan[drone_id] = self.create_drone_plan(d)
        return self.plan
