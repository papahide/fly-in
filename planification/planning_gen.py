from .reservation_gen import Reservations
from .time_pathfinding import TimePathFinder
from graph import Graph, Route
from drones import DroneData


class Planner:
    """Plan a drone fleet one drone at a time using prioritized planning.

    Each drone searches for a path while avoiding reservations made by earlier
    drones, distributing the fleet across available paths.

    Attributes:
        graph: Graph representing the map.
        route: Dijkstra route whose cost bounds each drone's search.
        drones: Drone data, iterated in mapping order (normally ID order).
        reserv: Shared table of zone and connection reservations.
        plan: Mapping from each drone ID to its position on every turn.
    """

    def __init__(self,
                 graph: Graph,
                 route: Route,
                 drones: dict[int, DroneData]) -> None:
        """Create a planner for a graph, route, and drone fleet.

        Args:
            graph: Graph representing the map.
            route: Route used only for its cost to set each
            search's turn limit.
            drones: Drone data indexed by drone ID.
        """
        self.graph = graph
        self.route = route
        self.drones = drones
        self.reserv = Reservations(graph)
        self.time_path_finder = TimePathFinder(graph, self.reserv)
        self.plan: dict[int, list[str]] = {}

    def create_plan(self) -> dict[int, list[str]]:
        """Plan each drone while accounting for reservations from earlier
        drones.

        Set each search limit to the last reserved turn plus the Dijkstra
        route's cost, then store the resulting positions for each drone.
        Call this method only once per planner because it accumulates the plan
        and reservations.

        Returns:
            The plan mapping each drone ID to its positions for each turn.

        Raises:
            PathNotFoundError: If the path finder cannot find a drone's path.
        """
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
