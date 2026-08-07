from abc import ABC, abstractmethod
import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector

class BotAction(ABC):
    @property
    @abstractmethod
    def id(self) -> str:
        """
        A unique, internal identifier for the action (e.g. 'autohelp').
        Used for configuration keys: '{id}_enabled'
        """
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """
        A human-readable name for the UI (e.g. 'Auto Help').
        """
        pass

    @abstractmethod
    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        """
        Executes the background action for one cycle.
        """
        pass

    def is_scheduled_now(self) -> bool:
        """
        Returns True if this action is currently scheduled to run based on settings.
        If no schedule is defined, defaults to True.
        """
        from lwck.config.settings import settings
        from lwck.bot.schedule import ModeSchedule
        
        sched_data = settings.get_action_schedule(self.id)
        if not sched_data:
            return True
        return ModeSchedule.from_dict(sched_data).is_active_at()
