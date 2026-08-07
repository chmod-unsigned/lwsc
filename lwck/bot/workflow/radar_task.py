import time
import numpy as np
from lwck.bot.workflow.base import BaseWorkflow
from lwck.bot.workflow.state import GameState
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector

class RadarTaskWorkflow(BaseWorkflow):
    """
    Workflow for opening Radar Task:
    From AREA or HEADQUARTER states, finds and clicks button/radar_task.png.
    Reaches GameState.RADAR_TASK when radar_task/radar_help.png is detected.
    """
    @property
    def id(self) -> str:
        return "radar_task"

    @property
    def display_name(self) -> str:
        return "Radar Task"

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        current_state = engine.detect_state(screen)
        main_state = engine.current_main_state

        print(f"[RadarTask] Starting workflow. Main state: {main_state.name} (Current: {current_state.name})")

        valid_states = (GameState.HEADQUARTER, GameState.AREA)
        if current_state not in valid_states and main_state not in valid_states:
            print(f"[RadarTask] Current state {current_state.name} / {main_state.name} is not AREA or HEADQUARTER.")

        btn_path = "assets/lw/button/radar_task.png"
        print(f"[RadarTask] Searching for button: {btn_path}")
        
        clicked = engine.find_and_click(
            screen, coords, btn_path, detector, log_prefix="RadarTask"
        )
        if not clicked:
            print(f"[RadarTask] Button '{btn_path}' not found on screen.")
            return False

        time.sleep(0.8)
        new_screen = engine.get_screenshot(save_debug=False)
        if new_screen is not None:
            new_state = engine.detect_state(new_screen)
            if new_state == GameState.RADAR_TASK:
                print("[RadarTask] Successfully reached RADAR_TASK state!")
                return True
            else:
                print(f"[RadarTask] Clicked button, state is now: {new_state.name}")
                return new_state == GameState.RADAR_TASK

        return False

    def exit(self, engine: GameEngine) -> bool:
        """
        Exits the RADAR_TASK state by sending an ESC key press and re-detecting state.
        Returns True if the new state is no longer GameState.RADAR_TASK.
        """
        print("[RadarTask] Exiting RADAR_TASK mode via ESC key...")
        engine.focus()
        engine.input.press_key("esc")
        time.sleep(0.5)
        new_screen = engine.get_screenshot(save_debug=False)
        if new_screen is not None:
            new_state = engine.detect_state(new_screen)
            print(f"[RadarTask] Current state after ESC: {new_state.name}")
            return new_state != GameState.RADAR_TASK
        return True

    def quick_claim_or_execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        """
        In RADAR_TASK state: searches for claim_all.png or quick_execute.png.
        Clicks the first matching button found. Returns True if clicked.
        """
        templates = [
            "assets/lw/en/radar_task/claim_all.png",
            "assets/lw/en/radar_task/quick_execute.png",
        ]
        for template in templates:
            clicked = engine.find_and_click(
                screen, coords, template, detector, log_prefix="RadarTask"
            )
            if clicked:
                print(f"[RadarTask] Quick action clicked template: {template.split('/')[-1]}")
                return True

        print("[RadarTask] Neither claim_all.png nor quick_execute.png was found on screen.")
        return False


