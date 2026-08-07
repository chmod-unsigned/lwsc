import numpy as np
import time
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.mail_tasks.base import MailTask
from lwck.config.settings import settings

class MailEventGiftTask(MailTask):
    @property
    def name(self) -> str:
        return "Event Gift"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        # Step 1: Look for the event gift mail
        if not engine.find_and_click(screen, coords, "assets/lw/button/mail_event_gift.png", detector, log_prefix=f"MailTask: {self.name}"):
            return False

        # Step 2: Wait for popup
        engine.sleep(1.5)

        # Step 3: Check for claim button
        screenshot = engine.screenshot._os_screenshot.capture(coords)
        if screenshot is None:
            return True # We still clicked the mail

        lang = settings.get_parameter("language") or "en"
        confirm_path = f"assets/lw/{lang}/gift_confirm.png"
        
        if engine.find_and_click(screenshot, coords, confirm_path, detector, log_prefix=f"MailTask: {self.name}"):
            engine.sleep(1.0)
            
        return True # Action was taken
