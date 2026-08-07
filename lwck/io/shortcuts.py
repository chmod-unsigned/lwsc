import threading
from pynput import keyboard
from lwck.config.settings import settings
from lwck.bot.workflow.state import GameState, GameStateDetector


class ShortcutManager:
    def __init__(self, engine=None):
        self.engine = engine
        self.listener = None
        self._is_settings_open = False
        self._was_paused_by_settings = False
        self._state_detector = GameStateDetector()

        # Handler registries
        self._global_handlers = {}   # {action_id: handler}
        self._state_handlers = {}    # {scope_name: {action_id: handler}}

        # Register built-in handlers
        self._register_builtin_handlers()
        self._reload_hotkeys()

    # --- Handler Registration ---

    def register_handler(self, action_id: str, handler, state: str | None = None):
        """
        Register a handler for an action.
        - state=None → global handler (fallback)
        - state="search" → only when GameState.SEARCH is active
        """
        if state is None:
            self._global_handlers[action_id] = handler
        else:
            if state not in self._state_handlers:
                self._state_handlers[state] = {}
            self._state_handlers[state][action_id] = handler

    def _register_builtin_handlers(self):
        """Register all built-in global and state-specific handlers."""
        # Global handlers
        self.register_handler("action_settings", self._open_settings_gui)
        self.register_handler("action_pause", self._on_pause_action)
        self.register_handler("action_help", self._on_help_action)
        self.register_handler("action_search", self._on_search_action)

        # Search state handlers
        self.register_handler("action_special", self._on_search_special, state="search")

    # --- Core Dispatch ---

    def _is_game_focused(self) -> bool:
        if not self.engine:
            return False
        return self.engine.wm.is_focused()

    def _get_current_state(self) -> GameState:
        """Detects the current game state from a fresh screenshot."""
        if not self.engine:
            return GameState.UNKNOWN
        screen = self.engine.get_screenshot()
        if screen is None:
            return GameState.UNKNOWN
        return self._state_detector.detect(screen, self.engine.detector)

    def _make_dispatch(self, mappings: list[tuple[str, str]]):
        """
        Creates a dispatch function for a key combo that may map to
        multiple (scope, action_id) pairs across global and state scopes.
        """
        # Separate global from state-specific mappings
        global_action = None
        state_actions = {}  # {scope_name: action_id}

        for scope, action_id in mappings:
            if scope == "global":
                global_action = action_id
            else:
                state_actions[scope] = action_id

        def dispatch():
            if not self._is_game_focused():
                return

            # If there are state-specific mappings, detect current state
            if state_actions:
                state = self._get_current_state()
                scope_name = state.name.lower()
                if scope_name in state_actions:
                    action_id = state_actions[scope_name]
                    handler = self._state_handlers.get(scope_name, {}).get(action_id)
                    if handler:
                        print(f"[Shortcuts] Dispatching '{action_id}' → {scope_name} handler")
                        handler()
                        return

            # Fall back to global handler
            if global_action and global_action in self._global_handlers:
                self._global_handlers[global_action]()

        return dispatch

    # --- Global Handlers ---

    def _open_settings_gui(self):
        if self._is_settings_open:
            return

        self._is_settings_open = True
        print("[Shortcuts] Opening settings window...")

        from lwck.gui.settings_window import open_settings

        if self.engine and not self.engine.is_paused:
            print("[Shortcuts] Auto-pausing bot while settings are open...")
            self.engine.is_paused = True
            self._was_paused_by_settings = True
        else:
            self._was_paused_by_settings = False

        def on_close():
            self._is_settings_open = False
            self._reload_hotkeys()
            print("[Shortcuts] Settings saved and shortcuts reloaded.")
            if self._was_paused_by_settings and self.engine:
                print("[Shortcuts] Resuming bot after settings closed...")
                self.engine.is_paused = False

        gui_thread = threading.Thread(target=open_settings, args=(self.engine, on_close,), daemon=True)
        gui_thread.start()

    def _on_pause_action(self):
        if self.engine:
            is_paused = self.engine.toggle_pause()
            state = "PAUSED" if is_paused else "RESUMED"
            print(f"[Shortcuts] Bot is now {state}!")

    def _on_help_action(self):
        is_enabled = settings.get_parameter("help_enabled")
        new_state = not is_enabled
        settings.set_parameter("help_enabled", new_state)
        print(f"[Shortcuts] Help action toggled. Now: {'Enabled' if new_state else 'Disabled'}")

    def _on_search_action(self):
        """Global: navigate to the search screen."""
        if not self.engine:
            return
        coords = self.engine.get_coordinates()
        if not coords:
            print("[Shortcuts] Search: coordinates unavailable.")
            return
        screen = self.engine.get_screenshot()
        if screen is None:
            print("[Shortcuts] Search: failed to capture screen.")
            return
        from lwck.bot.actions.search import SearchAction
        SearchAction().execute(self.engine, screen, coords, self.engine.detector)

    # --- State-specific Handlers ---

    def _on_search_special(self):
        """In SEARCH state: navigate to the special sub-tab."""
        if not self.engine:
            return
        coords = self.engine.get_coordinates()
        if not coords:
            return
        screen = self.engine.get_screenshot()
        if screen is None:
            return
        from lwck.bot.workflow.search import SearchWorkflow
        SearchWorkflow().navigate_to_sub("special", self.engine, screen, coords, self.engine.detector)

    # --- Hotkey Management ---

    def _reload_hotkeys(self):
        """
        Builds the hotkey map from scoped shortcuts in settings.
        Collects all unique key combos, each mapped to a dispatch function
        that routes to the correct handler based on current GameState.
        """
        if self.listener is not None:
            self.listener.stop()

        all_shortcuts = settings.get_all_shortcuts()

        # Collect all (key_combo → [(scope, action_id)]) mappings
        combo_mappings: dict[str, list[tuple[str, str]]] = {}

        for scope, actions in all_shortcuts.items():
            if not isinstance(actions, dict):
                continue
            for action_id, key_combo in actions.items():
                if key_combo:
                    combo_mappings.setdefault(key_combo, []).append((scope, action_id))

        # Build hotkey map: one dispatch per unique key combo
        hotkey_map = {}
        for key_combo, mappings in combo_mappings.items():
            hotkey_map[key_combo] = self._make_dispatch(mappings)

        self.listener = keyboard.GlobalHotKeys(hotkey_map)
        self.listener.start()
        print(f"[Shortcuts] Listener active. Hotkeys registered: {list(hotkey_map.keys())}")

    def stop(self):
        if self.listener is not None:
            self.listener.stop()
