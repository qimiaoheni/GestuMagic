<!-- Language: English | [简体中文](README.zh-CN.md) -->
<p align="right">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

# GestuMagic 🤏✨

Control your **mouse** and **system volume** with simple hand gestures via an ordinary webcam.  
Built on Mediapipe + OpenCV, runs on Windows.

---

## 1 Features
| Mode | Gesture | Description |
|---|---|---|
| **Mouse** | 1 finger move, 2 fingers pinch | Move cursor & left-click when distance &lt; 40 px |
| **Volume** | Thumb-Index distance | Map 50~300 px to 0~100 % system volume |

---

## 2 Quick Start
```bash
# 1. Clone
git clone https://github.com/qimiaoheni/GestuMagic.git
cd GestuMagic

# 2. Virtual env (optional)
python -m venv venv
venv\Scripts\activate

# 3. Install
pip install -r requirements.txt

# 4. Run!
python main.py                 # gesture mouse
python main.py --mode volume   # gesture volume
python main.py --mode volume --source data/input/demo.mp4