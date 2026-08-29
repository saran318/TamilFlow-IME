"""
config_manager.py — Configuration management and Windows startup registry integration.
"""

import os
import sys
import json
import winreg

CONFIG_FILE_NAME = "config.json"
CUSTOM_MAPPINGS_FILE_NAME = "custom_mappings.json"

DEFAULT_CONFIG = {
    "enabled": True,
    "toggle_key": "F8",
    "language": "Tamil",
    "start_with_windows": True,
    "suggestions_enabled": True,
    "smart_typing": True
}

def get_file_path(filename: str) -> str:
    """Resolve file path to Local AppData if packaged as an executable, or local dir in development."""
    if getattr(sys, 'frozen', False):
        app_data = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "TamilTransliterator")
        try:
            os.makedirs(app_data, exist_ok=True)
            return os.path.join(app_data, filename)
        except Exception:
            return filename
    return filename

def load_config() -> dict:
    """Load configuration from config.json. Returns default config if file is missing or corrupt."""
    config_path = get_file_path(CONFIG_FILE_NAME)
    if not os.path.exists(config_path):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
            # Ensure all default keys exist
            for k, v in DEFAULT_CONFIG.items():
                if k not in config:
                    config[k] = v
            return config
    except Exception as e:
        print(f"[Config] Error loading config: {e}. Resetting to defaults.", flush=True)
        return DEFAULT_CONFIG.copy()

def save_config(config: dict):
    """Save configuration dictionary to config.json."""
    config_path = get_file_path(CONFIG_FILE_NAME)
    try:
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4)
    except Exception as e:
        print(f"[Config] Error saving config: {e}", flush=True)

def load_custom_mappings() -> dict:
    """Load custom mappings from custom_mappings.json."""
    mappings_path = get_file_path(CUSTOM_MAPPINGS_FILE_NAME)
    if not os.path.exists(mappings_path):
        return {}
    try:
        with open(mappings_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[Config] Error loading custom mappings: {e}", flush=True)
        return {}

def save_custom_mappings(mappings: dict):
    """Save custom mappings dictionary to custom_mappings.json."""
    mappings_path = get_file_path(CUSTOM_MAPPINGS_FILE_NAME)
    try:
        with open(mappings_path, "w", encoding="utf-8") as f:
            json.dump(mappings, f, indent=4)
    except Exception as e:
        print(f"[Config] Error saving custom mappings: {e}", flush=True)

def set_startup(enabled: bool) -> bool:
    """Register or deregister the app in Windows Startup registry."""
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "TamilTransliterator"
    
    # Resolve the correct executable path
    if getattr(sys, 'frozen', False):
        # Packaged PyInstaller executable
        exe_path = sys.executable
    else:
        # Running via python script
        # Use pythonw.exe to prevent cmd window from opening on startup
        python_exe = sys.executable.replace("python.exe", "pythonw.exe")
        script_path = os.path.abspath(sys.argv[0])
        exe_path = f'"{python_exe}" "{script_path}"'
        
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        # Clean up old registry key if present
        try:
            winreg.DeleteValue(key, "AzhagiTamilIME")
        except FileNotFoundError:
            pass
            
        if enabled:
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
            print(f"[Config] Registered in startup: {exe_path}", flush=True)
        else:
            try:
                winreg.DeleteValue(key, app_name)
                print("[Config] Removed from startup registry.", flush=True)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"[Config] Failed to set startup registry key: {e}", flush=True)
        return False
