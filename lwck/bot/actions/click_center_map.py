import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction

class ClickCenterMapAction(BotAction):
    @property
    def id(self) -> str:
        return "click_center_map"

    @property
    def display_name(self) -> str:
        return "Click Center Map"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        if not coords or "width" not in coords or "height" not in coords:
            coords = engine.get_coordinates()
        if not coords:
            print("[ClickCenterMapAction] Game window coordinates not available.")
            return

        center_x = coords["width"] // 2
        center_y = coords["height"] // 2

        print(f"[ClickCenterMapAction] Clicking center of map at relative ({center_x}, {center_y})...")
        engine.click_and_detect(center_x, center_y)
