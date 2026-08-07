import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction

class StaminaAction(BotAction):
    @property
    def id(self) -> str:
        return "stamina"

    @property
    def display_name(self) -> str:
        return "Stamina"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        engine.find_and_click(screen, coords, "assets/lw/button/stamina.png", detector, log_prefix=f"Action: {self.display_name}")
