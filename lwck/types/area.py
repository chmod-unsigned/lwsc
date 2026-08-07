from abc import ABC, abstractmethod
from dataclasses import dataclass

from reportbug.debbugs import origin

from lwck.types import Coordinates, GameCoordinates


@dataclass(frozen=True)
class Area(ABC):
    origin: Coordinates
    destination: Coordinates

    def width(self) -> int:
        return self.destination.x - self.origin.x

    def height(self) -> int:
        return self.destination.y - self.origin.y

    def to_dict(self) -> dict:
        return {
            "left": self.origin.x,
            "top" : self.origin.y,
            "right": self.width(),
            "bottom": self.height(),
        }

@dataclass(frozen=True)
class GameArea(Area):
    @classmethod
    def from_points(cls, start_x: int, start_y: int, end_x: int, end_y: int) -> "GameArea":
        origin = GameCoordinates(start_x, start_y)
        destination = GameCoordinates(end_x, end_y)

        return cls.from_coordinates(origin, destination)

    @classmethod
    def from_coordinates(cls, origin: GameCoordinates, destination: GameCoordinates) -> "GameArea":
        return cls(origin, destination)
