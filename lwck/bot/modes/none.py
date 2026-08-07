import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.modes.base import BotMode

class NoneMode(BotMode):
    @property
    def id(self) -> str:
        return "none"

    @property
    def display_name(self) -> str:
        return "None"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        engine.resume()
