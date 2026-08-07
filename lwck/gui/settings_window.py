import tkinter as tk
from tkinter import ttk
from lwck.config.settings import settings

class SettingsWindow:
    def __init__(self, master=None, engine=None, on_close_callback=None):
        self.root = tk.Toplevel(master) if master else tk.Tk()
        self.root.title("LWSC - Settings")
        self.root.resizable(False, False)
        self.engine = engine
        self.on_close_callback = on_close_callback
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Force window to top
        self.root.attributes("-topmost", True)

        self._create_widgets()

    def _create_widgets(self):
        # Notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tab 1: Parameters
        tab_params = ttk.Frame(notebook)
        notebook.add(tab_params, text="Parameters")
        self._build_params_tab(tab_params)

        # Tab 2: Schedules
        tab_schedules = ttk.Frame(notebook)
        notebook.add(tab_schedules, text="Schedules")
        self._build_schedules_tab(tab_schedules)

        # Tab 3: Shortcuts
        tab_shortcuts = ttk.Frame(notebook)
        notebook.add(tab_shortcuts, text="Shortcuts")
        self._build_shortcuts_tab(tab_shortcuts)

        # Save Button
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        save_btn = ttk.Button(btn_frame, text="Close & Save", command=self._on_close)
        save_btn.pack(side=tk.RIGHT)

    def _build_schedules_tab(self, parent):
        from lwck.bot.modes import AVAILABLE_MODES
        from lwck.bot.actions import AVAILABLE_ACTIONS
        from lwck.bot.schedule import DAYS_OF_WEEK, ModeSchedule

        row = 0
        schedulable_items = []
        for m in AVAILABLE_MODES:
            if m.id not in ("none", "schedule"):
                schedulable_items.append((f"[Mode] {m.display_name}", "mode", m.id))
        for a in AVAILABLE_ACTIONS:
            schedulable_items.append((f"[Action] {a.display_name}", "action", a.id))

        if not schedulable_items:
            ttk.Label(parent, text="No items available for scheduling.").pack(padx=10, pady=10)
            return

        item_names = {display: (kind, item_id) for display, kind, item_id in schedulable_items}

        # Select Item to configure
        ttk.Label(parent, text="Configure Schedule for:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=10)
        self.selected_sched_item = tk.StringVar(value=schedulable_items[0][0])
        display_val = tk.StringVar(value=schedulable_items[0][0])

        dropdown = ttk.OptionMenu(parent, display_val, display_val.get(), *list(item_names.keys()))
        dropdown.grid(row=row, column=1, columnspan=2, sticky=tk.W, padx=10, pady=10)

        row += 1
        ttk.Separator(parent, orient='horizontal').grid(row=row, column=0, columnspan=3, sticky='ew', pady=5)
        row += 1

        # Enable Schedule Checkbox
        self.sched_enabled_var = tk.BooleanVar()
        cb_enabled = ttk.Checkbutton(parent, text="Enable Schedule for this Item", variable=self.sched_enabled_var)
        cb_enabled.grid(row=row, column=0, columnspan=3, sticky=tk.W, padx=10, pady=5)

        row += 1

        # Days of week checkboxes
        ttk.Label(parent, text="Active Days:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        days_frame = ttk.Frame(parent)
        days_frame.grid(row=row, column=1, columnspan=2, sticky=tk.W, padx=5, pady=5)

        self.day_vars = {}
        for d in DAYS_OF_WEEK:
            var = tk.BooleanVar()
            self.day_vars[d] = var
            cb = ttk.Checkbutton(days_frame, text=d[:3].capitalize(), variable=var)
            cb.pack(side=tk.LEFT, padx=3)

        row += 1

        # Start Time & End Time
        ttk.Label(parent, text="Start Time (HH:MM):").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        self.start_time_var = tk.StringVar(value="00:00")
        entry_start = ttk.Entry(parent, textvariable=self.start_time_var, width=8)
        entry_start.grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)

        row += 1

        ttk.Label(parent, text="End Time (HH:MM, optional):").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        self.end_time_var = tk.StringVar(value="")
        entry_end = ttk.Entry(parent, textvariable=self.end_time_var, width=8)
        entry_end.grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)

        # Store schedule dictionaries in memory
        self.mode_schedules_data = {}
        self.action_schedules_data = {}

        for display, kind, item_id in schedulable_items:
            if kind == "mode":
                sched_dict = settings.get_mode_schedule(item_id)
                self.mode_schedules_data[item_id] = ModeSchedule.from_dict(sched_dict).to_dict()
            else:
                sched_dict = settings.get_action_schedule(item_id)
                self.action_schedules_data[item_id] = ModeSchedule.from_dict(sched_dict).to_dict()

        def load_schedule_for_item(display_name):
            kind, item_id = item_names[display_name]
            if kind == "mode":
                data = self.mode_schedules_data.get(item_id, ModeSchedule().to_dict())
            else:
                data = self.action_schedules_data.get(item_id, ModeSchedule().to_dict())

            self.sched_enabled_var.set(data.get("enabled", True))
            active_days = data.get("days", DAYS_OF_WEEK)
            for d in DAYS_OF_WEEK:
                self.day_vars[d].set(d in active_days)
            self.start_time_var.set(data.get("start_time", "00:00"))
            self.end_time_var.set(data.get("end_time", ""))

        def save_current_item_schedule():
            curr_display = self.selected_sched_item.get()
            if curr_display in item_names:
                kind, item_id = item_names[curr_display]
                active_days = [d for d in DAYS_OF_WEEK if self.day_vars[d].get()]
                sched_dict = {
                    "enabled": self.sched_enabled_var.get(),
                    "days": active_days,
                    "start_time": self.start_time_var.get().strip(),
                    "end_time": self.end_time_var.get().strip()
                }
                if kind == "mode":
                    self.mode_schedules_data[item_id] = sched_dict
                else:
                    self.action_schedules_data[item_id] = sched_dict

        self._save_current_item_schedule = save_current_item_schedule

        def on_item_select(*args):
            save_current_item_schedule()
            new_display = display_val.get()
            self.selected_sched_item.set(new_display)
            load_schedule_for_item(new_display)

        display_val.trace_add("write", on_item_select)
        load_schedule_for_item(schedulable_items[0][0])

    def _build_shortcuts_tab(self, parent):
        self.shortcut_vars = {}  # {(scope, action_id): tk.StringVar}

        row = 0
        all_shortcuts = settings.get_all_shortcuts()

        for scope, actions in all_shortcuts.items():
            if not isinstance(actions, dict):
                continue

            # Scope header
            label = scope.upper().replace("_", " ")
            ttk.Label(parent, text=f"— {label} —", font=("Arial", 9, "bold")).grid(
                row=row, column=0, columnspan=2, sticky=tk.W, pady=(10, 2), padx=5
            )
            row += 1

            for action_id, keybind in actions.items():
                display_name = action_id.replace("action_", "").replace("_", " ").capitalize()
                ttk.Label(parent, text=f"  {display_name}:").grid(row=row, column=0, sticky=tk.W, pady=2, padx=5)

                var = tk.StringVar(value=keybind)
                entry = ttk.Entry(parent, textvariable=var, width=15)
                entry.grid(row=row, column=1, sticky=tk.W, pady=2, padx=5)

                self.shortcut_vars[(scope, action_id)] = var
                row += 1

        ttk.Separator(parent, orient='horizontal').grid(row=row, column=0, columnspan=2, sticky='ew', pady=5)
        row += 1

        ttk.Label(parent, text="Note: Use pynput syntax (e.g. <ctrl>+p, <alt>+h)", font=("Arial", 8, "italic")).grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=10, padx=5)

    def _build_params_tab(self, parent):
        from lwck.bot.actions import AVAILABLE_ACTIONS
        from lwck.bot.modes import AVAILABLE_MODES
        
        row = 0
        
        # --- Inactivity Timeout ---
        ttk.Label(parent, text="Inactivity Timeout (s):").grid(row=row, column=0, sticky=tk.W, pady=(10, 0), padx=10)
        self.inactivity_var = tk.StringVar(value=str(settings.get_parameter("inactivity_timeout") or 5.0))
        entry_timeout = ttk.Entry(parent, textvariable=self.inactivity_var, width=10)
        entry_timeout.grid(row=row, column=1, sticky=tk.W, pady=(10, 0), padx=10)
        
        row += 1
        
        # --- Language Selection ---
        ttk.Label(parent, text="Language:").grid(row=row, column=0, sticky=tk.W, pady=(10, 0), padx=10)
        self.lang_var = tk.StringVar(value=settings.get_parameter("language") or "en")
        languages = ["en", "fr", "de", "es", "it"]
        dropdown_lang = ttk.OptionMenu(parent, self.lang_var, self.lang_var.get(), *languages)
        dropdown_lang.grid(row=row, column=1, sticky=tk.W, pady=(10, 0), padx=10)
        
        row += 1
        
        # --- Mode Selection ---
        ttk.Label(parent, text="Selected Mode:").grid(row=row, column=0, sticky=tk.W, pady=(10, 0), padx=10)
        self.mode_var = tk.StringVar(value=settings.get_parameter("current_mode"))
        mode_names = {mode.display_name: mode.id for mode in AVAILABLE_MODES}
        mode_ids = {mode.id: mode.display_name for mode in AVAILABLE_MODES}
        
        # Display name logic
        display_val = tk.StringVar(value=mode_ids.get(self.mode_var.get(), "Unknown"))
        
        def on_mode_change(*args):
            self.mode_var.set(mode_names.get(display_val.get(), ""))
            
        display_val.trace_add("write", on_mode_change)
        
        dropdown = ttk.OptionMenu(parent, display_val, display_val.get(), *list(mode_names.keys()))
        dropdown.grid(row=row, column=1, sticky=tk.W, pady=(10, 0), padx=10)
        
        def play_mode():
            if self.engine:
                self.engine.play_mode(self.mode_var.get())
            else:
                print("[GUI] Engine not available to play mode.")

        play_btn = ttk.Button(parent, text="Play", command=play_mode)
        play_btn.grid(row=row, column=2, sticky=tk.W, pady=(10, 0), padx=10)
        
        row += 1
        ttk.Separator(parent, orient='horizontal').grid(row=row, column=0, columnspan=2, sticky='ew', pady=10)
        row += 1

        # --- Actions Selection ---
        ttk.Label(parent, text="Actions:").grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=5, padx=10)
        row += 1
        
        self.action_vars = {}
        for action in AVAILABLE_ACTIONS:
            key = f"{action.id}_enabled"
            var = tk.BooleanVar(value=settings.get_parameter(key))
            self.action_vars[key] = var
            
            action_frame = ttk.Frame(parent)
            action_frame.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=2, padx=20)
            
            cb = ttk.Checkbutton(action_frame, text=f"Enable {action.display_name}", variable=var)
            cb.pack(side=tk.LEFT)
            
            def make_play_action_cmd(act_id=action.id):
                def _cmd():
                    if self.engine:
                        self.engine.play_action(act_id)
                    else:
                        print(f"[GUI] Engine not available to play action '{act_id}'.")
                return _cmd
            
            play_btn = ttk.Button(action_frame, text="Play", command=make_play_action_cmd(action.id), width=6)
            play_btn.pack(side=tk.LEFT, padx=15)
            
            row += 1

    def _on_close(self):
        # Save shortcuts (scoped)
        for (scope, action_id), var in self.shortcut_vars.items():
            settings.set_shortcut(action_id, var.get(), scope=scope)
            
        # Save current mode, language, and inactivity timeout
        settings.set_parameter("current_mode", self.mode_var.get())
        settings.set_parameter("language", self.lang_var.get())
        try:
            settings.set_parameter("inactivity_timeout", float(self.inactivity_var.get()))
        except ValueError:
            pass
            
        # Save action parameters
        for key, var in self.action_vars.items():
            settings.set_parameter(key, var.get())

        # Save mode & action schedules
        if hasattr(self, "_save_current_item_schedule"):
            self._save_current_item_schedule()
            for mode_id, sched_dict in getattr(self, "mode_schedules_data", {}).items():
                settings.set_mode_schedule(mode_id, sched_dict)
            for action_id, sched_dict in getattr(self, "action_schedules_data", {}).items():
                settings.set_action_schedule(action_id, sched_dict)
        
        self.root.destroy()
        if self.on_close_callback:
            self.on_close_callback()

def open_settings(engine=None, on_close=None):
    app = SettingsWindow(engine=engine, on_close_callback=on_close)
    app.root.mainloop()

if __name__ == "__main__":
    open_settings()
