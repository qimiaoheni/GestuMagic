# modules/gesture_mouse.py
import os
import cv2
import numpy as np
import autopy
from utils.image_utils import FpsCounter, flip_horizontal, put_fps
from utils.mouse_utils import MouseController
from modules.hand_detector import HandDetector

class GestureMouse:
    def __init__(self, cam_w=1280, cam_h=720, frame_r=100,
                 source=0, save_dir="../data/output"):
        self.cam_w, self.cam_h = cam_w, cam_h
        self.frame_r = frame_r
        self.source = source
        self.save_dir = save_dir
        self.detector = HandDetector(maxHands=1)
        self.mouse = MouseController(smoothening=7)
        self.fps_counter = FpsCounter()

    def run(self):
        # Open input source
        cap = cv2.VideoCapture(self.source)
        cap.set(3, self.cam_w)
        cap.set(4, self.cam_h)

        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        os.makedirs(self.save_dir, exist_ok=True)
        basename = (os.path.basename(self.source).split('.')[0]
                    if not isinstance(self.source, int) else 'webcam')
        save_path = os.path.join(self.save_dir, f"{basename}_out.mp4")

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(save_path, fourcc, fps, (width, height))

        print(f"Processing → {save_path}")

        while True:
            success, img = cap.read()
            if not success:
                break

            img = self.detector.find_hands(img)
            lmList, bbox = self.detector.find_position(img)
            if lmList:
                x1, y1 = lmList[8][1:]
                x2, y2 = lmList[12][1:]
                fingers = self.detector.fingers_up()

                cv2.rectangle(img, (self.frame_r, self.frame_r),
                              (self.cam_w - self.frame_r, self.cam_h - self.frame_r),
                              (255, 0, 255), 2)
                # Moving mode
                if fingers[1] and not fingers[2]:
                    x3 = np.interp(x1, (self.frame_r, self.cam_w - self.frame_r), (0, 1))
                    y3 = np.interp(y1, (self.frame_r, self.cam_h - self.frame_r), (0, 1))
                    self.mouse.move(x3, y3, *autopy.screen.size())
                    cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
                # Clicking mode
                if fingers[1] and fingers[2]:
                    length, img, _ = self.detector.find_distance(8, 12, img)
                    if length < 40:
                        cv2.circle(img, (x1, y1), 15, (0, 255, 0), cv2.FILLED)
                        self.mouse.click()

            fps = self.fps_counter.update()
            put_fps(img, fps)
            img = flip_horizontal(img)

            out.write(img)
            cv2.imshow("Gesture Mouse", img)
            if cv2.waitKey(1) & 0xFF == 27:
                break

        cap.release()
        out.release()
        cv2.destroyAllWindows()
        print(f"Saved → {save_path}")