import cv2
import time

from hand_tracking import HandTracker
from mouse_control import MouseController
from gesture_control import GestureController
from system_control import SystemController

from settings import CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT


def draw_panel(frame, x1, y1, x2, y2):
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (25, 20, 40), -1)
    cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)


def draw_interface(frame, status, fps, paused):
    h, w = frame.shape[:2]

    draw_panel(frame, 0, 0, w, 85)

    cv2.putText(frame, "AIRTOUCH", (25, 42),
                cv2.FONT_HERSHEY_DUPLEX, 1.1, (255, 220, 80), 2)

    cv2.putText(frame, "AI HAND GESTURE CONTROL", (28, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (190, 190, 210), 1)

    cv2.circle(frame, (w - 150, 35), 7, (80, 255, 100), -1)

    cv2.putText(frame, "LIVE", (w - 132, 42),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (100, 255, 120), 2)

    draw_panel(frame, 20, 105, 320, 195)

    cv2.putText(frame, "SYSTEM STATUS", (40, 135),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 220), 1)

    color = (80, 180, 255) if paused else (100, 255, 150)

    cv2.putText(frame, status, (40, 170),
                cv2.FONT_HERSHEY_DUPLEX, 0.65, color, 2)

    cv2.putText(frame, f"FPS: {fps:.1f}", (40, 190),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 220, 80), 1)

    draw_panel(frame, 0, h - 90, w, h)

    cv2.putText(frame, "GESTURE CONTROLS", (25, h - 62),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 220, 80), 1)

    cv2.putText(frame, "1 FINGER: MOVE | PINCH: LEFT CLICK",
                (25, h - 40), cv2.FONT_HERSHEY_SIMPLEX,
                0.43, (230, 230, 240), 1)

    cv2.putText(frame, "2 FINGERS: SCROLL | 3 FINGERS: RIGHT CLICK",
                (25, h - 17), cv2.FONT_HERSHEY_SIMPLEX,
                0.43, (230, 230, 240), 1)

    cv2.putText(frame, "P: PAUSE | Q: EXIT", (w - 210, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 220, 80), 1)

    cv2.rectangle(frame, (5, 5), (w - 5, h - 5), (255, 180, 50), 1)

    return frame


def main():

    camera = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)

    if not camera.isOpened():
        print("Camera not detected!")
        return

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    tracker = None

    try:
        tracker = HandTracker()

        mouse = MouseController()
        gesture = GestureController()
        system = SystemController()

        previous_y = None
        paused = False

        fps = 0
        previous_time = time.time()

        print("AIRTOUCH STARTED!")
        print("P = Pause / Resume")
        print("Q = Quit")

        window_name = "AIRTOUCH | AI Gesture Mouse"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

        while True:

            success, frame = camera.read()

            if not success:
                print("Camera frame unavailable!")
                break

            frame = cv2.flip(frame, 1)
            frame, results = tracker.detect_hands(frame)

            status = "WAITING FOR HAND"

            if results.multi_hand_landmarks and not paused:

                landmarks = results.multi_hand_landmarks[0].landmark
                current_gesture = gesture.detect_gesture(landmarks)

                if current_gesture == "MOVE":
                    mouse.move_mouse(landmarks[8].x, landmarks[8].y)
                    status = "MOUSE MOVING"
                    previous_y = None

                elif current_gesture == "CLICK":
                    system.left_click()
                    status = "LEFT CLICK"
                    previous_y = None

                elif current_gesture == "RIGHT_CLICK":
                    system.right_click()
                    status = "RIGHT CLICK"
                    previous_y = None

                elif current_gesture == "SCROLL":
                    current_y = landmarks[8].y

                    if previous_y is not None:
                        difference = previous_y - current_y

                        if abs(difference) > 0.015:
                            direction = 1 if difference > 0 else -1
                            system.scroll(direction)

                    previous_y = current_y
                    status = "SCROLLING"

                else:
                    previous_y = None
                    status = "HAND DETECTED"

            else:
                previous_y = None

            if paused:
                status = "SYSTEM PAUSED"

            current_time = time.time()
            delta = current_time - previous_time

            if delta > 0:
                instant_fps = 1 / delta
                fps = instant_fps if fps == 0 else fps * 0.9 + instant_fps * 0.1

            previous_time = current_time

            frame = draw_interface(frame, status, fps, paused)

            cv2.imshow(window_name, frame)

            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break

            elif key == ord('p'):
                paused = not paused

    except Exception as error:
        print("ERROR:", error)

    finally:
        camera.release()

        if tracker is not None:
            tracker.close()

        cv2.destroyAllWindows()
        print("AIRTOUCH STOPPED!")


if __name__ == "__main__":
    main()