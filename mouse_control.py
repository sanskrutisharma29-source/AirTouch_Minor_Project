import pyautogui
import math


class MouseController:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()

        self.prev_x = None
        self.prev_y = None

        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0

    def move_mouse(self, x, y):
        target_x = int(x * (self.screen_width - 1))
        target_y = int(y * (self.screen_height - 1))

        target_x = max(0, min(target_x, self.screen_width - 1))
        target_y = max(0, min(target_y, self.screen_height - 1))

        if self.prev_x is None:
            self.prev_x = target_x
            self.prev_y = target_y

        dx = target_x - self.prev_x
        dy = target_y - self.prev_y

        distance = math.sqrt(dx * dx + dy * dy)

        if distance < 2:
            return

        if distance < 15:
            smoothing = 0.18
        else:
            smoothing = min(0.75, 0.18 + distance / 100)

        self.prev_x += dx * smoothing
        self.prev_y += dy * smoothing

        pyautogui.moveTo(
            int(self.prev_x),
            int(self.prev_y)
        )