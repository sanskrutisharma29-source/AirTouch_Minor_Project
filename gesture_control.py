import math
from settings import PINCH_CLICK_THRESHOLD


class GestureController:

    def __init__(self):
        self.pinch_active = False

    def distance(self, point1, point2):
        return math.sqrt(
            (point1.x - point2.x) ** 2 +
            (point1.y - point2.y) ** 2
        )

    def finger_is_up(self, landmarks, tip, pip):
        return landmarks[tip].y < landmarks[pip].y

    def detect_gesture(self, landmarks):

        index_up = self.finger_is_up(landmarks, 8, 6)
        middle_up = self.finger_is_up(landmarks, 12, 10)
        ring_up = self.finger_is_up(landmarks, 16, 14)
        pinky_up = self.finger_is_up(landmarks, 20, 18)

        pinch_distance = self.distance(
            landmarks[4], landmarks[8]
        )

        if pinch_distance < PINCH_CLICK_THRESHOLD:
            if not self.pinch_active:
                self.pinch_active = True
                return "CLICK"
            return "NONE"

        if pinch_distance > PINCH_CLICK_THRESHOLD * 1.4:
            self.pinch_active = False

        # Three fingers = Right click
        if index_up and middle_up and ring_up and not pinky_up:
            return "RIGHT_CLICK"

        # Two fingers = Scroll
        if index_up and middle_up and not ring_up and not pinky_up:
            return "SCROLL"

        # One finger = Mouse movement
        if index_up and not middle_up and not ring_up and not pinky_up:
            return "MOVE"

        return "NONE"