# TamilFlow IME

TamilFlow IME is a Windows-based transliteration utility for typing English/Tanglish and converting it into Tamil and Hindi in real time.

## Features
- System-wide keyboard hook for live transliteration
- Tamil and Hindi language support
- Custom key mapping overrides
- Smart candidate ranking and word validation
- Tray-based desktop control and settings UI
- Startup integration for Windows

## Tech Stack
- Python
- PyQt6
- keyboard
- Hunspell dictionary support
- Windows registry integration for startup configuration

## Run locally

```bash
python main.py
```

## Project structure
- `main.py` – app entry point
- `keyboard_hook.py` – global keyboard input and transliteration logic
- `settings_ui.py` – configuration interface
- `tray_app.py` – system tray controls
- `languages/` – Tamil and Hindi transliteration tables and rules
- `assets/` – dictionary and mapping assets

## Notes
This project is a desktop transliteration tool inspired by Azhagi-style Tamil typing workflows.
