from .reservation_gen import Reservations
from .time_pathfinding import TimePathFinder
from graph import Graph, Route
from drones import DroneData


class Planner:
    def __init__(self,
                 graph: Graph,
                 route: Route,
                 drones: dict[int, DroneData]) -> None:
        self.graph = graph
        self.route = route
        self.drones = drones
        self.reserv = Reservations(graph)
        self.time_path_finder = TimePathFinder(graph, self.reserv)
        self.plan: dict[int, list[str]] = {}

    def create_plan(self) -> dict[int, list[str]]:
        last_turn = 0
        for drone_id in self.drones:
            limit = last_turn + self.route.total_cost
            positions = (
                self.time_path_finder.create_states_plan(self.graph.start,
                                                         self.graph.end,
                                                         limit))
            self.plan[drone_id] = positions
            last_turn = max(last_turn, (len(positions) - 1))
        return self.plan
