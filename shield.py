import time
from lwck import ScreenshotManager, TemplateDetector, WindowManager

INTERVAL_SECONDS = 60
GAME_NAME = "Last War"
SHIELD_ASSETS_DIRECTORY="./assets/lw/shield/"

wm = WindowManager(GAME_NAME)
sm = ScreenshotManager()
detector = TemplateDetector()

target_zone = None
current_shield_state = "init"

print("Shield bot starting...")
try:
    while True:
        print(f"Attempt to find {GAME_NAME}")
        if not wm.force_focus():
            print(f"[!!] Unable to focus {GAME_NAME}. Please launch {GAME_NAME} before.")
            exit(1)

        time.sleep(1.5)
        target_zone = wm.get_coordinates()
        print(f"[OK] {GAME_NAME} focused")
        print(f"{target_zone}")
        print(sm.capture_zone(target_zone, "screenshots/shield/debug"))
        if target_zone is None:
            raise ValueError("target_zone not defined")


        time.sleep(INTERVAL_SECONDS)

        """
        if target_zone is None:
            window_coords = wm.get_coordinates()
            if window_coords:
                print("ACTION REQUIRED: Draw a rectangle on the static overlay window, then press ENTER.")
                target_zone = sm.select_zone(window_coords)

                if target_zone:
                    print(f"[OK] Target zone locked: {target_zone}")
                else:
                    print("[!!] Selection cancelled or failed. Retrying next cycle.")
                    time.sleep(5)
                    continue
            else:
                print("[!!] Undefined window coordinates.")
                time.sleep(5)
                continue

        if target_zone:
            print(f"Capturing: {target_zone}")
            raw_matrix = sm._os_screenshot.capture(target_zone)

            if raw_matrix is not None:
                shield_off_detected = detector.match(raw_matrix, SHIELD_ASSETS_DIRECTORY + "on/z15.png",
                                                     threshold=0.82)
                shield_on_detected = detector.match(raw_matrix, SHIELD_ASSETS_DIRECTORY + "off/z15.png",
                                                    threshold=0.82)

                # --- STATE ENGINE & CHANGE DETECTION ---
                if shield_on_detected:
                    print("[STATUS] Shield is matching 'ON' template.")

                    # Detect transition: State was OFF (or UNKNOWN) and is now ON
                    if current_shield_state != "ON":
                        print("[CHANGE DETECTED] A shield has just been ACTIVATED!")

                        saved_path = sm.capture_zone(target_zone, event="shield_on")
                        if saved_path:
                            print(f"[OK] State change capture saved: {saved_path}")

                        current_shield_state = "ON"

                elif shield_off_detected:
                    print("[STATUS] Shield is matching 'OFF' template.")
                    if current_shield_state != "OFF":
                        print("[CHANGE DETECTED] The shield has been DROPPED / REMOVED!")
                        saved_path = sm.capture_zone(target_zone, event="shield_off")
                        if saved_path:
                            print(f"[OK] State change capture saved: {saved_path}")

                        current_shield_state = "OFF"
                else:
                    print("[STATUS] Shield status inconclusive (no template matched clearly).")

                saved_path = sm.capture_zone(target_zone)
                if saved_path:
                    print(f"[OK] State change capture saved: {saved_path}")

            else:
                print("[!!] Memory frame grab error.")

        print(f"Sleeping for {INTERVAL_SECONDS // 60} minutes... (^C to quit)")
        time.sleep(INTERVAL_SECONDS)
        """

except KeyboardInterrupt:
    print("Bot interrupted")