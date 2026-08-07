from unittest.mock import MagicMock
import numpy as np

def test_click_center_map_action():
    from lwck.bot.actions.click_center_map import ClickCenterMapAction

    engine = MagicMock()
    coords = {"left": 100, "top": 100, "width": 800, "height": 600}
    detector = MagicMock()
    screen = np.zeros((600, 800, 3), dtype=np.uint8)

    action = ClickCenterMapAction()
    assert action.id == "click_center_map"
    assert action.display_name == "Click Center Map"

    action.execute(engine, screen, coords, detector)

    # Center should be width // 2 = 400, height // 2 = 300
    engine.click_and_detect.assert_called_once_with(400, 300)
