import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction
from lwck.bot.actions.main_shop import ClaimMainShopAction

class MorningRoutineAction(BotAction):
    def __init__(self):
        self.claim_main_shop_action = ClaimMainShopAction()

    @property
    def id(self) -> str:
        return "morning_routine"

    @property
    def display_name(self) -> str:
        return "Morning Routine"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        print("[MorningRoutine] Executing Morning Routine action...")
        self.claim_main_shop_action.execute(engine, screen, coords, detector)
