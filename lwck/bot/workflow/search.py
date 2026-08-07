import time
import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.workflow.base import BaseWorkflow
from lwck.bot.workflow.state import GameState
from lwck.bot.workflow.navigator import Navigator


class SearchWorkflow(BaseWorkflow):
    ID = "search"
    DISPLAY_NAME = "Search Workflow"

    SEARCH_BUTTON_TEMPLATE = "assets/lw/button/search.png"
    FAVORITE_BUTTON_TEMPLATE = "assets/lw/en/search/favorite.png"
    SEARCH_FIELD_TEMPLATE = "assets/lw/en/search/search_field.png"

    # Search sub-tabs
    SUB_SPECIAL = "special"
    SUB_FRIEND = "friend"
    SUB_ENEMY = "enemy"
    SUB_ALLIANCE = "alliance"

    # Button templates to click from the SEARCH screen
    SUB_TAB_TEMPLATES = {
        SUB_SPECIAL: "assets/lw/en/search/special.png",
        SUB_FRIEND: "assets/lw/en/search/friend.png",        # TODO: asset not yet created
        SUB_ENEMY: "assets/lw/en/search/enemy.png",          # TODO: asset not yet created
        SUB_ALLIANCE: "assets/lw/en/search/alliance.png",    # TODO: asset not yet created
    }

    # Maps sub-tab IDs to their GameState
    SUB_TAB_STATES = {
        SUB_SPECIAL: GameState.SEARCH_SPECIAL,
        SUB_FRIEND: GameState.SEARCH_FRIEND,
        SUB_ENEMY: GameState.SEARCH_ENEMY,
        SUB_ALLIANCE: GameState.SEARCH_ALLIANCE,
    }

    def __init__(self):
        self.navigator = Navigator()

    @property
    def id(self) -> str:
        return self.ID

    @property
    def display_name(self) -> str:
        return self.DISPLAY_NAME

    def is_open(self, screen: np.ndarray, detector: TemplateDetector) -> bool:
        """
        Returns True if the search screen is currently open (favorite button visible).
        """
        return detector.match(screen, self.FAVORITE_BUTTON_TEMPLATE)

    def ensure_open(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        """
        Ensures the search screen is open via the Navigator.
        Returns True if successfully in SEARCH state.
        """
        return self.navigator.navigate_to(GameState.SEARCH, engine, screen, coords, detector)

    def navigate_to_sub(self, sub_tab: str, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        """
        From the SEARCH screen, clicks a sub-tab button and validates entry
        by checking for search_field.png.
        Returns True if the sub-tab is confirmed open.
        """
        template = self.SUB_TAB_TEMPLATES.get(sub_tab)
        if not template:
            print(f"[{self.display_name}] Unknown sub-tab: '{sub_tab}'")
            return False

        if not engine.find_and_click(screen, coords, template, detector, log_prefix=self.display_name):
            print(f"[{self.display_name}] Sub-tab button '{sub_tab}' not found on screen.")
            return False

        # Validate entry: search_field.png must be visible
        time.sleep(0.5)
        validation_screen = engine.get_screenshot()
        if validation_screen is None:
            print(f"[{self.display_name}] Validation screenshot failed for sub-tab '{sub_tab}'.")
            return False

        if not detector.match(validation_screen, self.SEARCH_FIELD_TEMPLATE):
            print(f"[{self.display_name}] Search field not found — sub-tab '{sub_tab}' entry NOT confirmed.")
            return False

        state = self.SUB_TAB_STATES.get(sub_tab)
        engine.current_menu = self.ID
        engine.active_tab = sub_tab
        print(f"[{self.display_name}] Entered sub-tab '{sub_tab}' (state={state.name if state else 'N/A'}).")
        return True

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        """
        Opens the search screen and updates engine state.
        Returns True if the search screen is confirmed open.
        """
        if not self.ensure_open(engine, screen, coords, detector):
            print(f"[{self.display_name}] Failed to open Search.")
            engine.current_menu = None
            return False

        engine.current_menu = self.ID
        print(f"[{self.display_name}] Search screen is open (current_menu='{self.ID}').")
        return True
