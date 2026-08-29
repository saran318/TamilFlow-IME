"""
build_exe.py — Programmatic packaging script for Tamil Transliterator.
Generates a custom .ico, runs PyInstaller, and configures shortcuts.
"""

import os
import sys
import subprocess
from PIL import Image, ImageDraw, ImageFont

def generate_ico():
    """Create a high-quality application icon (.ico) in memory and save it."""
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # Premium Green Squircle background
    draw.rounded_rectangle(
        [4, 4, size - 5, size - 5],
        radius=56,
        fill="#2ecc71"
    )
    
    # Try to load a suitable font with Tamil support on Windows
    font = None
    font_candidates = ["msyh.ttc", "latha.ttf", "nirmala.ttf", "arial.ttf"]
    for font_name in font_candidates:
        try:
            # Pillow looks in C:\Windows\Fonts automatically
            font = ImageFont.truetype(font_name, 160)
            break
        except OSError:
            continue
            
    if font is None:
        font = ImageFont.load_default()
        
    # Draw centered Tamil letter "த"
    text = "த"
    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (size - text_w) // 2 - bbox[0]
        y = (size - text_h) // 2 - bbox[1]
    except AttributeError:
        # Fallback for older Pillow versions
        text_w, text_h = draw.textsize(text, font=font)
        x = (size - text_w) // 2
        y = (size - text_h) // 2

    draw.text((x, y), text, fill="white", font=font)
    
    # Save as .ico
    os.makedirs("assets", exist_ok=True)
    ico_path = os.path.join("assets", "transliterator.ico")
    image.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    )
    print(f"[Icon] Created premium app icon at: {ico_path}")
    return ico_path

def compile_exe(ico_path):
    """Run PyInstaller to compile main.py into a single, clean executable."""
    print("[Build] Compiling main.py with PyInstaller...", flush=True)
    
    # Locate python executable in the virtual environment
    python_bin = os.path.join(".venv", "Scripts", "python.exe")
    if not os.path.exists(python_bin):
        python_bin = sys.executable  # Fallback
        
    cmd = [
        python_bin,
        "-m",
        "PyInstaller",
        "--clean",
        "--noconsole",
        "--onefile",
        f"--icon={ico_path}",
        "--add-data=assets;assets",
        "--add-data=languages;languages",
        "--hidden-import=spylls",
        "--hidden-import=spylls.hunspell",
        "--hidden-import=custom_key_mapping_manager",
        "--hidden-import=custom_key_mapping_ui",
        "--name=Tamil Transliterator",
        "main.py"
    ]
    
    result = subprocess.run(cmd, shell=False)
    if result.returncode == 0:
        print("[Build] Executable created successfully in the 'dist' folder!", flush=True)
    else:
        print(f"[Build] PyInstaller failed with exit code: {result.returncode}", flush=True)
        sys.exit(result.returncode)

def update_shortcut():
    """Update Desktop shortcut to point to the newly compiled standalone executable."""
    try:
        import winshell
        from win32com.client import Dispatch
        
        desktop = winshell.desktop()
        shortcut_path = os.path.join(desktop, "Tamil Transliterator.lnk")
        exe_path = os.path.abspath(os.path.join("dist", "Tamil Transliterator.exe"))
        working_dir = os.path.abspath(".")
        
        if not os.path.exists(exe_path):
            print(f"[Shortcut] Warning: Compiled executable not found at {exe_path}", flush=True)
            return

        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.Targetpath = exe_path
        shortcut.Arguments = ""
        shortcut.WorkingDirectory = working_dir
        shortcut.Description = "Tamil Transliterator (Tanglish-to-Tamil IME)"
        shortcut.IconLocation = exe_path  # Extract icon from compiled exe
        shortcut.save()
        print(f"[Shortcut] Updated Desktop shortcut to point directly to: {exe_path}")
    except Exception as e:
        print(f"[Shortcut] Failed to update shortcut: {e}", flush=True)

if __name__ == "__main__":
    ico = generate_ico()
    compile_exe(ico)
    update_shortcut()
