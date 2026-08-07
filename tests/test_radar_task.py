from unittest.mock import MagicMock, ANY
import numpy as np
import pytest

def test_radar_task_state_and_action():
    from lwck.bot.workflow.state import GameState, GameStateDetector, STATE_TEMPLATES
    from lwck.bot.actions.radar_task import RadarTaskAction

    # 1. Verify Enum and Template mapping
    assert GameState.RADAR_TASK in GameState
    assert GameState.RADAR_TASK in STATE_TEMPLATES
    
    # 2. Verify Action properties
    action = RadarTaskAction()
    assert action.id == "radar_task"
    assert action.display_name == "Radar Task"

    # 3. Test execution logic
    engine = MagicMock()
    engine.detect_state.return_value = GameState.AREA
    engine.current_main_state = GameState.AREA
    engine.find_and_click.return_value = True
    engine.get_screenshot.return_value = np.zeros((100, 100, 3), dtype=np.uint8)

    detector = MagicMock()
    coords = {"left": 0, "top": 0, "width": 100, "height": 100}

    action.execute(engine, np.zeros((100, 100, 3), dtype=np.uint8), coords, detector)

    engine.find_and_click.assert_called_once_with(
        ANY, coords, "assets/lw/button/radar_task.png", detector, log_prefix="RadarTask"
    )

def test_radar_task_exit():
    from lwck.bot.workflow.radar_task import RadarTaskWorkflow
    from lwck.bot.workflow.state import GameState

    engine = MagicMock()
    engine.get_screenshot.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
    engine.detect_state.return_value = GameState.AREA

    workflow = RadarTaskWorkflow()
    exited = workflow.exit(engine)

    assert exited is True
    engine.focus.assert_called_once()
    engine.input.press_key.assert_called_once_with("esc")
    engine.detect_state.assert_called_once()

def test_radar_task_esc_shortcut():
    from lwck.io.shortcuts import ShortcutManager
    from lwck.config.settings import settings

    # Verify settings default
    shortcut = settings.get_shortcut("action_exit_radar_task", scope="radar_task")
    assert shortcut == "<esc>"

    engine = MagicMock()
    mgr = ShortcutManager(engine)
    handler = mgr._state_handlers.get("radar_task", {}).get("action_exit_radar_task")
    assert handler is not None

    # Trigger handler
    engine.get_screenshot.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
    from lwck.bot.workflow.state import GameState
    engine.detect_state.return_value = GameState.AREA
    handler()

    engine.focus.assert_called_once()
    engine.input.press_key.assert_called_once_with("esc")

def test_radar_task_quick_claim_or_execute():
    from lwck.bot.workflow.radar_task import RadarTaskWorkflow

    engine = MagicMock()
    detector = MagicMock()
    coords = {"left": 0, "top": 0, "width": 100, "height": 100}
    screen = np.zeros((100, 100, 3), dtype=np.uint8)

    # 1. When claim_all.png is found
    engine.find_and_click.side_effect = lambda sc, co, template, det, log_prefix="": template == "assets/lw/en/radar_task/claim_all.png"
    workflow = RadarTaskWorkflow()
    res = workflow.quick_claim_or_execute(engine, screen, coords, detector)
    assert res is True

    # 2. When quick_execute.png is found
    engine.find_and_click.side_effect = lambda sc, co, template, det, log_prefix="": template == "assets/lw/en/radar_task/quick_execute.png"
    res = workflow.quick_claim_or_execute(engine, screen, coords, detector)
    assert res is True

    # 3. When neither is found
    engine.find_and_click.side_effect = lambda sc, co, template, det, log_prefix="": False
    res = workflow.quick_claim_or_execute(engine, screen, coords, detector)
    assert res is False

def test_radar_task_quick_claim_shortcut():
    from lwck.io.shortcuts import ShortcutManager
    from lwck.config.settings import settings

    shortcut = settings.get_shortcut("action_quick_claim_execute", scope="radar_task")
    assert shortcut == "<ctrl>+y"

    engine = MagicMock()
    mgr = ShortcutManager(engine)
    handler = mgr._state_handlers.get("radar_task", {}).get("action_quick_claim_execute")
    assert handler is not None

    engine.get_coordinates.return_value = {"left": 0, "top": 0, "width": 100, "height": 100}
    engine.get_screenshot.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
    engine.find_and_click.return_value = True

    handler()
    engine.find_and_click.assert_called_once()


