import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction
from lwck.bot.workflow import SearchWorkflow


class SearchAction(BotAction):
    def __init__(self):
        self.workflow = SearchWorkflow()

    @property
    def id(self) -> str:
        return "search"

    @property
    def display_name(self) -> str:
        return "Search"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        self.workflow.execute(engine, screen, coords, detector)
