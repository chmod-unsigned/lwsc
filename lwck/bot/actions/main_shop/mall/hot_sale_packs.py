import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.main_shop.base import MainShopTask

class HotSalePacksTask(MainShopTask):
    TEMPLATE = "assets/lw/en/main_shop/mall/hot_sale_packs/hsp_selected.png"

    @property
    def id(self) -> str:
        return "hot_sale_packs"

    @property
    def name(self) -> str:
        return "Hot Sale Packs"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        if detector.match(screen, self.TEMPLATE):
            engine.active_sub_tab = self.id
            print(f"[MallTask] Active sub-tab identified: '{self.name}' (engine.active_sub_tab='{self.id}').")
            return True
        return False
