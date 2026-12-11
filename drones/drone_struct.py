from dataclasses import dataclass
from enum import Enum


class DroneState(Enum):
    """Enumerate the three possible drone states during simulation.

    Attributes:
        IN_ZONE: The drone is in a zone.
        IN_TRANSIT: The drone is crossing a connection toward a restricted
            zone.
        DELIVERED: The drone has reached the end zone.
    """

    IN_ZONE = "in zone"
    IN_TRANSIT = "in transit"
    DELIVERED = "delivered"


@dataclass
class DroneData:
    """Store a drone's identity, location, and current state.

    This dataclass is deliberately mutable so the simulation can update the
    drone's state each turn. Unlike the other project dataclasses, it is not
    frozen.

    Attributes:
        drone_id: Drone number, starting at 1 and shown in output as D1, D2,
            and so on.
        location: Name of the zone or connection where the drone is.
        state: Current state, initially IN_ZONE.
    """

    drone_id: int
    location: str
    state: DroneState = DroneState.IN_ZONE
