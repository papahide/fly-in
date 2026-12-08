from drones import DroneData, DroneState
from parser import ConnectionData, ZoneType
from planification import Reservations
from graph import Graph
import errors


class Simulator:
    def __init__(self,
                 plan: dict[int, list[str]],
                 drones: dict[int, DroneData],
                 graph: Graph) -> None:
        self.plan = plan
        self.drones = drones
        self.graph = graph
        self.total_turns = self.get_total_turns()
        self.reserv = Reservations(self.graph)
        self.plan_moves: list[list[tuple[int, str]]] = []

    def get_total_turns(self) -> int:
        return max(len(route[1:]) for route in self.plan.values())

    def update_drone_state(self, drone_data: DroneData) -> None:
        if drone_data.location == self.graph.end:
            drone_data.state = DroneState.DELIVERED
        elif "-" in drone_data.location:
            drone_data.state = DroneState.IN_TRANSIT
        else:
            drone_data.state = DroneState.IN_ZONE

    def exec_simulation(self) -> list[list[tuple[int, str]]]:
        for t in range(1, self.total_turns + 1):
            drone_moves: list[tuple[int, str]] = []
            for drone_id, drone_data in self.drones.items():
                positions = self.plan[drone_id]
                if t < len(positions):
                    self._validate_moove(drone_id, t,
                                         positions[t],
                                         positions[t-1])
                    if positions[t] != positions[t-1]:
                        drone_moves.append((drone_id, positions[t]))
                    location = positions[t]
                    drone_data.location = location
                    self.update_drone_state(drone_data)
            self.plan_moves.append(drone_moves)
        return self.plan_moves

    def _search_conn_bt_zones(self,
                              zone_a: str,
                              zone_b: str) -> ConnectionData | None:
        try:
            neighbors = self.graph.get_neighbors(zone_a)
        except errors.GraphError as err:
            raise errors.SimulationError(f"\n{err}") from err
        conn = None
        for neighbor in neighbors:
            if neighbor.name == zone_b:
                conn = neighbor.connection
                break
        return conn

    def _check_and_reserve_zone(self,
                                z_name: str,
                                t: int,
                                drone_id: int) -> None:
        try:
            free_zone = self.reserv.is_free_zone(z_name, t)
        except errors.GraphError as err:
            raise errors.SimulationError(f"\n{err}") from err
        if not free_zone:
            raise errors.SimulationError(f"D{drone_id}, turn {t}: "
                                         f"{z_name} zone is full.")
        self.reserv.reserve_zone(z_name, t)

    def _check_and_reserve_conn(self,
                                conn: ConnectionData,
                                t: int,
                                drone_id: int) -> None:
        try:
            free_conn = self.reserv.is_free_conn(conn, t)
        except errors.GraphError as err:
            raise errors.SimulationError(f"\n{err}") from err
        if not free_conn:
            raise errors.SimulationError(f"D{drone_id}, turn {t}: "
                                         f"{conn.zone_a}-{conn.zone_b} "
                                         "connection is full.")
        self.reserv.reserve_conn(conn, t)

    def _validate_moove(self,
                        drone_id: int,
                        t: int,
                        curr_pos: str,
                        prev_pos: str) -> None:
        if "-" in curr_pos and "-" in prev_pos:
            raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                         "Drones can't stay in "
                                         "connection more than one turn")
        if "-" not in curr_pos and "-" in prev_pos:
            prev_zone_a, prev_zone_b = prev_pos.split("-")
            try:
                zone = self.graph.get_zone(curr_pos)
            except errors.GraphError as err:
                raise errors.SimulationError(f"\n{err}") from err
            if not ((prev_zone_a == curr_pos or prev_zone_b == curr_pos)
                    and (zone.z_type is ZoneType.RESTRICTED)):
                raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                             "If previous position is a "
                                             "connection and "
                                             "current is a zone: \n"
                                             "- The connection has to "
                                             "be between "
                                             "the current zone and another.\n"
                                             "- The current zone has to "
                                             "be restricted")
            conn = self._search_conn_bt_zones(prev_zone_a, prev_zone_b)
            if conn:
                self._check_and_reserve_conn(conn, t, drone_id)
                self._check_and_reserve_zone(curr_pos, t, drone_id)
            else:
                raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                             "Connection can't be None "
                                             "if previous position was "
                                             "a connection")
        if "-" in curr_pos and "-" not in prev_pos:
            curr_zone_a, curr_zone_b = curr_pos.split("-")
            if not (curr_zone_a == prev_pos or curr_zone_b == prev_pos):
                raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                             "If previous position is a "
                                             "zone and "
                                             "current is a connection: \n"
                                             "- The connection has to "
                                             "be between "
                                             "the previous zone and "
                                             "another.\n")
            next_zone = (curr_zone_b
                         if curr_zone_a == prev_pos
                         else curr_zone_a)
            try:
                zone = self.graph.get_zone(next_zone)
            except errors.GraphError as err:
                raise errors.SimulationError(f"\n{err}") from err
            if not (zone.z_type is ZoneType.RESTRICTED):
                raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                             "If previous position is a "
                                             "zone and "
                                             "current is a connection: \n"
                                             "- The next zone has to "
                                             "be restricted")
            conn = self._search_conn_bt_zones(curr_zone_a, curr_zone_b)
            if conn:
                self._check_and_reserve_conn(conn, t, drone_id)
            else:
                raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                             "Connection can't be None "
                                             "if current position is "
                                             "a connection")
        if "-" not in curr_pos and "-" not in prev_pos:
            if curr_pos == prev_pos:
                self._check_and_reserve_zone(curr_pos, t, drone_id)
            else:
                conn = self._search_conn_bt_zones(curr_pos, prev_pos)
                if conn is None:
                    raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                                 f"{prev_pos} zone and "
                                                 f"{curr_pos} zone are "
                                                 "not connected")
                try:
                    zone = self.graph.get_zone(curr_pos)
                except errors.GraphError as err:
                    raise errors.SimulationError(f"\n{err}") from err
                if zone.z_type is ZoneType.RESTRICTED:
                    raise errors.SimulationError(f"D{drone_id} in {t} turn:\n"
                                                 "If the current zone is "
                                                 "RESTRICTED, turns have "
                                                 "to be: [prev_zone, "
                                                 "prev_zone-curr_zone, "
                                                 "curr_zone]")
                self._check_and_reserve_zone(curr_pos, t, drone_id)
                self._check_and_reserve_conn(conn, t, drone_id)
