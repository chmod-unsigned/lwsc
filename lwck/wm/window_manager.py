import sys
import subprocess
from abc import ABC, abstractmethod

class Window(ABC):
    def __init__(self, target_title: str):
        self.target_title = target_title

    @abstractmethod
    def list_all(self) -> list[str]: pass

    @abstractmethod
    def get_rect(self) -> dict | None: pass

    @abstractmethod
    def focus(self) -> bool: pass

    @abstractmethod
    def is_focused(self) -> bool: pass

class WindowWindows(Window):
    def __init__(self, target_title: str):
        super().__init__(target_title)
        import pygetwindow as gw
        try:
            self._win = gw.getWindowsWithTitle(self.target_title)[0]
        except IndexError:
            raise RuntimeError(f"Window with title '{self.target_title}' not found.")

    def list_all(self) -> list[str]:
        import pygetwindow as gw
        return [win.title for win in gw.getAllWindows() if win.title.strip() != ""]

    def get_rect(self) -> dict | None:
        try:
            return {"top": self._win.top, "left": self._win.left, "width": self._win.width, "height": self._win.height}
        except Exception:
            return None

    def focus(self) -> bool:
        try:
            if self._win.isMinimized: self._win.restore()
            self._win.activate()
            return True
        except Exception:
            return False

    def is_focused(self) -> bool:
        import pygetwindow as gw
        try:
            active_win = gw.getActiveWindow()
            if active_win:
                return active_win._hWnd == self._win._hWnd
        except Exception:
            pass
        return False

class WindowLinux(Window):
    def __init__(self, target_title: str):
        super().__init__(target_title)
        try:
            # find the first matching window ID
            self.win_id = subprocess.check_output(
                ["xdotool", "search", "--name", self.target_title], 
                stderr=subprocess.DEVNULL
            ).decode().splitlines()[0]
        except Exception:
            raise RuntimeError(f"Window with title '{self.target_title}' not found.")

    def list_all(self) -> list[str]:
        try:
            output = subprocess.check_output(["wmctrl", "-l"], stderr=subprocess.DEVNULL).decode("utf-8")
            return [line.split(None, 3)[3] for line in output.splitlines() if len(line.split(None, 3)) == 4]
        except FileNotFoundError:
            return []

    def get_rect(self) -> dict | None:
        try:
            try:
                # Try using xwininfo to get accurate absolute coordinates (avoiding WM decoration double offsets)
                info = subprocess.check_output(["xwininfo", "-id", self.win_id], stderr=subprocess.DEVNULL).decode()
                x, y, w, h = None, None, None, None
                for line in info.splitlines():
                    line = line.strip()
                    if line.startswith("Absolute upper-left X:"):
                        x = int(line.split(":")[1].strip())
                    elif line.startswith("Absolute upper-left Y:"):
                        y = int(line.split(":")[1].strip())
                    elif line.startswith("Width:"):
                        w = int(line.split(":")[1].strip())
                    elif line.startswith("Height:"):
                        h = int(line.split(":")[1].strip())
                if None not in (x, y, w, h):
                    return {"top": y, "left": x, "width": w, "height": h}
            except Exception:
                pass

            # Fallback to xdotool getwindowgeometry
            geo = subprocess.check_output(["xdotool", "getwindowgeometry", self.win_id]).decode()
            lines = geo.splitlines()
            pos_line = [l for l in lines if "Position:" in l][0]
            size_line = [l for l in lines if "Geometry:" in l][0]
            x, y = map(int, pos_line.split(":")[1].split()[0].split(","))
            w, h = map(int, size_line.split(":")[1].strip().split("x"))

            return {"top": y, "left": x, "width": w, "height": h}
        except Exception:
            return None

    def focus(self) -> bool:
        try:
            subprocess.run(["xdotool", "windowactivate", self.win_id], check=True, stderr=subprocess.DEVNULL)
            return True
        except Exception:
            return False

    def is_focused(self) -> bool:
        try:
            active_id = subprocess.check_output(
                ["xdotool", "getactivewindow"], 
                stderr=subprocess.DEVNULL
            ).decode("utf-8").strip()
            return active_id == self.win_id
        except Exception:
            return False

class WindowOSX(Window):
    def __init__(self, target_title: str):
        super().__init__(target_title)
        # Verify the window exists
        script = f'tell application "System Events" to tell process "{self.target_title}" to get value of attribute "AXPosition" of window 1'
        try:
            subprocess.check_output(["osascript", "-e", script], stderr=subprocess.DEVNULL)
        except Exception:
            raise RuntimeError(f"Window with title '{self.target_title}' not found.")

    def list_all(self) -> list[str]:
        cmd = 'tell application "System Events" to get name of every window of (every process whose visible is true)'
        try:
            output = subprocess.check_output(["osascript", "-e", cmd]).decode("utf-8")

            return [t.strip() for t in output.split(",") if t.strip() != ""]
        except Exception:
            return []

    def get_rect(self) -> dict | None:
        script = f'tell application "System Events" to tell process "{self.target_title}" to get value of attribute "AXPosition" of window 1 & value of attribute "AXSize" of window 1'
        try:
            out = subprocess.check_output(["osascript", "-e", script]).decode("utf-8").strip()
            x, y, w, h = map(int, out.split(","))

            return {"top": y, "left": x, "width": w, "height": h}
        except Exception:
            return None

    def focus(self) -> bool:
        try:
            subprocess.run(["osascript", "-e", f'tell application "{self.target_title}" to activate'], check=True)
            return True
        except Exception:
            return False

    def is_focused(self) -> bool:
        script = 'tell application "System Events" to get name of first application process whose frontmost is true'
        try:
            active_name = subprocess.check_output(["osascript", "-e", script], stderr=subprocess.DEVNULL).decode("utf-8").strip()
            return active_name == self.target_title
        except Exception:
            return False

class WindowManager:
    def __init__(self, target_title: str):
        self.target_title = target_title
        self._os_window = self._bootstrap_os_window()

    def _bootstrap_os_window(self) -> Window:
        if sys.platform.startswith("win"):
            return WindowWindows(self.target_title)
        elif sys.platform.startswith("linux"):
            return WindowLinux(self.target_title)
        elif sys.platform.startswith("darwin"):
            return WindowOSX(self.target_title)
        else:
            raise NotImplementedError(f"Unsupported OS : {sys.platform}")

    def get_list(self) -> list[str]:
        return self._os_window.list_all()

    def get_coordinates(self) -> dict | None:
        return self._os_window.get_rect()

    def force_focus(self) -> bool:
        return self._os_window.focus()

    def is_focused(self) -> bool:
        return self._os_window.is_focused()