import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.workflow.state import GameState, GameStateDetector, STATE_PREREQUISITES

class Navigator:
    def __init__(self, state_detector: GameStateDetector = None):
        self.state_detector = state_detector or GameStateDetector()

    def get_current_state(self, screen: np.ndarray, detector: TemplateDetector) -> GameState:
        return self.state_detector.detect(screen, detector)

    def navigate_to(
        self,
        target_state: GameState,
        engine: GameEngine,
        screen: np.ndarray,
        coords: dict,
        detector: TemplateDetector,
        max_attempts: int = 3
    ) -> bool:
        """
        Attempts to navigate the bot from the current state to target_state.
        Returns True if target_state is reached successfully.
        """
        current_state = self.get_current_state(screen, detector)
        if current_state == target_state:
            return True

        for attempt in range(1, max_attempts + 1):
            print(f"[Navigator] Navigation attempt {attempt}/{max_attempts}: {current_state.name} -> {target_state.name}")

            # Check prerequisite state requirements (e.g. SEARCH requires AREA)
            prereq = STATE_PREREQUISITES.get(target_state)
            if prereq and current_state != prereq and current_state != target_state:
                print(f"[Navigator] State '{target_state.name}' requires '{prereq.name}'. Navigating to '{prereq.name}' first...")
                if self.navigate_to(prereq, engine, screen, coords, detector, max_attempts=1):
                    new_screen = engine.get_screenshot()
                    if new_screen is not None:
                        screen = new_screen
                        current_state = self.get_current_state(screen, detector)

            # Main State transitions
            if target_state == GameState.HEADQUARTER:
                if current_state in (GameState.AREA, GameState.MAP):
                    btn = "assets/lw/en/area/base_button.png" if current_state == GameState.AREA else "assets/lw/en/map/base_button.png"
                    clicked = engine.find_and_click(screen, coords, btn, detector, log_prefix="Navigator")
                    if clicked:
                        engine.sleep(0.5)
                        new_screen = engine.get_screenshot()
                        if new_screen is not None:
                            screen = new_screen

            elif target_state in (GameState.MAP, GameState.AREA) and current_state == GameState.HEADQUARTER:
                clicked = engine.find_and_click(
                    screen, coords, "assets/lw/en/headquarter/world_button.png", detector, log_prefix="Navigator"
                )
                if clicked:
                    engine.sleep(0.5)
                    new_screen = engine.get_screenshot()
                    if new_screen is not None:
                        screen = new_screen

            if target_state in (GameState.MAIN_SHOP_HOT_DEALS, GameState.MAIN_SHOP_MALL):
                if current_state not in (GameState.MAIN_SHOP_HOT_DEALS, GameState.MAIN_SHOP_MALL):
                    clicked = engine.find_and_click(
                        screen, coords, "assets/lw/button/main_shop.png", detector, log_prefix="Navigator"
                    )
                    if clicked:
                        engine.sleep(0.5)
                        new_screen = engine.get_screenshot()
                        if new_screen is not None:
                            screen = new_screen

            if target_state == GameState.SEARCH:
                if current_state != GameState.SEARCH:
                    clicked = engine.find_and_click(
                        screen, coords, "assets/lw/button/search.png", detector, log_prefix="Navigator"
                    )
                    if clicked:
                        engine.sleep(0.5)
                        new_screen = engine.get_screenshot()
                        if new_screen is not None:
                            screen = new_screen

            # Re-detect state
            current_state = engine.detect_state(screen) if engine else self.get_current_state(screen, detector)
            if current_state == target_state:
                print(f"[Navigator] Successfully reached {target_state.name}!")
                return True

            if target_state in (GameState.MAIN_SHOP_HOT_DEALS, GameState.MAIN_SHOP_MALL) and current_state in (GameState.MAIN_SHOP_HOT_DEALS, GameState.MAIN_SHOP_MALL):
                print(f"[Navigator] Reached Main Shop ({current_state.name}).")
                return True

        print(f"[Navigator] Failed to reach target state {target_state.name}. Current: {current_state.name}")
        return False
