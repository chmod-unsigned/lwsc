import pytest
import numpy as np
from unittest.mock import MagicMock
from lwck.bot.workflow.state import GameState
from lwck.bot.workflow.area_center_base import AreaCenterBaseWorkflow
from lwck.bot.actions.area_center_base import AreaCenterBaseAction

def test_area_center_base_action_properties():
    action = AreaCenterBaseAction()
    assert action.id == "area_center_base"
    assert action.display_name == "Area Center Base"

def test_area_center_base_workflow_from_headquarter():
    workflow = AreaCenterBaseWorkflow()
    mock_engine = MagicMock()
    mock_engine.detect_state.return_value = GameState.HEADQUARTER
    mock_engine.current_main_state = GameState.HEADQUARTER
    mock_engine.find_and_click.return_value = True

    dummy_screen = np.zeros((100, 100, 3), dtype=np.uint8)
    coords = {"top": 0, "left": 0}
    mock_detector = MagicMock()

    res = workflow.execute(mock_engine, dummy_screen, coords, mock_detector)
    assert res is True
    mock_engine.find_and_click.assert_called_once_with(
        dummy_screen, coords, "assets/lw/en/headquarter/world_button.png", mock_detector, log_prefix="AreaCenterBase"
    )

def test_area_center_base_workflow_from_area():
    workflow = AreaCenterBaseWorkflow()
    mock_engine = MagicMock()
    
    # First detect returns AREA, second detect (after base click) returns HEADQUARTER
    def fake_detect(screen=None):
        if fake_detect.calls == 0:
            fake_detect.calls += 1
            mock_engine.current_main_state = GameState.AREA
            return GameState.AREA
        else:
            mock_engine.current_main_state = GameState.HEADQUARTER
            return GameState.HEADQUARTER
    fake_detect.calls = 0

    mock_engine.detect_state.side_effect = fake_detect
    mock_engine.current_main_state = GameState.AREA
    mock_engine.get_screenshot.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
    mock_engine.find_and_click.return_value = True

    dummy_screen = np.zeros((100, 100, 3), dtype=np.uint8)
    coords = {"top": 0, "left": 0}
    mock_detector = MagicMock()

    res = workflow.execute(mock_engine, dummy_screen, coords, mock_detector)
    assert res is True
    assert mock_engine.find_and_click.call_count == 2
