import os, time, platform, subprocess, webbrowser, threading, psutil, csv
from datetime import datetime
from attendance import run_attendance  # Import from attendance.py
from capture import capture_face  # Import clean capture function

def close_file_if_open(filepath):
    for proc in psutil.process_iter(['open_files']):
        for f in proc.info['open_files'] or []:
            if filepath in f.path:
                proc.terminate()

def launch_dashboard():
    print("🌐 Opening the Smart Attendance Dashboard in your browser...")
    if platform.system() == "Windows":
        subprocess.Popen(["python", "app.py"], creationflags=subprocess.CREATE_NO_WINDOW)
    else:
        subprocess.Popen(["python3", "app.py"])
    time.sleep(2)
    webbrowser.open("http://127.0.0.1:5000/")

def main_menu():
    while True:
        print("\n📋 Choose an option:\n1. Register Student\n2. Take Attendance\n3. Open Dashboard\n4. Exit")
        c = input("Choice (1-4): ").strip()
        if c == "1":
            capture_face()

        elif c == "2":
            run_attendance()
        elif c == "3":
            launch_dashboard()
        elif c == "4":
            print("👋 Exiting Smart Attendance System.")
            break
        else:
            print("❌ Invalid choice. Try again.")

if __name__ == "__main__":
    main_menu()
