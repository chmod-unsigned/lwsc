import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.main_shop.base import MainShopTask

class WeeklyPassTask(MainShopTask):
    TEMPLATE = "assets/lw/en/main_shop/mall/weekly_pass/wp_selected.png"

    @property
    def id(self) -> str:
        return "weekly_pass"

    @property
    def name(self) -> str:
        return "Weekly Pass"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        if detector.match(screen, self.TEMPLATE):
            engine.active_sub_tab = self.id
            print(f"[MallTask] Active sub-tab identified: '{self.name}' (engine.active_sub_tab='{self.id}').")
            return True
        return False
