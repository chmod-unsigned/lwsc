import sys
import os
import time
from abc import ABC, abstractmethod
import mss
import cv2
import numpy as np
import glob
import atexit

def clean_screenshots(output_dir: str = "screenshots"):
    """
    Deletes all .png files inside the screenshots directory upon exit.
    """
    if not os.path.exists(output_dir):
        return
    png_files = glob.glob(os.path.join(output_dir, "*.png"))
    for filepath in png_files:
        try:
            os.remove(filepath)
        except Exception as e:
            print(f"[ScreenshotManager] Failed to delete {filepath}: {e}")
    if png_files:
        print(f"[ScreenshotManager] Cleaned up {len(png_files)} screenshot PNG file(s).")

atexit.register(clean_screenshots)

class Screenshot(ABC):
    @abstractmethod
    def capture(self, coordinates: dict) -> np.ndarray | None: pass

class ScreenshotWindows(Screenshot):
    def capture(self, coordinates: dict) -> np.ndarray | None:
        with mss.mss() as sct:
            return cv2.cvtColor(np.array(sct.grab(coordinates)), cv2.COLOR_BGRA2BGR)


class ScreenshotLinux(Screenshot):
    def capture(self, coordinates: dict) -> np.ndarray | None:
        with mss.mss() as sct:
            try:
                # sct.monitors[0] is the virtual screen containing all monitors.
                # In mss, coordinates are relative to the virtual screen.
                monitor = sct.monitors[0]
                min_x = monitor["left"]
                min_y = monitor["top"]
                max_x = min_x + monitor["width"]
                max_y = min_y + monitor["height"]

                left = int(coordinates.get("left", 0))
                top = int(coordinates.get("top", 0))
                width = int(coordinates.get("width", 100))
                height = int(coordinates.get("height", 100))

                # Calculate intersection of requested rectangle and virtual screen
                clamped_left = max(min_x, left)
                clamped_top = max(min_y, top)
                clamped_right = min(max_x, left + width)
                clamped_bottom = min(max_y, top + height)

                clamped_width = clamped_right - clamped_left
                clamped_height = clamped_bottom - clamped_top

                if clamped_width <= 0 or clamped_height <= 0:
                    print(f"[KO] Window is completely off-screen after clamping (w: {clamped_width}, h: {clamped_height})")
                    return None

                sanitized_coords = {
                    "left": clamped_left,
                    "top": clamped_top,
                    "width": clamped_width,
                    "height": clamped_height
                }

                sct_img = sct.grab(sanitized_coords)
                return cv2.cvtColor(np.array(sct_img), cv2.COLOR_BGRA2BGR)
            except Exception as e:
                print(f"[KO] Linux native grab crashed: {e}")
                return None

class ScreenshotOSX(Screenshot):
    def capture(self, coordinates: dict) -> np.ndarray | None:
        with mss.mss() as sct:
            return cv2.cvtColor(np.array(sct.grab(coordinates)), cv2.COLOR_BGRA2BGR)

class ScreenshotManager:
    def __init__(self):
        self._os_screenshot = self._bootstrap_os_screenshot()

    def clean_screenshots(self, output_dir: str = "screenshots"):
        clean_screenshots(output_dir)

    def _bootstrap_os_screenshot(self) -> Screenshot:
        if sys.platform.startswith("win"):
            return ScreenshotWindows()
        elif sys.platform.startswith("linux"):
            return ScreenshotLinux()
        elif sys.platform.startswith("darwin"):
            return ScreenshotOSX()
        else:
            raise NotImplementedError(f"Unsupported OS for screenshot: {sys.platform}")

    def capture_zone(self, coordinates: dict, output_dir: str = "screenshots", event: str = None) -> str | None:
        if not coordinates:
            return None
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        try:
            img_bgr = self._os_screenshot.capture(coordinates)
            if img_bgr is None:
                return None

            timestamp = time.strftime("%Y%m%d-%H%M%S")
            pre_filename = f"capture_{timestamp}"
            if event is not None:
                pre_filename = f"{pre_filename}_{event}"
            filename = os.path.join(output_dir, f"{pre_filename}.png")
            cv2.imwrite(filename, img_bgr)

            return filename
        except Exception as e:
            print(f"[KO] Failed to save screenshot: {e}")

            return None

    def select_zone(self, window_coordinates: dict) -> dict | None:
        print("Capturing window for static region selection...")
        full_img = self._os_screenshot.capture(window_coordinates)
        if full_img is None:
            print("[KO] Could not capture window for selection.")

            return None

        # Create a named window and explicitly force it to stay on top if possible
        title = "Select region (Press ENTER to validate, C to cancel)"
        cv2.namedWindow(title, cv2.WINDOW_NORMAL)
        cv2.imshow(title, full_img)

        # This allows you to draw on a completely frozen frame
        # without passing mouse events down to the game layer beneath
        roi = cv2.selectROI(title, full_img, fromCenter=False, showCrosshair=False)
        cv2.destroyWindow(title)
        cv2.waitKey(1)

        x_rel, y_rel, w, h = roi

        if w == 0 or h == 0:
            print("[!!] Selection cancelled by user.")

            return None

        absolute_zone = {
            "left": int(window_coordinates["left"]) + int(x_rel),
            "top": int(window_coordinates["top"]) + int(y_rel),
            "width": int(w),
            "height": int(h),
        }

        return absolute_zone