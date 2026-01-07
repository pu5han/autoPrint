# -*- coding: utf-8 -*-
"""
AutoPrint Utility with Tray Notifications and Crash Feedback
"""

import getpass
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from PIL import Image
from pystray import Icon, MenuItem, Menu

# =================== CONFIGURATION ===================

SEARCH_STRING = "putz"
FOLDER_NAME = "print_report"
PROCESSED_FOLDER_NAME = "site_report"
SUMATRA_RELATIVE_PATH = "AppData\\Local\\SumatraPDF\\SumatraPDF.exe"
ICON_PATH = r"C:\Program Files (x86)\Armatrics Applications\AutoPrint\icon_print.ico"
CHECK_INTERVAL = 15  # seconds

# =================== UTILITIES ===================

def get_user_paths():
    user = getpass.getuser()
    base_path = Path(f"C:/Users/{user}/Desktop")
    monitor_path = base_path / FOLDER_NAME
    processed_path = base_path / PROCESSED_FOLDER_NAME
    sumatra_path = Path(f"C:/Users/{user}/{SUMATRA_RELATIVE_PATH}")
    return monitor_path, processed_path, sumatra_path

def create_image():
    return Image.open(ICON_PATH)

def on_quit(icon, item):
    print("👋 Exiting AutoPrint...")
    icon.stop()
    sys.exit()

def create_menu():
    return Menu(MenuItem('Quit', on_quit))

def restart_script(error_message=None):
    """Show a popup and restart the script."""
    tray_icon = Icon("AutoPrint", create_image())
    tray_icon.visible = True
    if error_message:
        tray_icon.notify(f"App crashed:\n{error_message}", "AutoPrint ❌ Error")
        print(f"❌ Fatal error: {error_message}")
    time.sleep(4)  # Let user read the popup
    tray_icon.stop()

    # Restart app
    python = sys.executable
    os.execl(python, python, *sys.argv)

# =================== CORE MONITORING ===================

def print_monitoring(icon):
    try:
        monitor_path, processed_path, sumatra_path = get_user_paths()
        monitor_path.mkdir(parents=True, exist_ok=True)
        processed_path.mkdir(parents=True, exist_ok=True)

        while True:
            try:
                files = [f for f in monitor_path.iterdir() if f.is_file()]
                if not files:
                    msg = "📁 Folder is empty."
                    print(msg)
                    icon.notify(msg, "AutoPrint")
                else:
                    any_printed = False
                    for file in files:
                        if SEARCH_STRING in file.name.lower():
                            print(f"🖨️ Printing: {file.name}")
                            subprocess.run([str(sumatra_path), "-print-to-default", str(file)], check=True)
                            shutil.move(str(file), processed_path / file.name)
                            msg = f"✅ Printed & moved: {file.name}"
                            print(msg)
                            icon.notify(msg, "AutoPrint")
                            any_printed = True
                        else:
                            print(f"⏭️ Skipped: {file.name}")
                    if not any_printed:
                        icon.notify("⚠️ No matching files found to print.", "AutoPrint")
            except Exception as e:
                icon.notify(f"⚠️ Runtime Error: {e}", "AutoPrint")
                print(f"⚠️ Runtime error during monitoring: {e}")

            time.sleep(CHECK_INTERVAL)

    except Exception as fatal:
        restart_script(str(fatal))

# =================== MAIN ===================

def main():
    icon = Icon("AutoPrint", create_image(), menu=create_menu())

    def start_monitoring():
        try:
            print_monitoring(icon)
        except Exception as e:
            icon.notify(f"❌ Fatal Error: {e}", "AutoPrint")
            restart_script(str(e))

    monitor_thread = threading.Thread(target=start_monitoring, daemon=True)
    monitor_thread.start()

    icon.run()

if __name__ == "__main__":
    main()
