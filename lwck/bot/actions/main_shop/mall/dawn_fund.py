import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.main_shop.base import MainShopTask

class DawnFundTask(MainShopTask):
    TEMPLATE = "assets/lw/en/main_shop/mall/dawn_fund/df_selected.png"

    @property
    def id(self) -> str:
        return "dawn_fund"

    @property
    def name(self) -> str:
        return "Dawn Fund"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        if detector.match(screen, self.TEMPLATE):
            engine.active_sub_tab = self.id
            print(f"[MallTask] Active sub-tab identified: '{self.name}' (engine.active_sub_tab='{self.id}').")
            return True
        return False
