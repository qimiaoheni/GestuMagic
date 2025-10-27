<!-- Language: [English](README.md) | 简体中文 -->
<p align="right">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

# GestuMagic 🤏✨

用普通摄像头实现 **手势控制鼠标** 与 **手势调节系统音量** 的 Python 项目。  
基于Mediapipe + OpenCV实现，目前仅可在Windows下使用。

---

## 1 功能一览
| 模式 | 手势 | 说明 |
|---|---|---|
| **鼠标** | 单指移动 + 双指并拢点击 | 单指控制光标，两指距离&lt;40 像素触发左键 |
| **音量** | 拇指-食指间距 | 距离 50~300 像素 对应 0~100 % 系统音量 |

---

## 2 系统要求
- Windows 10/11（音量依赖系统接口）
- Python ≥ 3.8
- 摄像头（或本地视频文件）

---

## 3 运行
```bash
# 1. 克隆
git clone https://github.com/qimiaoheni/GestuMagic.git
cd GestuMagic

# 2. 建虚拟环境（可选）
python -m venv venv
venv\Scripts\activate          # Git Bash: source venv/Scripts/activate

# 3. 装依赖
pip install -r requirements.txt

# 4. 运行！
python main.py                 # 默认手势鼠标
python main.py --mode volume   # 手势音量
python main.py --mode volume --source data/input/demo.mp4  # 本地视频