from abc import ABC, abstractmethod
import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector

class MailTask(ABC):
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
        Executes the specific mail task.
        Should return True if it took action (meaning the screen state probably changed), False otherwise.
        """
        pass
