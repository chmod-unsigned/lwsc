from abc import ABC, abstractmethod
import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector

class MainShopTask(ABC):
    @property
    @abstractmethod
    def id(self) -> str:
        """
        Identifier for the task/sub-tab.
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """
        A human-readable name for logging purposes.
        """
        pass

    @abstractmethod
    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        """
        Executes the specific main shop task.
        Should return True if it took action, False otherwise.
        """
        pass
