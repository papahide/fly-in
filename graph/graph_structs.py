from dataclasses import dataclass
from parser import ConnectionData


@dataclass(frozen=True)
class Neighbor:
    """Represent a neighboring zone and the connection leading to it.

    Attributes:
        name: Name of the neighboring zone.
        connection: Connection that links this zone to its neighbor.
    """

    name: str
    connection: ConnectionData


@dataclass(frozen=True)
class Route:
    """Represent a path and the cost of reaching each zone along it.

    Attributes:
        path: Ordered zone names in the path.
        cost: Cost to reach ``path[i]`` at each index, with 0 at the origin.
        total_cost: Sum of the costs in ``cost``.
    """

    path: list[str]
    cost: list[int]
    total_cost: int
