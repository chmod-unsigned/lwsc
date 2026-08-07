import time
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor

from typing import TYPE_CHECKING
from lwck.wm.window_manager import WindowManager
from lwck.io.screenshot import ScreenshotManager
from lwck.io.input_manager import InputManager

if TYPE_CHECKING:
    from lwck.bot.workflow.state import GameState

class GameEngine:
    def __init__(self, target_title: str):
        self.target_title = target_title
        self.is_paused = False
        
        print(f"Waiting for window '{target_title}' to appear...")
        while True:
            try:
                self.wm = WindowManager(target_title)
                break
            except RuntimeError:
                time.sleep(1)
        print(f"Found window '{target_title}'!")
        
        self.screenshot = ScreenshotManager()
        self.input = InputManager()
        self.executor = ThreadPoolExecutor(max_workers=1)
        
        self.current_menu: str | None = None
        self.active_tab: str | None = None
        self.active_sub_tab: str | None = None
        import threading
        self._state_lock = threading.Lock()

        from lwck.cv.detector import TemplateDetector
        from lwck.bot.workflow.state import GameState
        self.detector = TemplateDetector()
        self.current_state: GameState = GameState.UNKNOWN
        self.current_main_state: GameState = GameState.UNKNOWN
        self.current_running_mode = None

    def detect_state(self, screen: np.ndarray | None = None) -> "GameState":
        """
        Captures the screen (if screen is None) and detects the current GameState.
        Updates self.current_state and self.current_main_state in a thread-safe manner.
        Returns the detected GameState.
        """
        if screen is None:
            screen = self.get_screenshot(save_debug=False)
        if screen is None:
            return GameState.UNKNOWN

        from lwck.bot.workflow.state import GameStateDetector, STATE_PREREQUISITES, MAIN_STATES
        from lwck.bot.workflow.state_logger import state_logger

        if not hasattr(self, "_state_lock"):
            import threading
            self._state_lock = threading.Lock()

        with self._state_lock:
            state_detector = GameStateDetector()
            state = state_detector.detect(screen, self.detector)
            self.current_state = state

            if state in MAIN_STATES:
                self.current_main_state = state
            elif state in STATE_PREREQUISITES:
                parent = STATE_PREREQUISITES[state]
                while parent not in MAIN_STATES and parent in STATE_PREREQUISITES:
                    parent = STATE_PREREQUISITES[parent]
                if parent in MAIN_STATES:
                    self.current_main_state = parent

            state_logger.log_state(state, main_state=self.current_main_state)
            return state

    def play_mode(self, mode_id: str, on_complete=None):
        """
        Executes the specified mode once in a separate thread.
        """
        import threading
        from lwck.bot.modes import get_available_modes

        running_mode = getattr(self, "current_running_mode", None)
        if running_mode is not None and running_mode.id not in ("none", "schedule"):
            print(f"[Engine] Cannot switch mode: Mode '{running_mode.display_name}' is already running!")
            return

        available_modes = get_available_modes()
        mode = next((m for m in available_modes if m.id == mode_id), None)
        if not mode:
            print(f"[Engine] Mode '{mode_id}' not found.")
            return

        def _run():
            was_paused = self.is_paused
            self.is_paused = False
            try:
                self.focus()
                time.sleep(0.1)
                
                if not self.wm.is_focused():
                    print(f"[Engine] Cannot play mode '{mode.display_name}': Failed to focus game window.")
                    return

                coords = self.get_coordinates()
                if not coords:
                    print(f"[Engine] Cannot play mode '{mode.display_name}': Coordinates unavailable.")
                    return

                screen = self.get_screenshot()
                if screen is None:
                    print(f"[Engine] Cannot play mode '{mode.display_name}': Failed to capture screen.")
                    return

                print(f"[Engine] Playing mode '{mode.display_name}'...")
                self.current_running_mode = mode
                self.input.lock()
                try:
                    mode.execute(self, screen, coords, self.detector)
                except Exception as e:
                    print(f"[Engine] Error executing mode '{mode.display_name}': {e}")
                finally:
                    self.input.unlock()
                    self.current_running_mode = None
                    from lwck.config.settings import settings
                    settings.set_parameter("current_mode", "none")
                    print(f"[Engine] Mode '{mode.display_name}' finished. Reset to 'none'.")
            finally:
                self.is_paused = was_paused
                if on_complete:
                    on_complete()

        # Run in a separate thread so it doesn't block GUI or the main executor
        threading.Thread(target=_run, daemon=True).start()

    def play_action(self, action_id: str, on_complete=None):
        """
        Executes the specified action once in a separate thread.
        """
        import threading
        from lwck.bot.actions import AVAILABLE_ACTIONS

        action = next((a for a in AVAILABLE_ACTIONS if a.id == action_id), None)
        if not action:
            print(f"[Engine] Action '{action_id}' not found.")
            return

        def _run():
            was_paused = self.is_paused
            self.is_paused = False
            try:
                self.focus()
                time.sleep(0.1)
                
                if not self.wm.is_focused():
                    print(f"[Engine] Cannot play action '{action.display_name}': Failed to focus game window.")
                    return

                coords = self.get_coordinates()
                if not coords:
                    print(f"[Engine] Cannot play action '{action.display_name}': Coordinates unavailable.")
                    return

                screen = self.get_screenshot()
                if screen is None:
                    print(f"[Engine] Cannot play action '{action.display_name}': Failed to capture screen.")
                    return

                print(f"[Engine] Playing action '{action.display_name}'...")
                self.input.lock()
                try:
                    action.execute(self, screen, coords, self.detector)
                except Exception as e:
                    print(f"[Engine] Error executing action '{action.display_name}': {e}")
                finally:
                    self.input.unlock()
                    print(f"[Engine] Action '{action.display_name}' finished.")
            finally:
                self.is_paused = was_paused
                if on_complete:
                    on_complete()

        threading.Thread(target=_run, daemon=True).start()

    def toggle_pause(self) -> bool:
        """
        Toggles the pause state of the engine.
        """
        self.is_paused = not self.is_paused
        return self.is_paused

    def stop_doing(self):
        """
        Stops the currently executing action or mode sequence immediately.
        """
        print("[Engine] Stop doing command triggered (<shift>+s)! Halting current execution...")
        self.is_paused = True
        self.current_running_mode = None
        try:
            self.input.unlock()
        except Exception:
            pass

    def resume(self):
        """
        Resumes the engine if paused.
        """
        if self.is_paused:
            self.is_paused = False
            print("[Engine] Bot resumed!")

    def sleep(self, duration: float):
        """
        Sleeps for the given duration.
        """
        time.sleep(duration)

    def shutdown(self, wait=True):
        """
        Shuts down the background action thread and cleans up screenshots.
        """
        self.executor.shutdown(wait=wait)
        if hasattr(self, "screenshot"):
            self.screenshot.clean_screenshots()

    def wait_actions(self):
        """
        Blocks until all currently queued actions are completed.
        """
        # A simple way to wait is to submit a dummy task and wait for it
        future = self.executor.submit(lambda: None)
        future.result()

    def focus(self) -> bool:
        """
        Tries to focus the window. Returns True if successful.
        """
        return self.wm.force_focus()

    def get_coordinates(self) -> dict | None:
        """
        Returns the absolute coordinates of the window: {top, left, width, height}.
        """
        return self.wm.get_coordinates()

    def get_screenshot(self, save_debug: bool = True) -> np.ndarray | None:
        """
        Captures and returns the current visual state of the window as a BGR numpy array.
        Saves the screenshot to 'last_screenshot.png' for debugging.
        """
        coords = self.get_coordinates()
        if not coords:
            return None
        img = self.screenshot._os_screenshot.capture(coords)
        if img is not None:
            self.last_screenshot = img
            if save_debug:
                try:
                    cv2.imwrite("last_screenshot.png", img)
                except Exception as e:
                    print(f"[Engine] Debug screenshot write failed: {e}")
        return img

    def save_last_screenshot(self, filepath: str = "last_screenshot.png") -> bool:
        """
        Saves the last captured screenshot to the specified file path.
        """
        if hasattr(self, "last_screenshot") and self.last_screenshot is not None:
            try:
                cv2.imwrite(filepath, self.last_screenshot)
                return True
            except Exception as e:
                print(f"[Engine] Failed to save screenshot to {filepath}: {e}")
        return False

    def click(self, relative_x: int, relative_y: int, button: str = "left", delay: float = 0.1, restore_pos: bool = False):
        """
        Clicks at the specified (relative_x, relative_y) offset from the window's top-left origin.
        If restore_pos is True, returns the mouse to its original position after clicking.
        """
        coords = self.get_coordinates()
        if not coords:
            raise RuntimeError(f"Window '{self.target_title}' not found or coordinates unavailable.")
        
        abs_x = coords["left"] + relative_x
        abs_y = coords["top"] + relative_y
        
        self.click_absolute(abs_x, abs_y, button, delay, restore_pos)

    def find_and_click(self, screen: np.ndarray, coords: dict, image_path: str, detector, threshold: float = 0.8, restore_pos: bool = True, log_prefix: str = "") -> bool:
        """
        Helper that finds an image on the screen, clicks it if found, and updates/detects the new main and sub states.
        Returns True if clicked.
        """
        pos = detector.find(screen, image_path, threshold=threshold)
        if pos:
            abs_x = coords["left"] + pos[0]
            abs_y = coords["top"] + pos[1]
            if log_prefix:
                print(f"[{log_prefix}] Found {image_path.split('/')[-1]}! Clicking...")
            self.click_absolute(abs_x, abs_y, restore_pos=restore_pos)
            self.wait_actions()
            time.sleep(0.6)
            fresh_screen = self.get_screenshot(save_debug=False)
            if fresh_screen is not None:
                self.detect_state(fresh_screen)
            return True
        return False

    def click_and_detect(self, relative_x: int, relative_y: int, button: str = "left", delay: float = 0.1, restore_pos: bool = False) -> "GameState":
        """
        Clicks at (relative_x, relative_y), waits for action completion, and returns the new detected GameState.
        """
        self.click(relative_x, relative_y, button, delay, restore_pos)
        self.wait_actions()
        time.sleep(0.6)
        fresh_screen = self.get_screenshot(save_debug=False)
        return self.detect_state(fresh_screen)

    def click_absolute(self, abs_x: int, abs_y: int, button: str = "left", delay: float = 0.1, restore_pos: bool = False):
        """
        Clicks exactly at the screen coordinates (abs_x, abs_y) without fetching window geometry.
        """
        self.executor.submit(self.input.click, abs_x, abs_y, button, delay, restore_pos)

    def move(self, relative_x: int, relative_y: int):
        """
        Moves the mouse to the specified (relative_x, relative_y) offset from the window's origin.
        """
        coords = self.get_coordinates()
        if not coords:
            raise RuntimeError(f"Window '{self.target_title}' not found or coordinates unavailable.")
        
        abs_x = coords["left"] + relative_x
        abs_y = coords["top"] + relative_y
        
        # Submit to background thread
        self.executor.submit(self.input.move, abs_x, abs_y)

    def drag(self, start_rel_x: int, start_rel_y: int, end_rel_x: int, end_rel_y: int, duration: float = 0.5):
        """
        Drags the mouse from start to end relative coordinates.
        """
        coords = self.get_coordinates()
        if not coords:
            raise RuntimeError(f"Window '{self.target_title}' not found or coordinates unavailable.")
            
        abs_start_x = coords["left"] + start_rel_x
        abs_start_y = coords["top"] + start_rel_y
        abs_end_x = coords["left"] + end_rel_x
        abs_end_y = coords["top"] + end_rel_y
        
        # Submit to background thread
        self.executor.submit(self.input.drag, abs_start_x, abs_start_y, abs_end_x, abs_end_y, duration)

    def type_text(self, text: str, delay: float = 0.05):
        """
        Types the given text into the active window.
        """
        self.focus()
        
        # Submit to background thread
        def _type():
            time.sleep(0.1)
            self.input.type_text(text, delay)
            
        self.executor.submit(_type)
