from .graph_gen import Graph
from .graph_structs import Route
from parser import ZoneType, ZoneData
import heapq
import errors


class PathFinder:
    def __init__(self, graph: Graph) -> None:
        self.graph = graph

    @staticmethod
    def zone_cost(zone: ZoneData) -> tuple[int, int]:
        if zone.z_type is ZoneType.RESTRICTED:
            cost = (2, 0)
        elif zone.z_type is ZoneType.PRIORITY:
            cost = (1, -1)
        else:
            cost = (1, 0)
        return cost

    @staticmethod
    def get_path(father_zone: dict[str, str | None],
                 end: str) -> list[str]:
        zone: str | None = end
        path: list[str] = []
        while zone is not None:
            path.append(zone)
            zone = father_zone[zone]
        return path[::-1]

    def _get_cost_list(self, path: list[str]) -> list[int]:
        cost_list: list[int] = [0]
        for name in path[1:]:
            zone = self.graph.get_zone(name)
            cost_list.append(self.zone_cost(zone)[0])
        return cost_list

    def find_path(self, start: str, end: str) -> Route:
        queue: list[tuple[int, int, str]] = [(0, 0, start)]
        best_cost: dict[str, tuple[int, int]] = {start: (0, 0)}
        father_zone: dict[str, str | None] = {start: None}
        while queue:
            turn, priority, zone = heapq.heappop(queue)
            if (turn, priority) > best_cost[zone]:
                continue
            if zone == end:
                break
            neighbors = self.graph.get_neighbors(zone)
            for neighbor in neighbors:
                neighbor_zone = self.graph.get_zone(neighbor.name)
                nz_turns, nz_priority = self.zone_cost(neighbor_zone)
                new = (nz_turns + turn, nz_priority + priority)
                if neighbor.name not in best_cost \
                        or new < best_cost[neighbor.name]:
                    best_cost[neighbor.name] = new
                    father_zone[neighbor.name] = zone
                    heapq.heappush(queue, (new[0], new[1], neighbor.name))
        if end not in best_cost:
            raise errors.PathNotFoundError("Path error: No path was "
                                           "found for this map. "
                                           "Check the map and retry")
        path = self.get_path(father_zone, end)
        cost = self._get_cost_list(path)
        assert sum(cost) == best_cost[end][0], ("Error creating path: "
                                                "End cost and sum(cost_list) "
                                                "are not the same.")
        return Route(path, cost, best_cost[end][0])
