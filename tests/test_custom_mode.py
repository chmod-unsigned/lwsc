import pytest
from unittest.mock import MagicMock
import numpy as np

def test_custom_mode_execution():
    from lwck.bot.modes.custom import CustomMode
    
    executed_sequence = []

    action1 = MagicMock()
    action1.id = "act1"
    action1.display_name = "Action 1"
    action1.execute = lambda eng, scr, crd, det: executed_sequence.append("act1")

    action2 = MagicMock()
    action2.id = "act2"
    action2.display_name = "Action 2"
    action2.execute = lambda eng, scr, crd, det: executed_sequence.append("act2")

    engine = MagicMock()
    engine.is_paused = False
    engine.get_coordinates.return_value = {"top": 0, "left": 0, "width": 100, "height": 100}
    engine.get_screenshot.return_value = np.zeros((100, 100, 3), dtype=np.uint8)

    with pytest.MonkeyPatch.context() as m:
        from lwck.bot import actions
        m.setattr(actions, "AVAILABLE_ACTIONS", [action1, action2])

        custom_mode = CustomMode(mode_id="custom_test", display_name="Test Mode", action_ids=["act1", "act2"])
        custom_mode.execute(engine, np.zeros((100, 100, 3), dtype=np.uint8), {}, MagicMock())

        assert executed_sequence == ["act1", "act2"]
