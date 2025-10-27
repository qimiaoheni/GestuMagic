"""
pytest unit tests: Ensure HandDetector's core interfaces work correctly
Run:
    pytest tests/test_hand_detector.py -v
"""
import cv2
import numpy as np
import pytest
import sys
import os

# Add project root to PYTHONPATH to import our own modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.hand_detector import HandDetector


@pytest.fixture
def detector():
    """Shared detector instance for all tests"""
    return HandDetector(maxHands=1, detectionCon=0.5, trackCon=0.5)


@pytest.fixture
def synthetic_image():
    """
    Generate a pure white image to avoid camera differences causing unstable tests
    Can be used with real video frames or manual landmarks later
    """
    img = np.ones((480, 640, 3), dtype=np.uint8) * 255
    return img


def test_find_hands(detector, synthetic_image):
    """Test that find_hands returns an image without crashing"""
    img_out = detector.find_hands(synthetic_image, draw=True)
    assert img_out is not None
    assert img_out.shape == synthetic_image.shape


def test_find_position(detector, synthetic_image):
    """Test the format of lmList and bbox returned by find_position"""
    img = detector.find_hands(synthetic_image, draw=False)
    lmList, bbox = detector.find_position(img, draw=False)

    # No hands should be detected in a pure white image
    assert isinstance(lmList, list)
    assert isinstance(bbox, list)
    assert len(lmList) == 0
    assert len(bbox) == 0


def test_fingers_up_no_hand(detector):
    """fingers_up should return five 0s when no hand is detected"""
    detector.lmList = []  # Simulate empty state
    fingers = detector.fingers_up()
    assert fingers == [0, 0, 0, 0, 0]


def test_fingers_up_with_fake_landmark(detector):
    """Verify finger state detection with fake landmarks"""
    # Create 21 landmarks with same coordinates
    detector.lmList = [[i, 100 + i * 10, 100] for i in range(21)]
    # Set thumb tip (id=4) x-coordinate larger
    detector.lmList[4][1] = 300
    fingers = detector.fingers_up()
    assert fingers[0] == 1  # Thumb should be detected as up
    # Other fingers should be down as they don't meet conditions
    assert fingers[1:] == [0, 0, 0, 0]


def test_find_distance(detector, synthetic_image):
    """Test the return format of distance calculation"""
    # Create two fake points
    detector.lmList = [[0, 50, 50], [8, 150, 150]]
    length, img, lineInfo = detector.find_distance(0, 8, synthetic_image, draw=True)
    assert isinstance(length, float)
    assert length > 0
    assert isinstance(lineInfo, list)
    assert len(lineInfo) == 6  # [x1,y1,x2,y2,cx,cy]