# <img src="assets/VisionLab - Banner.png" alt="VisionLab">

![Version](https://img.shields.io/badge/Version-v1.0-blue)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

VisionLab is a real-time computer vision application built to explore camera-based image processing and object detection.

Version 1.0 establishes the project's first official release baseline. It includes a desktop interface, live camera processing, multiple vision modes, YOLO-based object detection, and a startup splash screen.


**VisionLab has been re-versioned to v1.0, marking a fresh start for the project's official release history.**
---

# Features

## Real-time Camera Feed

View a live, mirrored camera feed in the main interface. Start and stop camera processing using the control panel.

## Object Detection

VisionLab uses a YOLO model to detect supported objects in the camera feed and display detection labels and bounding boxes.

<img src="screenshots/book-detect.png" width="30%" alt="Book detection"> <img src="screenshots/keyboard-detect.png" width="30%" alt="Keyboard detection"> <img src="screenshots/teddy-detect.png" width="30%" alt="Teddy bear detection">

## Vision Modes

Choose between three image-processing modes:

1. **Normal** — displays the camera feed with object detections.
2. **Grayscale** — converts the processed camera image to grayscale.
3. **Edges** — applies Canny edge detection to the processed image.

## System Information

The control panel displays system status, camera status, camera resolution, FPS, current vision mode, and processing status.

## Startup Splash Screen

A separate splash process appears while the main application and its AI model initialize.

<img src="screenshots/Splash-popup.png" width="40%" alt="VisionLab splash screen">

---

# Installation

## Run from source

**1. Clone the repository**

```bash
git clone https://github.com/aaravshrivastava4129/VisionLab.git
```

**2. Open the project directory**

```bash
cd VisionLab
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run VisionLab**

```bash
python VisionLab.py
```

Make sure your camera is connected and available to the system. The first launch may take longer while the required model and libraries initialize.

---

# How to Use

1. Launch VisionLab.
2. Click **START SYSTEM** to begin camera processing.
3. Select **Normal**, **Grayscale**, or **Edges** from the Vision Mode selector.
4. View detection results and live system information in the interface.
5. Click **STOP SYSTEM** to stop the camera.

---

# Screenshots

## Main Interface

<img src="screenshots/MainInterface.png" width="55%" alt="VisionLab main interface">

## Normal Mode

<img src="screenshots/NormalMode.png" width="55%" alt="VisionLab normal mode">

## Grayscale Mode

<img src="screenshots/GrayscaleMode.png" width="55%" alt="VisionLab grayscale mode">

## Edge Detection Mode

<img src="screenshots/EdgeMode.png" width="55%" alt="VisionLab edge detection mode">

---

# Demo

The demo below is from an earlier development build. It may differ from the current v1.0 release.

<video src="demo_videos/v1.3.0.mp4" width="55%" controls></video>

---

# AI Use

AI tools were used during development for learning, debugging, and understanding concepts related to OpenCV, PySide6, Qt layouts, and computer vision.

They were also used to help generate a sample GUI image and investigate errors encountered during development.

---

# Upcoming Features

- Hand gestures to switch vision modes.
- Facial expression detection.
- Hand gestures for cursor control.

**Planned direction: 🖐️ Four-Finger Gesture-Based Interaction**

---

# License

VisionLab is released under the <a href="LICENSE">[MIT License]</a>
