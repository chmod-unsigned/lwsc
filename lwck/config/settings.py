import os
import yaml

SETTINGS_FILE = "settings.yaml"

DEFAULT_SETTINGS = {
    "shortcuts": {
        "global": {
            "action_settings": "<ctrl>+<alt>+s",
            "action_pause": "<ctrl>+p",
            "action_help": "<ctrl>+h",
            "action_search": "<ctrl>+s",
        },
        "search": {
            "action_special": "<ctrl>+s",
        },
    },
    "parameters": {
        "current_mode": "none",
        "language": "en",
        "inactivity_timeout": 5.0,
        "morning_routine_enabled": True,
        "claim_main_shop_enabled": True
    },
    "mode_schedules": {},
    "action_schedules": {
        "morning_routine": {
            "enabled": True,
            "days": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"],
            "start_time": "04:01"
        }
    }
}

class SettingsManager:
    def __init__(self, filepath: str = SETTINGS_FILE):
        self.filepath = filepath
        self.settings = self._load()

    def _load(self) -> dict:
        if not os.path.exists(self.filepath):
            self._save(DEFAULT_SETTINGS)
            return DEFAULT_SETTINGS.copy()
            
        try:
            with open(self.filepath, 'r') as f:
                data = yaml.safe_load(f) or {}
                merged = data.copy()

                # --- Shortcuts: migrate flat format → scoped format ---
                if "shortcuts" not in merged:
                    merged["shortcuts"] = DEFAULT_SETTINGS["shortcuts"].copy()
                else:
                    shortcuts = merged["shortcuts"]
                    # Detect flat format: if no "global" key and values are strings (not dicts)
                    if "global" not in shortcuts and any(isinstance(v, str) for v in shortcuts.values()):
                        print("[Settings] Migrating flat shortcuts to scoped format...")
                        merged["shortcuts"] = {"global": shortcuts}

                    # Remove deprecated action_play if present
                    if "global" in merged["shortcuts"] and "action_play" in merged["shortcuts"]["global"]:
                        del merged["shortcuts"]["global"]["action_play"]

                    # Merge defaults for each scope
                    for scope, defaults in DEFAULT_SETTINGS["shortcuts"].items():
                        if scope not in merged["shortcuts"]:
                            merged["shortcuts"][scope] = defaults.copy()
                        else:
                            for k, v in defaults.items():
                                if k not in merged["shortcuts"][scope]:
                                    merged["shortcuts"][scope][k] = v

                # --- Parameters ---
                if "parameters" not in merged:
                    merged["parameters"] = DEFAULT_SETTINGS["parameters"].copy()
                else:
                    for k, v in DEFAULT_SETTINGS["parameters"].items():
                        if k not in merged["parameters"]:
                            merged["parameters"][k] = v

                if "mode_schedules" not in merged:
                    merged["mode_schedules"] = {}

                if "action_schedules" not in merged:
                    merged["action_schedules"] = {}

                return merged
        except Exception as e:
            print(f"[!] Error loading settings: {e}. Using defaults.")
            return DEFAULT_SETTINGS.copy()

    def _save(self, data: dict):
        try:
            with open(self.filepath, 'w') as f:
                yaml.dump(data, f, default_flow_style=False, sort_keys=False)
        except Exception as e:
            print(f"[!] Error saving settings: {e}")

    def get_shortcut(self, name: str, scope: str = "global") -> str:
        return self.settings["shortcuts"].get(scope, {}).get(name, "")

    def set_shortcut(self, name: str, value: str, scope: str = "global"):
        if scope not in self.settings["shortcuts"]:
            self.settings["shortcuts"][scope] = {}
        self.settings["shortcuts"][scope][name] = value
        self._save(self.settings)

    def get_all_shortcuts(self) -> dict:
        """Returns the full scoped shortcuts dict: {scope: {action_id: key_combo}}."""
        return self.settings["shortcuts"]

    def get_parameter(self, name: str):
        return self.settings["parameters"].get(name)

    def set_parameter(self, name: str, value):
        self.settings["parameters"][name] = value
        self._save(self.settings)

    def get_mode_schedule(self, mode_id: str) -> dict:
        return self.settings.get("mode_schedules", {}).get(mode_id, {})

    def set_mode_schedule(self, mode_id: str, schedule_dict: dict):
        if "mode_schedules" not in self.settings:
            self.settings["mode_schedules"] = {}
        self.settings["mode_schedules"][mode_id] = schedule_dict
        self._save(self.settings)

    def get_action_schedule(self, action_id: str) -> dict:
        return self.settings.get("action_schedules", {}).get(action_id, {})

    def set_action_schedule(self, action_id: str, schedule_dict: dict):
        if "action_schedules" not in self.settings:
            self.settings["action_schedules"] = {}
        self.settings["action_schedules"][action_id] = schedule_dict
        self._save(self.settings)

# Global singleton
settings = SettingsManager()
