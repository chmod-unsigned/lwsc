import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction
from lwck.bot.workflow import MainShopWorkflow

class ClaimMainShopAction(BotAction):
    def __init__(self):
        self.workflow = MainShopWorkflow()

    @property
    def id(self) -> str:
        return "claim_main_shop"

    @property
    def display_name(self) -> str:
        return "Claim Main Shop"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        from lwck.bot.actions.main_shop import MAIN_SHOP_TASKS
        if self.workflow.execute(engine, screen, coords, detector):
            shop_screen = engine.get_screenshot()
            if shop_screen is not None:
                print(f"[Action: {self.display_name}] Executing main shop sub-tasks...")
                for task in MAIN_SHOP_TASKS:
                    if task.execute(engine, shop_screen, coords, detector):
                        break
