import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction
from lwck.bot.workflow.area_center_base import AreaCenterBaseWorkflow

class AreaCenterBaseAction(BotAction):
    def __init__(self):
        self.workflow = AreaCenterBaseWorkflow()

    @property
    def id(self) -> str:
        return "area_center_base"

    @property
    def display_name(self) -> str:
        return "Area Center Base"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        self.workflow.execute(engine, screen, coords, detector)
