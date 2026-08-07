from unittest.mock import MagicMock
import pytest

def test_engine_stop_doing():
    from lwck.bot.engine import GameEngine

    engine = MagicMock(spec=GameEngine)
    engine.input = MagicMock()
    engine.is_paused = False
    engine.current_running_mode = "custom_1"

    # Call real stop_doing logic
    GameEngine.stop_doing(engine)

    assert engine.is_paused is True
    assert engine.current_running_mode is None
    engine.input.unlock.assert_called_once()
