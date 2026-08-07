from enum import Enum, auto
import numpy as np
from lwck.cv.detector import TemplateDetector

class GameState(Enum):
    UNKNOWN = auto()
    HEADQUARTER = auto()
    AREA = auto()
    MAP = auto()
    
    # Aliases for backwards compatibility
    BASE_VIEW = HEADQUARTER
    WORLD_MAP = MAP

    MAIN_SHOP_HOT_DEALS = auto()
    MAIN_SHOP_MALL = auto()
    SEARCH = auto()
    SEARCH_SPECIAL = auto()
    SEARCH_FRIEND = auto()
    SEARCH_ENEMY = auto()
    SEARCH_ALLIANCE = auto()
    RADAR_TASK = auto()

# Set of main states
MAIN_STATES = {GameState.HEADQUARTER, GameState.AREA, GameState.MAP}

# Required prerequisite states for non-main states
STATE_PREREQUISITES: dict[GameState, GameState] = {
    GameState.SEARCH: GameState.AREA,
    GameState.SEARCH_SPECIAL: GameState.SEARCH,
    GameState.SEARCH_FRIEND: GameState.SEARCH,
    GameState.SEARCH_ENEMY: GameState.SEARCH,
    GameState.SEARCH_ALLIANCE: GameState.SEARCH,
    GameState.RADAR_TASK: GameState.AREA,
}

# Known template indicators for states
STATE_TEMPLATES: dict[GameState, str | list[str]] = {
    GameState.HEADQUARTER: "assets/lw/en/headquarter/world_button.png",
    GameState.AREA: "assets/lw/en/area/base_button.png",
    GameState.MAP: "assets/lw/en/map/base_button.png",
    GameState.MAIN_SHOP_HOT_DEALS: "assets/lw/en/main_shop_hot_deals_selected.png",
    GameState.MAIN_SHOP_MALL: "assets/lw/en/main_shop_mall_selected.png",
    GameState.SEARCH: "assets/lw/en/search/favorite.png",
    GameState.RADAR_TASK: [
        "assets/lw/button/radar_task/radar_help.png",
        "assets/lw/en/radar_task/radar_help.png",
    ],
}

class GameStateDetector:
    def __init__(self):
        pass

    def is_main_state(self, state: GameState) -> bool:
        """
        Checks whether the given state is one of the 3 main states.
        """
        return state in MAIN_STATES

    def detect(self, screen: np.ndarray, detector: TemplateDetector) -> GameState:
        """
        Analyzes the current screen and returns the matching GameState.
        """
        if screen is None:
            return GameState.UNKNOWN

        for state, templates in STATE_TEMPLATES.items():
            template_paths = [templates] if isinstance(templates, str) else templates
            for template_path in template_paths:
                if detector.match(screen, template_path):
                    return state

        return GameState.UNKNOWN
