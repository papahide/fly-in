from dataclasses import dataclass
from parser import ConnectionData

@dataclass(frozen=True)
class Neighbor:
    name: str
    connection: ConnectionData