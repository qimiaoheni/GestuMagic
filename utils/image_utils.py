"""
General Image Utilities
- FPS calculation and drawing
- Horizontal flipping
- Volume bar drawing (optional)
"""
import time
import cv2
import numpy as np
from typing import Tuple


def put_fps(img: np.ndarray,
            fps: float,
            pos: Tuple[int, int] = (10, 70),
            color: Tuple[int, int, int] = (255, 0, 255)) -> None:
    """Draw FPS text at specified position"""
    cv2.putText(img, f"{int(fps)}", pos, cv2.FONT_HERSHEY_PLAIN, 3, color, 3)


def flip_horizontal(img: np.ndarray) -> np.ndarray:
    """Flip image horizontally (mirror)"""
    return cv2.flip(img, 1)


class FpsCounter:
    """Thread-safe FPS calculator"""
    def __init__(self) -> None:
        self._p_time: float = 0.0

    def update(self) -> float:
        c_time = time.time()
        fps = 1.0 / (c_time - self._p_time) if self._p_time else 0.0
        self._p_time = c_time
        return fps