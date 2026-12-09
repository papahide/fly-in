from .reservation_gen import Reservations
from parser import ZoneType, ConnectionData
from graph import Graph
import heapq
import errors


class TimePathFinder:
    def __init__(self, graph: Graph, reserv: Reservations) -> None:
        self.graph = graph
        self.reserv = reserv

    def _possible_moves(self, z_name: str, t: int) -> list[tuple[str, int]]:
        moves: list[tuple[str, int]] = []
        if self.reserv.is_free_zone(z_name, t + 1):
            moves.append((z_name, t + 1))
        neighbors = self.graph.get_neighbors(z_name)
        for neighbor in neighbors:
            n_zone = self.graph.get_zone(neighbor.name)
            if n_zone.z_type is not ZoneType.RESTRICTED:
                if (self.reserv.is_free_conn(neighbor.connection, t + 1)
                        and self.reserv.is_free_zone(neighbor.name, t + 1)):
                    moves.append((neighbor.name, t + 1))
            else:
                if ((self.reserv.is_free_conn(neighbor.connection, t + 1)
                        and self.reserv.is_free_conn(
                            neighbor.connection, t + 2))
                        and self.reserv.is_free_zone(neighbor.name, t + 2)):
                    moves.append((neighbor.name, t + 2))
        return moves

    def search_engine(self,
                      start: str,
                      end: str,
                      max_turn: int) -> tuple[tuple[str, int],
                                              dict[tuple[str, int],
                                                   tuple[str, int] | None]]:
        queue: list[tuple[int, int, str]] = [(0, 0, start)]
        best_cost: dict[tuple[str, int], int] = {(start, 0): 0}
        father_zone: dict[tuple[str, int],
                          tuple[str, int] | None] = {(start, 0): None}
        while queue:
            turn, priority, zone = heapq.heappop(queue)
            if priority > best_cost[(zone, turn)]:
                continue
            if zone == end:
                return (zone, turn), father_zone
            if turn > max_turn:
                continue
            states = self._possible_moves(zone, turn)
            for name, next_turn in states:
                new_priority = priority
                next_zone = self.graph.get_zone(name)
                if next_zone.z_type is ZoneType.PRIORITY and name != zone:
                    new_priority -= 1
                if ((name, next_turn) not in best_cost
                        or new_priority < best_cost[(name, next_turn)]):
                    best_cost[(name, next_turn)] = new_priority
                    father_zone[(name, next_turn)] = (zone, turn)
                    heapq.heappush(queue, (next_turn, new_priority, name))
        raise errors.PathNotFoundError("Path error: No path was "
                                       "found for this map. "
                                       "Check the map and retry")

    def get_states(self,
                   final_state: tuple[str, int],
                   father_zone: dict[tuple[str, int],
                                     tuple[str,
                                           int] | None]) -> list[tuple[str,
                                                                       int]]:
        state: tuple[str, int] | None = final_state
        path: list[tuple[str, int]] = []
        while state is not None:
            path.append(state)
            state = father_zone[state]
        return path[::-1]

    def _to_positions(self, states: list[tuple[str, int]]) -> list[str]:
        positions: list[str] = [states[0][0]]
        for (zone1, t1), (zone2, t2) in zip(states, states[1:]):
            if t2 - t1 == 2:
                conn = self._get_connection(zone1, zone2)
                positions.append(f"{conn.zone_a}-{conn.zone_b}")
            positions.append(zone2)
        return positions

    def _get_connection(self, zone_a: str, zone_b: str) -> ConnectionData:
        neighbors = self.graph.get_neighbors(zone_a)
        for neighbor in neighbors:
            if neighbor.name == zone_b:
                return neighbor.connection
        raise errors.GraphError("No path was found because "
                                "there is no connection "
                                f"between {zone_a} and {zone_b}")

    def _reserve_states(self, states: list[tuple[str, int]]) -> None:
        for (zone1, t1), (zone2, t2) in zip(states, states[1:]):
            if zone1 == zone2:
                self.reserv.reserve_zone(zone1, t1 + 1)
            elif t2 - t1 == 1:
                conn = self._get_connection(zone1, zone2)
                self.reserv.reserve_conn(conn, t2)
                self.reserv.reserve_zone(zone2, t2)
            else:
                conn = self._get_connection(zone1, zone2)
                self.reserv.reserve_conn(conn, t1 + 1)
                self.reserv.reserve_conn(conn, t2)
                self.reserv.reserve_zone(zone2, t2)

    def create_states_plan(self,
                           start: str,
                           end: str,
                           max_turn: int) -> list[str]:
        final_state, father_zone = self.search_engine(start, end, max_turn)
        states = self.get_states(final_state, father_zone)
        self._reserve_states(states)
        return self._to_positions(states)
