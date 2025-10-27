import math
from typing import List, Tuple
import cv2
import mediapipe as mp
import numpy as np


class HandDetector:
    """
    Encapsulates MediaPipe hand detection, providing fingertip list, finger state, and distance calculation.
    """

    def __init__(
        self,
        mode: bool = False,
        maxHands: int = 1,
        modelComplexity: int = 1,
        detectionCon: float = 0.5,
        trackCon: float = 0.5,
    ):
        self.mode = mode
        self.maxHands = maxHands
        self.modelComplex = modelComplexity
        self.detectionCon = detectionCon
        self.trackCon = trackCon

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.maxHands,
            model_complexity=self.modelComplex,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon,
        )
        self.mpDraw = mp.solutions.drawing_utils
        self.tipIds = [4, 8, 12, 16, 20]  # Landmark IDs for fingertips: thumb to pinky

        self.results = None
        self.lmList: List[List[int]] = []  # List of landmark positions

    def find_hands(self, img, draw: bool = True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)

        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(
                        img, handLms, self.mpHands.HAND_CONNECTIONS
                    )
        return img

    def find_position(
        self, img, handNo: int = 0, draw: bool = True
    ) -> Tuple[List[List[int]], Tuple[int, int, int, int]]:
        xList, yList = [], []  # For storing x and y coordinates
        bbox = ()  # Bounding box coordinates
        self.lmList = []  # Reset landmark list

        if self.results and self.results.multi_hand_landmarks:
            myHand = self.results.multi_hand_landmarks[handNo]
            h, w = img.shape[:2]  # Image height and width
            for id, lm in enumerate(myHand.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)  # Convert normalized to pixel coordinates
                xList.append(cx)
                yList.append(cy)
                self.lmList.append([id, cx, cy])
                if draw:
                    cv2.circle(img, (cx, cy), 5, (255, 0, 255), cv2.FILLED)  # Draw each landmark

            if xList and yList:
                xmin, xmax, ymin, ymax = min(xList), max(xList), min(yList), max(yList)
                bbox = (xmin, ymin, xmax, ymax)
                if draw:
                    cv2.rectangle(
                        img,
                        (xmin - 20, ymin - 20),
                        (xmax + 20, ymax + 20),
                        (0, 255, 0),  # Green bounding box
                        2,
                    )
        return self.lmList, bbox

    def fingers_up(self) -> List[int]:
        fingers = []  # List to store finger states (1=up, 0=down)
        if len(self.lmList) < max(self.tipIds) + 1:
            return [0] * 5  # Return all fingers down if not enough landmarks

        # Thumb detection (compares x-coordinate with previous joint)
        if self.lmList[self.tipIds[0]][1] > self.lmList[self.tipIds[0] - 1][1]:
            fingers.append(1)  # Thumb up
        else:
            fingers.append(0)  # Thumb down

        # Other four fingers detection (compares y-coordinate with previous joint)
        for id in range(1, 5):
            if (
                self.lmList[self.tipIds[id]][2]
                < self.lmList[self.tipIds[id] - 2][2]
            ):
                fingers.append(1)  # Finger up
            else:
                fingers.append(0)  # Finger down
        return fingers

    def find_distance(
        self, p1: int, p2: int, img, draw: bool = True
    ) -> Tuple[float, any, List[int]]:
        if len(self.lmList) <= max(p1, p2):
            return 0, img, []  # Return default if landmarks not available

        x1, y1 = self.lmList[p1][1:]  # Coordinates of first point
        x2, y2 = self.lmList[p2][1:]  # Coordinates of second point
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2  # Midpoint coordinates

        length = math.hypot(x2 - x1, y2 - y1)  # Euclidean distance

        if draw:
            # Draw line and points
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
            cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), 10, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (cx, cy), 10, (0, 0, 255), cv2.FILLED)  # Red midpoint

        return length, img, [x1, y1, x2, y2, cx, cy]  # Return distance and points