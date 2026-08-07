import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.modes.base import BotMode
from lwck.bot.workflow.main_shop import MainShopWorkflow

class ClaimMainShopMode(BotMode):
    def __init__(self):
        self.workflow = MainShopWorkflow()

    @property
    def id(self) -> str:
        return "claim_main_shop"

    @property
    def display_name(self) -> str:
        return "Claim Main Shop"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        print(f"[{self.display_name}] Executing Claim Main Shop mode...")
        self.workflow.execute(engine, screen, coords, detector)
