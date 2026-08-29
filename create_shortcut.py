"""
create_shortcut.py — Utility to create a Windows Desktop shortcut for the Tamil Transliterator.
"""

import os
import sys
import winshell
from win32com.client import Dispatch

def main():
    try:
        desktop = winshell.desktop()
        shortcut_path = os.path.join(desktop, "Tamil Transliterator.lnk")
        
        # Determine paths
        # Use pythonw.exe to run without spawning a console window
        pythonw_path = sys.executable.replace("python.exe", "pythonw.exe")
        working_dir = r"c:\Users\saran\OneDrive\Desktop\azhagi"
        script_path = os.path.join(working_dir, "main.py")
        
        # Create shortcut
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.Targetpath = pythonw_path
        shortcut.Arguments = f'"{script_path}"'
        shortcut.WorkingDirectory = working_dir
        shortcut.Description = "Tamil Transliterator (Tanglish-to-Tamil IME)"
        shortcut.save()
        
        print(f"[Shortcut] Created successfully on Desktop: {shortcut_path}")
    except Exception as e:
        print(f"[Shortcut] Failed to create shortcut: {e}")

if __name__ == "__main__":
    main()
