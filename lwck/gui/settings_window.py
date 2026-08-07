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

        # Auto-pause engine while options/settings menu is open
        if self.engine:
            self._was_paused_on_open = self.engine.is_paused
            if not self.engine.is_paused:
                print("[GUI] Options menu opened: Auto-pausing bot...")
                self.engine.is_paused = True
        else:
            self._was_paused_on_open = True
        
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

        # Tab 4: Modes
        tab_modes = ttk.Frame(notebook)
        notebook.add(tab_modes, text="Modes")
        self._build_modes_tab(tab_modes)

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

    def _on_close(self):
        # Save shortcuts (scoped)
        for (scope, action_id), var in self.shortcut_vars.items():
            settings.set_shortcut(action_id, var.get(), scope=scope)
            
        # Save language and inactivity timeout
        settings.set_parameter("language", self.lang_var.get())
        try:
            settings.set_parameter("inactivity_timeout", float(self.inactivity_var.get()))
        except ValueError:
            pass
            
        # Save mode & action schedules
        if hasattr(self, "_save_current_item_schedule"):
            self._save_current_item_schedule()
            for mode_id, sched_dict in getattr(self, "mode_schedules_data", {}).items():
                settings.set_mode_schedule(mode_id, sched_dict)
            for action_id, sched_dict in getattr(self, "action_schedules_data", {}).items():
                settings.set_action_schedule(action_id, sched_dict)
        
        # Restore engine pause state if it was auto-paused when opening settings
        if hasattr(self, "_was_paused_on_open") and not self._was_paused_on_open and self.engine:
            print("[GUI] Options menu closed: Resuming bot...")
            self.engine.is_paused = False

        self.root.destroy()
        if self.on_close_callback:
            self.on_close_callback()

    def _build_modes_tab(self, parent):
        from lwck.bot.actions import AVAILABLE_ACTIONS
        from lwck.config.settings import load_custom_modes, save_custom_modes
        
        # Load existing custom modes from modes.yaml (or settings fallback)
        self.custom_modes = load_custom_modes() or settings.get_parameter("custom_modes") or []
        if not isinstance(self.custom_modes, list):
            self.custom_modes = []

        self.current_editing_index = None  # None means creating new
        
        # Top frame: Select existing custom mode or new
        top_frame = ttk.LabelFrame(parent, text="Manage Custom Modes")
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(top_frame, text="Select Mode:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        
        self.custom_mode_select_var = tk.StringVar(value="-- New Mode --")
        
        def get_mode_options():
            opts = ["-- New Mode --"]
            for m in self.custom_modes:
                opts.append(m.get("display_name", m.get("id")))
            return opts

        self.mode_dropdown = ttk.OptionMenu(top_frame, self.custom_mode_select_var, self.custom_mode_select_var.get(), *get_mode_options())
        self.mode_dropdown.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        # Editor frame
        editor_frame = ttk.LabelFrame(parent, text="Mode Sequence Builder")
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        ttk.Label(editor_frame, text="Mode Name:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.mode_name_var = tk.StringVar()
        entry_name = ttk.Entry(editor_frame, textvariable=self.mode_name_var, width=30)
        entry_name.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        # Actions Sequence Listbox
        ttk.Label(editor_frame, text="Actions Sequence:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.NW)
        
        seq_frame = ttk.Frame(editor_frame)
        seq_frame.grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky=tk.W)
        
        self.actions_listbox = tk.Listbox(seq_frame, height=7, width=35)
        self.actions_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(seq_frame, orient=tk.VERTICAL, command=self.actions_listbox.yview)
        self.actions_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.current_action_sequence = []  # list of action_ids

        def refresh_listbox():
            self.actions_listbox.delete(0, tk.END)
            action_dict = {a.id: a.display_name for a in AVAILABLE_ACTIONS}
            for idx, act_id in enumerate(self.current_action_sequence, 1):
                disp = action_dict.get(act_id, act_id)
                self.actions_listbox.insert(tk.END, f"{idx}. {disp}")

        # Controls frame: Add action to sequence
        add_frame = ttk.Frame(editor_frame)
        add_frame.grid(row=2, column=0, columnspan=3, padx=5, pady=5, sticky=tk.W)

        valid_actions = [a for a in AVAILABLE_ACTIONS if a.id != "none"]
        action_names = [a.display_name for a in valid_actions]
        action_id_map = {a.display_name: a.id for a in valid_actions}

        self.add_action_var = tk.StringVar(value=action_names[0] if action_names else "")
        if action_names:
            dropdown_add = ttk.OptionMenu(add_frame, self.add_action_var, self.add_action_var.get(), *action_names)
            dropdown_add.pack(side=tk.LEFT, padx=5)

        def add_action_to_seq():
            disp_name = self.add_action_var.get()
            act_id = action_id_map.get(disp_name)
            if act_id:
                self.current_action_sequence.append(act_id)
                refresh_listbox()

        btn_add = ttk.Button(add_frame, text="+ Add Action", command=add_action_to_seq)
        btn_add.pack(side=tk.LEFT, padx=5)

        def remove_action_from_seq():
            sel = self.actions_listbox.curselection()
            if sel:
                idx = sel[0]
                del self.current_action_sequence[idx]
                refresh_listbox()

        btn_remove = ttk.Button(add_frame, text="- Remove Selected", command=remove_action_from_seq)
        btn_remove.pack(side=tk.LEFT, padx=5)

        def move_up():
            sel = self.actions_listbox.curselection()
            if sel and sel[0] > 0:
                idx = sel[0]
                self.current_action_sequence[idx], self.current_action_sequence[idx-1] = (
                    self.current_action_sequence[idx-1], self.current_action_sequence[idx]
                )
                refresh_listbox()
                self.actions_listbox.select_set(idx - 1)

        def move_down():
            sel = self.actions_listbox.curselection()
            if sel and sel[0] < len(self.current_action_sequence) - 1:
                idx = sel[0]
                self.current_action_sequence[idx], self.current_action_sequence[idx+1] = (
                    self.current_action_sequence[idx+1], self.current_action_sequence[idx]
                )
                refresh_listbox()
                self.actions_listbox.select_set(idx + 1)

        btn_up = ttk.Button(add_frame, text="▲", width=3, command=move_up)
        btn_up.pack(side=tk.LEFT, padx=2)

        btn_down = ttk.Button(add_frame, text="▼", width=3, command=move_down)
        btn_down.pack(side=tk.LEFT, padx=2)

        # Bottom buttons: Save / Delete
        btn_bottom_frame = ttk.Frame(editor_frame)
        btn_bottom_frame.grid(row=3, column=0, columnspan=3, padx=5, pady=10, sticky=tk.W)

        def load_selected_mode(*args):
            selected_name = self.custom_mode_select_var.get()
            if selected_name == "-- New Mode --":
                self.current_editing_index = None
                self.mode_name_var.set("")
                self.current_action_sequence = []
            else:
                for idx, m in enumerate(self.custom_modes):
                    if m.get("display_name") == selected_name:
                        self.current_editing_index = idx
                        self.mode_name_var.set(m.get("display_name", ""))
                        self.current_action_sequence = list(m.get("actions", []))
                        break
            refresh_listbox()

        self.custom_mode_select_var.trace_add("write", load_selected_mode)

        def save_mode():
            name = self.mode_name_var.get().strip()
            if not name:
                return
            mode_id = f"custom_{name.lower().replace(' ', '_')}"
            mode_data = {
                "id": mode_id,
                "display_name": name,
                "actions": list(self.current_action_sequence)
            }
            if self.current_editing_index is not None:
                self.custom_modes[self.current_editing_index] = mode_data
            else:
                self.custom_modes.append(mode_data)

            save_custom_modes(self.custom_modes)
            settings.set_parameter("custom_modes", self.custom_modes)
            
            # Refresh mode dropdown
            menu = self.mode_dropdown["menu"]
            menu.delete(0, "end")
            opts = get_mode_options()
            for opt in opts:
                menu.add_command(label=opt, command=tk._setit(self.custom_mode_select_var, opt))
                
            self.custom_mode_select_var.set(name)
            print(f"[GUI] Saved custom mode '{name}' to modes.yaml with {len(self.current_action_sequence)} action(s).")

        def delete_mode():
            if self.current_editing_index is not None:
                m = self.custom_modes.pop(self.current_editing_index)
                save_custom_modes(self.custom_modes)
                settings.set_parameter("custom_modes", self.custom_modes)
                
                # Refresh mode dropdown
                menu = self.mode_dropdown["menu"]
                menu.delete(0, "end")
                opts = get_mode_options()
                for opt in opts:
                    menu.add_command(label=opt, command=tk._setit(self.custom_mode_select_var, opt))
                    
                self.custom_mode_select_var.set("-- New Mode --")
                print(f"[GUI] Deleted custom mode '{m.get('display_name')}'.")

        btn_save = ttk.Button(btn_bottom_frame, text="Save Mode", command=save_mode)
        btn_save.pack(side=tk.LEFT, padx=5)

        btn_del = ttk.Button(btn_bottom_frame, text="Delete Mode", command=delete_mode)
        btn_del.pack(side=tk.LEFT, padx=5)

def open_settings(engine=None, on_close=None):
    app = SettingsWindow(engine=engine, on_close_callback=on_close)
    app.root.mainloop()

if __name__ == "__main__":
    open_settings()
