from dataclasses import dataclass
from parser import ConnectionData


@dataclass(frozen=True)
class Neighbor:
    name: str
    connection: ConnectionData


@dataclass(frozen=True)
class Route:
    path: list[str]
    cost: list[int]
    total_cost: int
