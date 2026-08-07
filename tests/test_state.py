import pytest
import numpy as np
from unittest.mock import MagicMock
from lwck.bot.workflow.state import GameState, GameStateDetector, STATE_TEMPLATES, MAIN_STATES
from lwck.bot.workflow.navigator import Navigator

def test_main_states_enum_and_templates():
    assert GameState.HEADQUARTER in MAIN_STATES
    assert GameState.AREA in MAIN_STATES
    assert GameState.MAP in MAIN_STATES
    
    detector = GameStateDetector()
    assert detector.is_main_state(GameState.HEADQUARTER) is True
    assert detector.is_main_state(GameState.AREA) is True
    assert detector.is_main_state(GameState.MAP) is True
    assert detector.is_main_state(GameState.SEARCH) is False

    assert STATE_TEMPLATES[GameState.HEADQUARTER] == "assets/lw/en/headquarter/world_button.png"
    assert STATE_TEMPLATES[GameState.AREA] == "assets/lw/en/area/base_button.png"
    assert STATE_TEMPLATES[GameState.MAP] == "assets/lw/en/map/base_button.png"

def test_detector_detects_headquarter():
    detector = GameStateDetector()
    mock_cv_detector = MagicMock()
    mock_cv_detector.match.side_effect = lambda screen, path: path == "assets/lw/en/headquarter/world_button.png"

    dummy_screen = np.zeros((100, 100, 3), dtype=np.uint8)
    state = detector.detect(dummy_screen, mock_cv_detector)
    assert state == GameState.HEADQUARTER

def test_detector_detects_area():
    detector = GameStateDetector()
    mock_cv_detector = MagicMock()
    mock_cv_detector.match.side_effect = lambda screen, path: path == "assets/lw/en/area/base_button.png"

    dummy_screen = np.zeros((100, 100, 3), dtype=np.uint8)
    state = detector.detect(dummy_screen, mock_cv_detector)
    assert state == GameState.AREA

def test_detector_detects_map():
    detector = GameStateDetector()
    mock_cv_detector = MagicMock()
    mock_cv_detector.match.side_effect = lambda screen, path: path == "assets/lw/en/map/base_button.png"

    dummy_screen = np.zeros((100, 100, 3), dtype=np.uint8)
    state = detector.detect(dummy_screen, mock_cv_detector)
    assert state == GameState.MAP

def test_search_prerequisite_is_area():
    from lwck.bot.workflow.state import STATE_PREREQUISITES
    assert STATE_PREREQUISITES[GameState.SEARCH] == GameState.AREA

def test_engine_detect_state_at_start():
    from lwck.bot.engine import GameEngine
    mock_wm = MagicMock()
    mock_wm.get_coordinates.return_value = {"top": 0, "left": 0, "width": 100, "height": 100}
    
    with MagicMock() as mock_wm_cls:
        engine = GameEngine.__new__(GameEngine)
        engine.target_title = "Test"
        engine.is_paused = False
        engine.detector = MagicMock()
        engine.detector.match.side_effect = lambda screen, path: path == "assets/lw/en/headquarter/world_button.png"
        engine.get_screenshot = MagicMock(return_value=np.zeros((100, 100, 3), dtype=np.uint8))
        
        state = engine.detect_state()
        assert state == GameState.HEADQUARTER
def test_gamestate_logger(tmp_path):
    import os
    from lwck.bot.workflow.state_logger import GameStateLogger
    
    log_file = os.path.join(tmp_path, "gamestate.log")
    logger = GameStateLogger(log_filepath=log_file)
    
    logger.log_state(GameState.HEADQUARTER, main_state=GameState.HEADQUARTER)
    logger.log_state(GameState.AREA, main_state=GameState.AREA)

    assert os.path.exists(log_file)
    with open(log_file, "r") as f:
        content = f.read()
        assert "Initial state -> Main state: HEADQUARTER" in content
        assert "State changed (HEADQUARTER -> AREA) -> Main state: AREA" in content



