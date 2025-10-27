"""
Gesture Volume Control
"""
import time
import math
import cv2
import numpy as np
from utils.image_utils import FpsCounter, put_fps
from utils.audio_utils import SystemVolume
from modules.hand_detector import HandDetector


class GestureVolume:
    def __init__(self,
                 cam_w=1280,
                 cam_h=720,
                 source=0,
                 save_dir="data/output"):
        self.cam_w = cam_w
        self.cam_h = cam_h
        self.source = source
        self.save_dir = save_dir

        # 1. Hand detector
        print("[DEBUG] GestureVolume.__init__ start")
        self.detector = HandDetector(detectionCon=0.7)
        # 2. Volume controller (will print audio initialization result internally)
        self.volume = SystemVolume()
        # 3. FPS counter
        self.fps_counter = FpsCounter()
        print("[DEBUG] GestureVolume.__init__ complete")

    def run(self):
        print(f"[INFO] Preparing to open video source: {self.source}")
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            print(f"[ERROR] Failed to open video source: {self.source}")
            return
        print(f"[INFO] Video source opened: {self.source}")

        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"[INFO] Video properties: {width}x{height} @{fps}")

        # Prepare save path (only for local file mode)
        if isinstance(self.source, str) and self.source.endswith(('.mp4', '.avi')):
            import os
            os.makedirs(self.save_dir, exist_ok=True)
            basename = os.path.basename(self.source).split('.')[0]
            save_path = os.path.join(self.save_dir, f"{basename}_vol_out.mp4")
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(save_path, fourcc, fps, (width, height))
            print(f"[INFO] Results will be saved to: {save_path}")
        else:
            out = None

        print("[DEBUG] Entering while loop...")
        while True:
            success, img = cap.read()
            if not success:
                print("[WARN] Frame read failed, possible end of video or camera disconnection")
                break

            img = self.detector.find_hands(img)
            lmList, _ = self.detector.find_position(img, draw=False)

            # Calculate distance whenever hand is detected
            if lmList:
                x1, y1 = lmList[4][1], lmList[4][2]
                x2, y2 = lmList[8][1], lmList[8][2]
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

                length, img, _ = self.detector.find_distance(4, 8, img)
                print(f"[DEBUG] Thumb-index distance={length:.2f}")

                # Map to volume
                vol_ratio = np.interp(length, [50, 300], [0, 1])
                vol_bar = int(np.interp(length, [50, 300], [400, 150]))
                vol_per = int(np.interp(length, [50, 300], [0, 100]))

                # Actually set system volume
                self.volume.set_level(vol_ratio)
                print(f"[DEBUG] Setting volume ratio={vol_ratio:.2f}  percentage={vol_per}%")

                # Visual feedback
                if length < 50:
                    cv2.circle(img, (cx, cy), 15, (0, 255, 0), cv2.FILLED)

            else:
                print("[DEBUG] No hand detected")

            # Draw volume bar
            cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
            cv2.rectangle(img, (50, vol_bar if lmList else 400), (85, 400),
                          (255, 0, 0), cv2.FILLED)
            put_fps(img, self.fps_counter.update(), pos=(40, 50))
            cv2.putText(img, f'{int(vol_per) if lmList else 0} %',
                        (40, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 0, 0), 3)

            # Display
            cv2.imshow("Gesture Volume", img)

            # Save (only in file mode)
            if out:
                out.write(img)

            # ESC to exit
            if cv2.waitKey(1) & 0xFF == 27:
                print("[INFO] User pressed ESC, exiting normally")
                break

        cap.release()
        if out:
            out.release()
        cv2.destroyAllWindows()
        print("[INFO] Program ended normally")