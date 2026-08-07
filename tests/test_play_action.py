import pytest
import time
from unittest.mock import MagicMock
import numpy as np

def test_game_engine_play_action():
    from lwck.bot.engine import GameEngine
    
    engine = GameEngine.__new__(GameEngine)
    engine.target_title = "Test"
    engine.is_paused = False
    engine.focus = MagicMock()
    engine.wm = MagicMock()
    engine.wm.is_focused.return_value = True
    engine.get_coordinates = MagicMock(return_value={"top": 0, "left": 0, "width": 100, "height": 100})
    engine.get_screenshot = MagicMock(return_value=np.zeros((100, 100, 3), dtype=np.uint8))
    engine.input = MagicMock()
    engine.detector = MagicMock()

    executed_actions = []

    mock_action = MagicMock()
    mock_action.id = "test_action"
    mock_action.display_name = "Test Action"
    mock_action.execute = lambda eng, scr, crd, det: executed_actions.append("executed")

    with pytest.MonkeyPatch.context() as m:
        from lwck.bot import actions
        m.setattr(actions, "AVAILABLE_ACTIONS", [mock_action])
        
        engine.play_action("test_action")
        time.sleep(0.5)  # Wait for background thread execution
        
        assert "executed" in executed_actions
