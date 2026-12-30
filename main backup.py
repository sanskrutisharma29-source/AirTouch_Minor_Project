"""
AI-Based Hand Gesture Mouse Control System
Minor Project - Python + OpenCV + MediaPipe + PyAutoGUI

Controls:
- Raise index finger (keep middle finger down): move the mouse.
- Pinch thumb and index finger: left click.
- Raise index + middle fingers: scroll (move the hand up/down).
- Press Q in the camera window to quit.
- Press P to pause/resume mouse control.

Safety:
- Keep your hand visible and use slow gestures.
- Move the cursor to a safe area before testing clicks.
- PyAutoGUI's corner fail-safe is enabled: move the mouse to a screen corner
  to trigger its fail-safe if needed.
"""

import sys
import time

import cv2
import mediapipe as mp
import numpy as np
import pyautogui


# --------------------------- SETTINGS ---------------------------------
CAMERA_INDEX = 0
FRAME_WIDTH = 960
FRAME_HEIGHT = 540
FRAME_MARGIN = 80       # Ignore the outer camera-frame area for cursor mapping
SMOOTHING = 0.25        # Smaller = smoother but slower
PINCH_CLICK_THRESHOLD = 0.045
CLICK_COOLDOWN = 0.45
SCROLL_SENSITIVITY = 2.0
SHOW_LANDMARKS = True

# Keep PyAutoGUI's emergency corner fail-safe enabled.
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.02

SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()


# --------------------------- HELPERS ----------------------------------
def distance(point_a, point_b):
    """Euclidean distance between two normalized MediaPipe landmarks."""
    return float(np.linalg.norm(
        np.array([point_a.x, point_a.y]) -
        np.array([point_b.x, point_b.y])
    ))


def finger_is_up(hand_landmarks, tip_id, pip_id):
    """Basic finger state check for a front-facing hand."""
    return hand_landmarks.landmark[tip_id].y < hand_landmarks.landmark[pip_id].y


def map_hand_to_screen(x, y):
    """Map camera coordinates to screen coordinates with a margin."""
    usable_x = max(0.0, min(1.0, (x * FRAME_WIDTH - FRAME_MARGIN) /
                                  (FRAME_WIDTH - 2 * FRAME_MARGIN)))
    usable_y = max(0.0, min(1.0, (y * FRAME_HEIGHT - FRAME_MARGIN) /
                                  (FRAME_HEIGHT - 2 * FRAME_MARGIN)))
    screen_x = int(usable_x * SCREEN_WIDTH)
    screen_y = int(usable_y * SCREEN_HEIGHT)
    return screen_x, screen_y


def draw_status(frame, status, paused):
    color = (0, 165, 255) if paused else (60, 220, 60)
    cv2.rectangle(frame, (10, 10), (420, 105), (25, 25, 25), -1)
    cv2.putText(frame, "AI HAND MOUSE CONTROL", (22, 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2)
    cv2.putText(frame, f"Status: {status}", (22, 68),
                cv2.FONT_HERSHEY_SIMPLEX, 0.58, color, 2)
    cv2.putText(frame, "Q: Quit   P: Pause/Resume", (22, 92),
                cv2.FONT_HERSHEY_SIMPLEX, 0.48, (220, 220, 220), 1)


# --------------------------- MAIN PROGRAM -----------------------------
def main():
    global SCREEN_WIDTH, SCREEN_HEIGHT

    camera = cv2.VideoCapture(CAMERA_INDEX)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    if not camera.isOpened():
        print("ERROR: Webcam not found. Check camera permission or CAMERA_INDEX.")
        sys.exit(1)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    previous_x, previous_y = 0, 0
    last_click_time = 0.0
    previous_scroll_y = None
    paused = False
    status = "Show your hand"

    try:
        with mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.65,
            min_tracking_confidence=0.65
        ) as hands:

            while True:
                success, frame = camera.read()
                if not success:
                    print("ERROR: Could not read from webcam.")
                    break

                # Mirror view so movement feels natural.
                frame = cv2.flip(frame, 1)
                frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = hands.process(rgb_frame)

                if results.multi_hand_landmarks:
                    hand_landmarks = results.multi_hand_landmarks[0]

                    if SHOW_LANDMARKS:
                        mp_draw.draw_landmarks(
                            frame, hand_landmarks, mp_hands.HAND_CONNECTIONS
                        )

                    lm = hand_landmarks.landmark
                    index_up = finger_is_up(hand_landmarks, 8, 6)
                    middle_up = finger_is_up(hand_landmarks, 12, 10)
                    ring_up = finger_is_up(hand_landmarks, 16, 14)
                    pinky_up = finger_is_up(hand_landmarks, 20, 18)

                    # Index + middle fingers: scroll mode.
                    if index_up and middle_up and not ring_up and not pinky_up:
                        status = "Scroll mode"
                        current_y = (lm[8].y + lm[12].y) / 2

                        if previous_scroll_y is not None and not paused:
                            delta = previous_scroll_y - current_y
                            if abs(delta) > 0.008:
                                scroll_amount = int(delta * 100 * SCROLL_SENSITIVITY)
                                if scroll_amount != 0:
                                    pyautogui.scroll(scroll_amount)

                        previous_scroll_y = current_y

                    else:
                        previous_scroll_y = None

                        # Index finger only: move cursor.
                        if index_up and not middle_up:
                            status = "Move cursor"
                            if not paused:
                                target_x, target_y = map_hand_to_screen(
                                    lm[8].x, lm[8].y
                                )
                                smooth_x = previous_x + (
                                    target_x - previous_x
                                ) * SMOOTHING
                                smooth_y = previous_y + (
                                    target_y - previous_y
                                ) * SMOOTHING
                                previous_x, previous_y = smooth_x, smooth_y
                                pyautogui.moveTo(int(smooth_x), int(smooth_y))

                        # Thumb + index pinch: left click.
                        pinch_distance = distance(lm[4], lm[8])
                        now = time.time()
                        if pinch_distance < PINCH_CLICK_THRESHOLD:
                            status = "Left click gesture"
                            if (not paused and
                                    now - last_click_time > CLICK_COOLDOWN):
                                pyautogui.click()
                                last_click_time = now

                    if paused:
                        status = "Paused"

                else:
                    status = "No hand detected"
                    previous_scroll_y = None

                draw_status(frame, status, paused)
                cv2.imshow("AI Hand Gesture Mouse Control", frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                elif key == ord("p"):
                    paused = not paused
                    status = "Paused" if paused else "Resumed"

    except pyautogui.FailSafeException:
        print("\nPyAutoGUI fail-safe activated. Program stopped safely.")
    except KeyboardInterrupt:
        print("\nProgram stopped by user.")
    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("AI Hand Mouse Control closed.")


if __name__ == "__main__":
    main()
