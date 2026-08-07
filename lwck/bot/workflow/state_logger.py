import os
import logging
from lwck.bot.workflow.state import GameState

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "gamestate.log")

class GameStateLogger:
    def __init__(self, log_filepath: str = LOG_FILE):
        self.log_filepath = log_filepath
        os.makedirs(os.path.dirname(self.log_filepath), exist_ok=True)
        
        self._logger = logging.getLogger(f"gamestate_logger_{hash(log_filepath)}")
        self._logger.setLevel(logging.INFO)
        
        if not self._logger.handlers:
            handler = logging.FileHandler(self.log_filepath, encoding="utf-8")
            formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)
            
        self.last_logged_state: GameState | None = None

    def log_state(self, state: GameState, main_state: GameState | None = None, force: bool = False):
        """
        Logs state transition into logs/gamestate.log when state changes or when forced.
        """
        if force or state != self.last_logged_state:
            main_name = main_state.name if main_state else "UNKNOWN"
            sub_str = f", Sub state: {state.name}" if state != main_state and state != GameState.UNKNOWN else ""
            if self.last_logged_state is None:
                message = f"Initial state -> Main state: {main_name}{sub_str}"
            else:
                message = f"State changed ({self.last_logged_state.name} -> {state.name}) -> Main state: {main_name}{sub_str}"
            
            self._logger.info(message)
            self.last_logged_state = state

# Global instance for convenient import
state_logger = GameStateLogger()
