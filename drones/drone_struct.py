from dataclasses import dataclass
from enum import Enum


class DroneState(Enum):
    IN_ZONE = "in zone"
    IN_TRANSIT = "in transit"
    DELIVERED = "delivered"


@dataclass
class DroneData:
    drone_id: int
    location: str
    state: DroneState = DroneState.IN_ZONE
