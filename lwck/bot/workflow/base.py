from abc import ABC, abstractmethod
import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector

class BaseWorkflow(ABC):
    @property
    @abstractmethod
    def id(self) -> str:
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        pass

    @abstractmethod
    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        pass
