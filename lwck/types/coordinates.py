from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class Coordinates(ABC):
    x: int
    y: int

class GameCoordinates(Coordinates):
    @classmethod
    def from_points(cls, x: int, y: int) -> "GameCoordinates":
        if x < 0 or y < 0 or x > 999 or y > 999:
            raise ValueError(f"Invalid game coordinates {x};{y}, min: 0;0, max: 999;999.")

        return cls(x, y)
