import time
import random
import threading
import math
import numpy as np
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Controller as KeyboardController, Key

from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Controller as KeyboardController, Key

def humanize_path(start, end, steps=20):
    path = []
    for i in range(steps):
        t = i / float(steps - 1)
        x = start[0] + (end[0] - start[0]) * t
        y = start[1] + (end[1] - start[1]) * t
        
        # Add random noise (higher in the middle of the path, zero at endpoints)
        noise_x = np.sin(t * np.pi) * random.uniform(-15, 15)
        noise_y = np.sin(t * np.pi) * random.uniform(-15, 15)
        
        path.append((int(x + noise_x), int(y + noise_y)))
    return path

class InputManager:
    def __init__(self):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.is_active = False
        self.is_moving = False
        self.expected_pos = None
        self.last_activity_time = time.time()
        threading.Thread(target=self._monitor, daemon=True).start()

    def _monitor(self):
        # Create a thread-local mouse controller for thread-safety on X11
        monitor_mouse = MouseController()
        last_mouse_pos = monitor_mouse.position
        
        while True:
            time.sleep(0.01)
            curr = monitor_mouse.position
            
            # Detect ANY mouse movement
            if curr != last_mouse_pos:
                # If active, check if it deviates from expected
                if self.is_active:
                    expected = self.expected_pos
                    if expected is not None and not self.is_moving:
                        dist = math.hypot(curr[0] - expected[0], curr[1] - expected[1])
                        if dist > 15: # Human moved mouse
                            monitor_mouse.position = expected # Force it back!
                            self.last_activity_time = time.time() # Register human intent to interrupt
                            time.sleep(0.05) # Wait for X11 to process the warp before checking again
                else:
                    # If not active, any movement that isn't landing on the bot's last expected position is human activity
                    expected = self.expected_pos
                    if expected is not None:
                        dist = math.hypot(curr[0] - expected[0], curr[1] - expected[1])
                        if dist > 5: # Ignore the final async bot movement or 1px jitters
                            self.last_activity_time = time.time()
                    else:
                        self.last_activity_time = time.time()
                        
                last_mouse_pos = monitor_mouse.position

    def lock(self):
        self.is_active = True
        self.expected_pos = self.mouse.position

    def unlock(self):
        self.is_active = False
        # Do NOT clear expected_pos here, we need it to filter the final async movement

    def click(self, x: int, y: int, button: str = "left", delay: float = 0.1, restore_pos: bool = False):
        """
        Moves the mouse to (x, y) and clicks the specified button.
        If restore_pos is True, returns the mouse to its original position after clicking.
        """
        original_pos = self.mouse.position if restore_pos else None
        
        self.move(x, y)
        time.sleep(delay)
        
        btn = Button.left
        if button.lower() == "right":
            btn = Button.right
        elif button.lower() == "middle":
            btn = Button.middle
            
        self.mouse.press(btn)
        time.sleep(0.05)
        self.mouse.release(btn)
        
        if restore_pos and original_pos:
            time.sleep(0.05) # Brief delay to ensure click registers before moving back
            self.move(original_pos[0], original_pos[1], duration=0.05)

    def move(self, x: int, y: int, duration: float = 0.15):
        """
        Moves the mouse to (x, y) using a humanized path.
        """
        start_x, start_y = self.mouse.position
        steps = int(max(duration * 60, 10))
        
        self.is_moving = True
        try:
            path = humanize_path((start_x, start_y), (x, y), steps)
            for px, py in path:
                self.expected_pos = (px, py)
                self.mouse.position = (px, py)
                time.sleep(duration / steps)
                
            self.expected_pos = (x, y)
            self.mouse.position = (x, y)
            
            # Wait for X11 to physically catch up
            start_wait = time.time()
            while time.time() - start_wait < 0.2:
                curr = self.mouse.position
                if math.hypot(curr[0] - x, curr[1] - y) <= 5:
                    break
                time.sleep(0.01)
                
            # If the cursor was clamped or snapped by the WM, accept its final position
            self.expected_pos = self.mouse.position
        finally:
            self.is_moving = False

    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int, duration: float = 0.5):
        """
        Drags the mouse from start to end position over a duration.
        """
        self.mouse.position = (start_x, start_y)
        time.sleep(0.1)
        
        self.mouse.press(Button.left)
        time.sleep(0.1)
        
        steps = int(duration * 60) # 60Hz update rate roughly
        if steps < 1: steps = 1
        
        dx = (end_x - start_x) / steps
        dy = (end_y - start_y) / steps
        
        self.is_moving = True
        try:
            curr_x, curr_y = start_x, start_y
            for _ in range(steps):
                curr_x += dx
                curr_y += dy
                self.expected_pos = (int(curr_x), int(curr_y))
                self.mouse.position = self.expected_pos
                time.sleep(duration / steps)
                
            time.sleep(0.1)
            self.mouse.release(Button.left)
            self.expected_pos = (end_x, end_y)
            
            # Wait for X11 to physically catch up
            start_wait = time.time()
            while time.time() - start_wait < 0.2:
                curr = self.mouse.position
                if math.hypot(curr[0] - end_x, curr[1] - end_y) <= 5:
                    break
                time.sleep(0.01)
                
            # If the cursor was clamped or snapped by the WM, accept its final position
            self.expected_pos = self.mouse.position
        finally:
            self.is_moving = False

    def type_text(self, text: str, delay: float = 0.05):
        """
        Types out a string of text with an optional delay between keystrokes.
        """
        for char in text:
            self.keyboard.type(char)
            time.sleep(delay)

    def press_key(self, key_name: str):
        """
        Presses a specific key (e.g. 'enter', 'esc', 'a').
        """
        if hasattr(Key, key_name.lower()):
            self.keyboard.tap(getattr(Key, key_name.lower()))
        else:
            self.keyboard.tap(key_name)
