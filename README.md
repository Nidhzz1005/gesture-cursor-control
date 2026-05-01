# Gesture Based Computer Controller

A touchless, computer vision-based application that allows you to control your computer's cursor, media, volume, and more using hand gestures. Built with Python, OpenCV, and Google's MediaPipe.

## ✨ Features

The application features a **Mode Switcher** to prevent gesture overlaps. You can switch between the following modes using your keyboard:

* 🖱️ **Cursor & Click Mode (`C`)**: Move your cursor with your index finger. Pinch to left-click, right-click, or double-click.
* 📜 **Scroll & Drag Mode (`S`)**: Scroll up and down by moving two fingers together. Pinch and hold to drag items.
* 🔊 **Volume Control (`V`)**: Raise your pinky to gradually increase volume, or raise your thumb to decrease it.
* 🔍 **Zoom Mode (`Z`)**: Pinch and pull apart to zoom in, push together to zoom out.
* ⏯️ **Media Control (`M`)**: Spread your index and middle finger to toggle Play/Pause.
* 📸 **Screenshot Mode (`P`)**: Pinch your thumb and index finger to quickly capture and save a screenshot.

## 🛠️ Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/gesture-cursor-control.git
cd gesture-cursor-control
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## 🚀 Usage

Run the unified controller to start the webcam interface:

```bash
python unified_controller.py
```

Once the webcam window opens, ensure your hand is visible to the camera. Press the keys mentioned in the Features section above to switch modes in real-time. Press **`ESC`** to exit the application.

## 💻 Technologies Used
* **Python 3**
* **OpenCV** (Computer Vision)
* **MediaPipe** (Hand landmark tracking)
* **PyAutoGUI** (OS interactions & cursor movement)
* **PyCaw** (Windows volume control)

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the issues page.
