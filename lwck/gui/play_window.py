import tkinter as tk
from tkinter import ttk
from lwck.config.settings import settings
from lwck.bot.modes import get_available_modes
from lwck.bot.actions import AVAILABLE_ACTIONS

class PlayWindow:
    def __init__(self, engine=None, on_close_callback=None):
        self.engine = engine
        self.on_close_callback = on_close_callback

        self.root = tk.Tk()
        self.root.title("Last War Bot - Quick Launcher (Ctrl+U)")
        self.root.geometry("380x200")
        self.root.resizable(False, False)

        # Center on screen
        self.root.eval('tk::PlaceWindow . center')

        self._create_widgets()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        row = 0
        # --- Mode Selection ---
        ttk.Label(main_frame, text="Select Mode:", font=("Helvetica", 10, "bold")).grid(row=row, column=0, sticky=tk.W, pady=5)
        
        available_modes = get_available_modes()
        mode_names = {mode.display_name: mode.id for mode in available_modes}
        mode_ids = {mode.id: mode.display_name for mode in available_modes}

        saved_mode = settings.get_parameter("current_mode") or "none"
        self.mode_var = tk.StringVar(value=saved_mode)
        display_mode_val = tk.StringVar(value=mode_ids.get(self.mode_var.get(), "None"))

        def on_mode_change(*args):
            self.mode_var.set(mode_names.get(display_mode_val.get(), "none"))

        display_mode_val.trace_add("write", on_mode_change)

        dropdown_mode = ttk.OptionMenu(main_frame, display_mode_val, display_mode_val.get(), *list(mode_names.keys()))
        dropdown_mode.grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)

        def play_mode():
            selected_mode = self.mode_var.get()
            settings.set_parameter("current_mode", selected_mode)
            self._close_window()
            if self.engine:
                self.engine.play_mode(selected_mode)

        btn_play_mode = ttk.Button(main_frame, text="Play Mode", command=play_mode)
        btn_play_mode.grid(row=row, column=2, sticky=tk.W, padx=5, pady=5)

        row += 1
        # --- Action Selection ---
        ttk.Label(main_frame, text="Select Action:", font=("Helvetica", 10, "bold")).grid(row=row, column=0, sticky=tk.W, pady=15)
        
        action_names = {action.display_name: action.id for action in AVAILABLE_ACTIONS}
        action_ids = {action.id: action.display_name for action in AVAILABLE_ACTIONS}

        saved_action = settings.get_parameter("current_action") or "none"
        self.action_var = tk.StringVar(value=saved_action)
        display_action_val = tk.StringVar(value=action_ids.get(self.action_var.get(), "None"))

        def on_action_change(*args):
            self.action_var.set(action_names.get(display_action_val.get(), "none"))

        display_action_val.trace_add("write", on_action_change)

        dropdown_action = ttk.OptionMenu(main_frame, display_action_val, display_action_val.get(), *list(action_names.keys()))
        dropdown_action.grid(row=row, column=1, sticky=tk.W, padx=10, pady=15)

        def play_action():
            selected_action = self.action_var.get()
            settings.set_parameter("current_action", selected_action)
            self._close_window()
            if self.engine:
                self.engine.play_action(selected_action)

        btn_play_action = ttk.Button(main_frame, text="Play Action", command=play_action)
        btn_play_action.grid(row=row, column=2, sticky=tk.W, padx=5, pady=15)

    def _close_window(self):
        self.root.destroy()
        if self.on_close_callback:
            self.on_close_callback()

    def _on_close(self):
        self._close_window()

def open_play_gui(engine=None, on_close=None):
    app = PlayWindow(engine=engine, on_close_callback=on_close)
    app.root.mainloop()
