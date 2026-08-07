import time
import numpy as np
from lwck.bot.workflow.base import BaseWorkflow
from lwck.bot.workflow.state import GameState
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector

class AreaCenterBaseWorkflow(BaseWorkflow):
    """
    Workflow to center view on base in area:
    - If in HEADQUARTER: click world_button.png directly.
    - In other states: click base_button.png (according to main state), and once in HEADQUARTER, click world_button.png.
    """
    @property
    def id(self) -> str:
        return "area_center_base"

    @property
    def display_name(self) -> str:
        return "Area Center Base"
    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        current_state = engine.detect_state(screen)
        main_state = engine.current_main_state

        print(f"[AreaCenterBase] Starting workflow. Main state: {main_state.name} (Current: {current_state.name})")

        # Case 1: Already in HEADQUARTER
        if main_state == GameState.HEADQUARTER or current_state == GameState.HEADQUARTER:
            return engine.find_and_click(
                screen, coords, "assets/lw/en/headquarter/world_button.png", detector, log_prefix="AreaCenterBase"
            )

        # Case 2: In other states, click base_button.png corresponding to main state
        button_path = "assets/lw/en/area/base_button.png"
        if main_state == GameState.MAP:
            button_path = "assets/lw/en/map/base_button.png"

        print(f"[AreaCenterBase] Clicking base button: {button_path}")
        clicked_base = engine.find_and_click(
            screen, coords, button_path, detector, log_prefix="AreaCenterBase"
        )
        if not clicked_base:
            # Fallback to general area base_button
            clicked_base = engine.find_and_click(
                screen, coords, "assets/lw/en/area/base_button.png", detector, log_prefix="AreaCenterBase"
            )

        if clicked_base:
            time.sleep(0.8)
            new_screen = engine.get_screenshot(save_debug=False)
            if new_screen is not None:
                new_state = engine.detect_state(new_screen)
                if engine.current_main_state == GameState.HEADQUARTER or new_state == GameState.HEADQUARTER:
                    print("[AreaCenterBase] Reached HEADQUARTER, clicking world_button to center on base...")
                    return engine.find_and_click(
                        new_screen, coords, "assets/lw/en/headquarter/world_button.png", detector, log_prefix="AreaCenterBase"
                    )
        return False
