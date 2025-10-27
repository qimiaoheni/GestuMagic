# This file is used for learning and testing purposes. Later it will be renamed to HandTrackingModule.py, where we'll encapsulate the functionality into a class. This is a standalone file and not part of the overall project.
import mediapipe as mp
import cv2
import time

cap = cv2.VideoCapture(0)
mpHands = mp.solutions.hands
hands = mpHands.Hands()  # Right-click to view the definition of solutions to see available parameters. We'll leave them blank for now.
mpDraw = mp.solutions.drawing_utils
pTime = 0
cTime = 0

while True:
    success, img = cap.read()
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)
    print(results.multi_hand_landmarks)
    
    if results.multi_hand_landmarks:  # Detect how many hands are in the video
        for handLms in results.multi_hand_landmarks:
            for id, lm in enumerate(handLms.landmark):
                print(id, lm)
                h, w, c = img.shape
                # cx, cy are the coordinates of the center position
                cx, cy = int(lm.x * w), int(lm.y * h)  # Convert to integers for subsequent operations
                print(id, cx, cy)
                # if id == 0:  # id 0 represents the base of the palm, id 4 represents the thumb
                # Without the if condition, the following line (without indentation) will draw all points
                # With the if condition, the following line should be inside the if block
                cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)  # 15 is the circle size
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)  # Third parameter draws connections between points, can be omitted
    
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime
    cv2.putText(img, str(int(fps)), (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)  # FPS displayed in top-left corner
    cv2.imshow("image", img)
    cv2.waitKey(1)