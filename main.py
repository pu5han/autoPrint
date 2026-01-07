# -*- coding: utf-8 -*-
"""
Created on Fri Apr 11 18:10:06 2025

@author: Pushan
"""
import getpass
import os
from pathlib import Path
import shutil
import time
from pystray import Icon, MenuItem, Menu
from PIL import Image, ImageDraw
import threading
import subprocess
import sys

flag = 0


# Function to create a simple tray icon image
def create_image():
    # Simple blue icon for the tray (you can replace this with your own icon)
    # image = Image.open("icon_print.ico")
    image = Image.open("C:\\Program Files (x86)\\Armatrics Applications\\AutoPrint\\icon_print.ico")
    return image


# Function to handle the quit action for the tray icon
def on_quit(icon, item):
    icon.stop()


# Tray menu that shows the "Quit" option
def create_menu():
    return Menu(MenuItem('Quit', on_quit))


# Function to run the tray application
def run_tray_app():
    icon = Icon("AutoPrint", create_image(), menu=create_menu())
    icon.run()


# Folder monitoring and printing function
def print_monitoring():
    current_user = getpass.getuser()
    folder_path_str = "C:\\Users\\" + current_user + "\\Desktop\\print_report"
    folder_path = Path(folder_path_str)
    # CHANGE FOLDER AND OR FILE NAMES OR FINAL
    destination = Path(r"C:\\Users\\" + current_user + "\\Desktop\\site_report")
    # get path for sumatra pdf in local PC
    sumatra_path = "C:\\Users\\" + current_user + "\\AppData\\Local\\SumatraPDF\\SumatraPDF.exe"
    global flag
    while True:
        try:
            # Create the folder if it doesn't exist
            if not os.path.exists(folder_path):
                os.mkdir(folder_path)
            if not os.path.exists(destination):
                os.mkdir(destination)
            if any(os.listdir(folder_path)):  # Check if the folder is not empty
                files = [f.name for f in folder_path.iterdir() if f.is_file()]
                # Create the file path
                file_path_str = os.path.join(folder_path_str, files[0])
                cnt=0
                for i in files:
                    file_path_str = os.path.join(folder_path_str, files[cnt])
                    cnt += 1
                    search_string = "putz"
                    if search_string not in file_path_str:
                        search_flag = 0
                        continue
                    else:
                        search_flag = 1
                        break
                # condition check for correct file printing process
                if search_flag == 1:
                    #print('the matching putz file is ', file_path_str)
                    file_path = Path(file_path_str)
                    # print the file using powershell
                    result=subprocess.run([sumatra_path, "-print-to-default", file_path_str])
                    # Move the printed file to the processed folder
                    shutil.move(file_path, destination)
                    flag = 1
                    if result.returncode != 0:
                        #print("⚠️ External command failed. Exit code:", result.returncode)
                        flag = 0
                        errhandle()
                    else:
                        print("⚠️ External command passed. Exit code:", result.returncode)
                    #errhandle()
            else:
                print("The folder is empty")

        except Exception as e:
            flag = 0
            errhandle()
        time.sleep(30)  # Refresh interval


def restart_script():
    print("🔄 Restarting script due to error...")
    python = sys.executable
    os.execl(python, python, *sys.argv)


def errhandle():
    time.sleep(30)
    if flag==0:
        try:
            print_monitoring()
        except Exception as e:
            print(f"⚠️ Fatal setup error: {e}")
            restart_script()


# Main function to run the tray app and printing monitoring in parallel
def main():
    # Start the folder monitoring in a separate thread so it doesn't block the tray app
    print_thread = threading.Thread(target=print_monitoring, daemon=True)
    print_thread.start()

    # Run the tray app
    run_tray_app()


if __name__ == "__main__":
    main()
