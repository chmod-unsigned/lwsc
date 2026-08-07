import time
from lwck import GameEngine

GAME_NAME = "Last War" # Replace with your window name for testing (e.g. "Terminal")

def main():
    print(f"--- LWSC Local Engine ---")
    print(f"Looking for window: '{GAME_NAME}'")
    
    engine = GameEngine(GAME_NAME)
    
    # 1. Check if window exists
    coords = engine.get_coordinates()
    if not coords:
        print(f"[KO] Could not find window '{GAME_NAME}'. Please launch it first.")
        return
        
    print(f"[OK] Window found! Current absolute coordinates: {coords}")
    
    # 2. Focus the window
    print("Focusing window...")
    engine.focus()
    time.sleep(1)
    
    # 3. Detect main state at startup
    state = engine.detect_state()
    print(f"[OK] Main state detected at startup: {engine.current_main_state.name} (Current state: {state.name})")

    # Wait for the background thread to finish the queued tasks
    engine.wait_actions()
    # 4. Start the Shortcut Manager
    from lwck.io.shortcuts import ShortcutManager
    print("Starting shortcut manager. Press <ctrl>+<alt>+s to open settings.")
    shortcut_mgr = ShortcutManager(engine)
    
    try:
        from lwck import TemplateDetector
        from lwck.config.settings import settings
        from lwck.bot.modes import AVAILABLE_MODES
        from lwck.bot.actions import AVAILABLE_ACTIONS
        detector = TemplateDetector()
        
        # Keep the main script running and execute active mode + actions
        print("Bot is running in background. Press Ctrl+C in terminal to exit.")
        bot_is_running = False
        
        while True:
            if engine.is_paused:
                time.sleep(1)
                continue
                
            # Only process if game window is focused
            if engine.wm.is_focused():
                coords = engine.get_coordinates()
                if not coords:
                    time.sleep(0.5)
                    continue
                    
                # Capture screen once per cycle
                screen = engine.screenshot._os_screenshot.capture(coords)
                if screen is not None:
                    # Continuously detect and update main & sub state
                    engine.detect_state(screen)

                    # Check inactivity timeout
                    inactivity_timeout = float(settings.get_parameter("inactivity_timeout") or 5.0)
                    time_since_activity = time.time() - engine.input.last_activity_time
                    
                    if time_since_activity < inactivity_timeout:
                        if bot_is_running:
                            print(f"\n[System] Human activity detected! Bot is yielding control. Waiting for {inactivity_timeout}s of inactivity...")
                            bot_is_running = False
                        # Human is active, skip bot execution
                        time.sleep(0.5)
                        continue
                        
                    if not bot_is_running:
                        print(f"\n[System] {inactivity_timeout}s of inactivity reached. Bot is taking over!")
                        bot_is_running = True
                        
                    engine.input.lock()
                    try:
                        # Execute Enabled Background Actions
                        for action in AVAILABLE_ACTIONS:
                            if settings.get_parameter(f"{action.id}_enabled") and action.is_scheduled_now():
                                action.execute(engine, screen, coords, detector)
                                
                                # If human tried to move mouse during the action, abort remaining actions
                                if time.time() - engine.input.last_activity_time < inactivity_timeout:
                                    print(f"\n[!] Human activity detected during {action.display_name}. Aborting remaining actions.")
                                    break
                    finally:
                        engine.input.unlock()
                            
            time.sleep(0.5) # check every 0.5 seconds
    except KeyboardInterrupt:
        print("Shutting down...")
    finally:
        shortcut_mgr.stop()
        engine.shutdown()

if __name__ == '__main__':
    main()
