import face_recognition
import cv2
import numpy as np
import os
import csv
import threading
import time
from datetime import datetime
import pyautogui
import simpleaudio as sa

def auto_focus_window():
    print("🔄 Auto-focusing webcam window...")
    time.sleep(1.5)
    screen_width, screen_height = pyautogui.size()
    pyautogui.click(screen_width // 2, screen_height // 2)
    print("✅ Focused!")

def play_beep():
    try:
        wave_obj = sa.WaveObject.from_wave_file("beep.wav")
        wave_obj.play()
    except Exception as e:
        print("Sound error:", e)

def run_attendance():
    video_capture = cv2.VideoCapture(0)

    known_face_encodings = []
    known_face_names = []
    known_face_rolls = []

    # ✅ Load student data from students/students.csv
    if os.path.exists("students/students.csv"):
        with open("students/students.csv") as student_file:
            reader = csv.reader(student_file)
            for roll, name, filename in reader:
                path = os.path.join("students", filename)
                if os.path.exists(path):
                    image = face_recognition.load_image_file(path)
                    encodings = face_recognition.face_encodings(image)
                    if encodings:
                        known_face_encodings.append(encodings[0])
                        known_face_names.append(name)
                        known_face_rolls.append(roll)

    students = list(zip(known_face_names, known_face_rolls))
    total_students = len(students)

    now = datetime.now()
    current_date = now.strftime("%d-%m-%Y")

    os.makedirs("attendance_data", exist_ok=True)
    csv_filename = f"attendance_data/{current_date}.csv"

    with open(csv_filename, "w", newline='') as f:
        lnwriter = csv.writer(f)
        lnwriter.writerow(["date", "name", "roll", "status", "time"])

        # Set up window
        window_name = "📸 Smart Attendance System"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, 1280, 720)
        cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)

        threading.Thread(target=auto_focus_window, daemon=True).start()

        while True:
            ret, frame = video_capture.read()
            if not ret:
                continue

            small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

            for face_encoding, face_location in zip(face_encodings, face_locations):
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                name = "Unknown"
                roll = ""

                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = known_face_names[best_match_index]
                        roll = known_face_rolls[best_match_index]

                if name != "Unknown" and (name, roll) in students:
                    students.remove((name, roll))
                    current_time = datetime.now().strftime("%I:%M %p")
                    lnwriter.writerow([current_date, name, roll, "Present", current_time])
                    print(f"📝 {name} ({roll}) marked present at {current_time}")
                    play_beep()

                top, right, bottom, left = [v * 2 for v in face_location]
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

                # Draw face rectangle
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                # Label background
                cv2.rectangle(frame, (left, bottom + 5), (right, bottom + 35), color, cv2.FILLED)
                # Label text
                cv2.putText(frame, f"{name} ({roll})" if name != "Unknown" else name, (left + 6, bottom + 28), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)

            # Draw tally box (semi-transparent)
            overlay = frame.copy()
            cv2.rectangle(overlay, (10, 10), (280, 90), (30, 30, 30), -1)
            alpha = 0.6
            frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

            # Tally text
            present_count = total_students - len(students)
            absent_count = len(students)
            cv2.putText(frame, f"✅ Present: {present_count}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (50, 255, 50), 2)
            cv2.putText(frame, f"❌ Absent: {absent_count}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 100, 255), 2)

            cv2.imshow(window_name, frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    video_capture.release()
    cv2.destroyAllWindows()
    print("✅ Attendance saved to:", csv_filename)

# ✅ Add this block to make it executable safely
if __name__ == "__main__":
    run_attendance()
