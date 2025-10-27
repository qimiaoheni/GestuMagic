"""
Mouse smooth movement & click encapsulation, eliminates jitter.
"""
import autopy
import numpy as np


class MouseController:
    def __init__(self, smoothening: int = 7):
        self.smoothening = smoothening
        self.ploc_x, self.ploc_y = 0, 0

    def move(self, x: float, y: float, screen_w: int, screen_h: int):
        """
        Map normalized coordinates (0~1) to screen and move smoothly
        """
        x = np.interp(x, (0, 1), (0, screen_w))
        y = np.interp(y, (0, 1), (0, screen_h))
        x = self.ploc_x + (x - self.ploc_x) / self.smoothening
        y = self.ploc_y + (y - self.ploc_y) / self.smoothening
        autopy.mouse.move(screen_w - int(x), int(y))   # Mirror flip
        self.ploc_x, self.ploc_y = x, y

    def click(self):
        autopy.mouse.click()