import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.main_shop.base import MainShopTask

class GoldBrickMallTask(MainShopTask):
    TEMPLATE = "assets/lw/en/main_shop/mall/gold_brick_mall/gbm_selected.png"

    @property
    def id(self) -> str:
        return "gold_brick_mall"

    @property
    def name(self) -> str:
        return "Gold Brick Mall"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        if detector.match(screen, self.TEMPLATE):
            engine.active_sub_tab = self.id
            print(f"[MallTask] Active sub-tab identified: '{self.name}' (engine.active_sub_tab='{self.id}').")
            return True
        return False
