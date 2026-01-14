import cv2
import pyautogui
import threading
import time

def auto_focus():
    time.sleep(1)
    pyautogui.click(pyautogui.size().width // 2, pyautogui.size().height // 2)

cap = cv2.VideoCapture(0)
cv2.namedWindow("🔍 Webcam Test", cv2.WINDOW_NORMAL)
cv2.resizeWindow("🔍 Webcam Test", 1280, 720)
cv2.setWindowProperty("🔍 Webcam Test", cv2.WND_PROP_TOPMOST, 1)

threading.Thread(target=auto_focus, daemon=True).start()

while True:
    ret, frame = cap.read()
    cv2.putText(frame, "Press Q to quit", (30, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)
    cv2.imshow("🔍 Webcam Test", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
