import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction
from lwck.bot.workflow.radar_task import RadarTaskWorkflow

class RadarTaskAction(BotAction):
    def __init__(self):
        self.workflow = RadarTaskWorkflow()

    @property
    def id(self) -> str:
        return "radar_task"

    @property
    def display_name(self) -> str:
        return "Radar Task"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        self.workflow.execute(engine, screen, coords, detector)
