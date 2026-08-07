import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.main_shop.base import MainShopTask

class SuperMonthlyPassTask(MainShopTask):
    TEMPLATE = "assets/lw/en/main_shop/mall/super_monthly_pass/smp_selected.png"

    @property
    def id(self) -> str:
        return "super_monthly_pass"

    @property
    def name(self) -> str:
        return "Super Monthly Pass"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        if detector.match(screen, self.TEMPLATE):
            engine.active_sub_tab = self.id
            print(f"[MallTask] Active sub-tab identified: '{self.name}' (engine.active_sub_tab='{self.id}').")
            return True
        return False
