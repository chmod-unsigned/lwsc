import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.modes.base import BotMode
from lwck.bot.actions import AVAILABLE_ACTIONS

class CustomMode(BotMode):
    def __init__(self, mode_id: str, display_name: str, action_ids: list[str]):
        self._id = mode_id
        self._display_name = display_name
        self.action_ids = action_ids

    @property
    def id(self) -> str:
        return self._id

    @property
    def display_name(self) -> str:
        return self._display_name

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector):
        """
        Executes each action in self.action_ids sequentially.
        """
        from lwck.bot.actions import AVAILABLE_ACTIONS
        print(f"[CustomMode '{self.display_name}'] Starting sequence of {len(self.action_ids)} actions...")
        for act_id in self.action_ids:
            if engine.is_paused:
                print(f"[CustomMode '{self.display_name}'] Engine paused, stopping execution.")
                break

            action = next((a for a in AVAILABLE_ACTIONS if a.id == act_id and a.id != "none"), None)
            if not action:
                print(f"[CustomMode '{self.display_name}'] Action '{act_id}' not found, skipping.")
                continue

            print(f"[CustomMode '{self.display_name}'] Executing step: '{action.display_name}'...")
            fresh_coords = engine.get_coordinates() or coords
            fresh_screen = engine.get_screenshot()
            if fresh_screen is None:
                fresh_screen = screen

            try:
                action.execute(engine, fresh_screen, fresh_coords, detector)
            except Exception as e:
                print(f"[CustomMode '{self.display_name}'] Error in action '{action.display_name}': {e}")
                
        print(f"[CustomMode '{self.display_name}'] Sequence completed.")
