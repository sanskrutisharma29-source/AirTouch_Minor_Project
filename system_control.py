import pyautogui
import time

from settings import CLICK_COOLDOWN


class SystemController:

    def __init__(self):
        self.last_click_time = 0

    def left_click(self):
        current_time = time.time()

        if current_time - self.last_click_time >= CLICK_COOLDOWN:
            pyautogui.click()
            self.last_click_time = current_time

    def right_click(self):
        current_time = time.time()

        if current_time - self.last_click_time >= CLICK_COOLDOWN:
            pyautogui.rightClick()
            self.last_click_time = current_time

    def scroll(self, direction):
        pyautogui.scroll(direction)