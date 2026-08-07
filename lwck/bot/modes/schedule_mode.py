import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.modes.base import BotMode

class ScheduleMode(BotMode):
    @property
    def id(self) -> str:
        return "schedule"

    @property
    def display_name(self) -> str:
        return "Scheduled Mode"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        from lwck.bot.modes import AVAILABLE_MODES
        
        executed_any = False
        for mode in AVAILABLE_MODES:
            # Skip none and schedule modes themselves
            if mode.id in ("none", "schedule"):
                continue
                
            if mode.is_scheduled_now():
                print(f"[ScheduledMode] Executing scheduled mode '{mode.display_name}'...")
                mode.execute(engine, screen, coords, detector)
                executed_any = True
                
        if not executed_any:
            print("[ScheduledMode] No modes scheduled for the current day and time.")
