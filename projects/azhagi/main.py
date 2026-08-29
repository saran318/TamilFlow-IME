"""
main.py — Tamil Transliterator entry point.
Launches the PyQt6 tray application, settings UI, and global keyboard hook.

Usage:
    python main.py

Controls:
    Configured Hotkey (Default F12) → Toggle Tamil typing mode ON / OFF
    Ctrl+C in terminal             → Exit the application
"""

import sys
import os
import signal

# Redirect stdout and stderr to a log file in Local AppData when packaged.
if getattr(sys, 'frozen', False):
    app_data = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "TamilTransliterator")
    try:
        os.makedirs(app_data, exist_ok=True)
        # Using buffer=1 (line buffering) so messages write out immediately
        log_file = open(os.path.join(app_data, "app.log"), "a", encoding="utf-8", buffering=1)
        sys.stdout = log_file
        sys.stderr = log_file
    except Exception:
        pass

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
import keyboard_hook
from tray_app import TransliteratorTrayApp, StateBridge
from settings_ui import TransliteratorSettingsWindow

app = None
settings_window = None

def _clean_exit():
    """Stops keyboard hook and exits QApplication."""
    print("\n  [Transliterator] Shutting down cleanly...", flush=True)
    keyboard_hook.stop_hook()
    if app:
        app.quit()
    sys.exit(0)

def _handle_ctrl_c(sig, frame):
    _clean_exit()

if __name__ == '__main__':
    # Make sure stdout can handle Tamil Unicode (in case running from plain cmd)
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass  # Python < 3.7 fallback

    print("=" * 55)
    print("  Tamil Transliterator  —  Phase 4")
    print("  Based on Azhagi+ (www.azhagi.com)")
    print("=" * 55)

    # Handle Ctrl+C signals
    signal.signal(signal.SIGINT, _handle_ctrl_c)

    # Initialize Typing Memory SQLite database
    import typing_memory
    typing_memory.init_database()

    # Load custom key mappings (plugin layer — sits above the transliteration engines)
    import custom_key_mapping_manager
    custom_key_mapping_manager.load_mappings()

    # Initialize QApplication
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # Setup the State Bridge for thread-safe communication
    bridge = StateBridge()

    # Create the Tray App
    tray = TransliteratorTrayApp(bridge, exit_callback=_clean_exit)

    # Create the Settings Window (loads config inside)
    settings_window = TransliteratorSettingsWindow(bridge, tray_icon=tray)
    

    # Link Settings Window to Tray App
    tray.settings_window = settings_window
    
    # Show tray icon
    tray.show()

    # Show Settings UI on startup
    settings_window.show()

    # Initialize spell checker dictionary
    import spell_checker
    spell_checker.load_dictionary()

    # Inject WORD_OVERRIDES Tamil values into dictionary so ranker always considers them valid
    from languages.tamil.mapping import WORD_OVERRIDES
    override_tamil_words = list(WORD_OVERRIDES.values())
    spell_checker.add_words_to_dictionary(override_tamil_words)
    print(f"  [Init] Added {len(override_tamil_words)} override words to dictionary.", flush=True)

    # Connect the keyboard hook state transitions to the bridge
    keyboard_hook.register_state_callback(lambda active: bridge.state_changed.emit(active))

    # A short timer to allow Python's signal handler to process SIGINT/Ctrl+C
    timer = QTimer()
    timer.start(200)
    timer.timeout.connect(lambda: None)  # No-op, just lets interpreter run


    # Start the keyboard hook in a non-blocking way
    try:
        keyboard_hook.start_hook()
    except Exception as e:
        print(f"Error starting keyboard hook: {e}", flush=True)
        sys.exit(1)

    # Run PyQt event loop
    try:
        sys.exit(app.exec())
    except KeyboardInterrupt:
        _clean_exit()
