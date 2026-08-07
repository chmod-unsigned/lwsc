import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction
from lwck.config.settings import settings
import time

class GiftAction(BotAction):
    @property
    def id(self) -> str:
        return "gift"

    @property
    def display_name(self) -> str:
        return "Gift"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        # Step 1: Look for the gift button
        if not engine.find_and_click(screen, coords, "assets/lw/button/gift.png", detector, log_prefix=f"Action: {self.display_name}"):
            return

        engine.sleep(1.5)
        screenshot = engine.screenshot._os_screenshot.capture(coords)
        if screenshot is None:
            return

        lang = settings.get_parameter("language") or "en"
        # Step 3: Check for claim all button or claim button
        if engine.find_and_click(screenshot, coords, f"assets/lw/{lang}/gift_claim_all.png", detector, log_prefix=f"Action: {self.display_name}"):
            pass
        elif engine.find_and_click(screenshot, coords, f"assets/lw/{lang}/gift_confirm.png", detector, log_prefix=f"Action: {self.display_name}"):
            pass
        else:
            print(f"[Action: {self.display_name}] Gift opened but claim button not found.")
