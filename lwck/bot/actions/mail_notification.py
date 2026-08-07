import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.actions.base import BotAction
from lwck.bot.actions.mail_tasks import MAIL_TASKS

class MailNotificationAction(BotAction):
    @property
    def id(self) -> str:
        return "mail"

    @property
    def display_name(self) -> str:
        return "Mail"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        if not engine.find_and_click(screen, coords, "assets/lw/button/mail_notification.png", detector, log_prefix=f"Action: {self.display_name}"):
            return

        engine.sleep(1.5)

        # 3. Take screenshot of mail window and run tasks
        mail_screen = engine.screenshot._os_screenshot.capture(coords)
        if mail_screen is None:
            return

        print(f"[Action: {self.display_name}] Executing mail sub-tasks...")
        #for task in MAIL_TASKS:
        #    if task.execute(engine, mail_screen, coords, detector):
                # If a task took action, we might need a new screenshot for the next tasks,
                # or we might want to break and let the main loop catch it on the next cycle.
                # For now, we just break to avoid complex state management.
        #        break
                
        # 4. Close the mail window
        engine.sleep(1.0)
        final_screen = engine.screenshot._os_screenshot.capture(coords)
        if final_screen is not None:
            if not engine.find_and_click(final_screen, coords, "assets/lw/button/mail_window_close.png", detector, log_prefix=f"Action: {self.display_name}"):
                print(f"[Action: {self.display_name}] Could not find close button for mail window.")