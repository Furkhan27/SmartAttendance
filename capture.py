import cv2
import os
import time
import pyautogui
import csv
import sys
from threading import Thread

def auto_focus():
    time.sleep(1.2)
    w, h = pyautogui.size()
    pyautogui.click(w // 2, h // 2)

def capture_face(name, roll):
    # Create folder for this student in the students directory
    folder_name = f"{roll}_{name.replace(' ', '_').lower()}"
    student_folder = os.path.join("students", folder_name)
    os.makedirs(student_folder, exist_ok=True)

    cap = cv2.VideoCapture(0)
    Thread(target=auto_focus, daemon=True).start()

    window_name = "📸 Register New Student"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
    cv2.resizeWindow(window_name, 1280, 720)

    count = 0
    image_filenames = []
    while count < 3:
        ret, frame = cap.read()
        if not ret:
            continue

        display_frame = frame.copy()
        cv2.rectangle(display_frame, (10, 10), (780, 90), (0, 0, 0), -1)
        cv2.putText(display_frame, "Press SPACE to capture | Q to cancel", (20, 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(display_frame, f"Image {count + 1}/3", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 255, 100), 2)

        cv2.imshow(window_name, display_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 32:  # SPACE
            filename = f"{folder_name}_{count}.jpg"
            filepath = os.path.join(student_folder, filename)
            cv2.imwrite(filepath, frame)
            image_filenames.append(filename)
            print(f"✅ Saved: {filepath}")
            count += 1
            time.sleep(1)
        elif key == ord('q'):
            print("❌ Capture cancelled.")
            break

    cap.release()
    cv2.destroyAllWindows()

    # Save student info to CSV if not already present
    os.makedirs("students", exist_ok=True)
    csv_path = "students/students.csv"
    already_exists = False

    if os.path.exists(csv_path):
        with open(csv_path, "r") as f:
            for row in csv.reader(f):
                if row and row[0] == roll:
                    already_exists = True
                    break

    if not already_exists and image_filenames:
        image_path_for_csv = os.path.join(folder_name, image_filenames[0])
        with open(csv_path, "a", newline="") as f:
            csv.writer(f).writerow([roll, name, image_path_for_csv])
        print("📁 Student registered successfully.")
    else:
        print("⚠️ Student already exists. Skipping CSV append.")

# ✅ Run this script from Flask or terminal with args
if __name__ == "__main__":
    if len(sys.argv) >= 3:
        name = sys.argv[1]
        roll = sys.argv[2]
        capture_face(name, roll)
    else:
        print("❗Usage: python capture.py <name> <roll>")
