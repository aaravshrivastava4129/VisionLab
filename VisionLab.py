import sys
import os
import subprocess


if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def resource_path(relative_path):
    return os.path.join(BASE_DIR, relative_path)


STATUS_FILE = resource_path("visionlab_status.txt")
SPLASH_FILE = resource_path("splash.py")
SPLASH_EXE = resource_path("splash.exe")

MODEL_PATH = resource_path("yolo26n.pt")
ICON_PATH = resource_path("assets/logo.ico")


VERSION = "1.0"


with open(STATUS_FILE, "w") as file:
    file.write("starting")


if getattr(sys, 'frozen', False):
    splash = subprocess.Popen([SPLASH_EXE])
else:
    splash = subprocess.Popen([sys.executable, SPLASH_FILE])


import cv2
import time

from ultralytics import YOLO

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QImage, QPixmap, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QComboBox,
    QFrame,
    QGroupBox,
    QFormLayout,
    QSizePolicy,
    QSplitter
)

CAMERA_INDEX = 0


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("VisionLab")
        self.setWindowIcon(QIcon(ICON_PATH))
        self.resize(1500, 900)
        self.setMinimumSize(950, 620)

        self.camera = None
        self.camera_active = False

        self.prev_time = time.perf_counter()
        self.smoothed_fps = 0.0
        self.alpha = 0.1

        self.current_pixmap = None

        self.model = YOLO(MODEL_PATH)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateFrame)

        self.build_ui()

    def build_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(12, 10, 12, 8)
        main_layout.setSpacing(8)

        header = QHBoxLayout()

        branding = QVBoxLayout()
        branding.setSpacing(1)

        self.headingLabel = QLabel("VisionLab")
        self.headingLabel.setFont(self.headingLabel.font())

        self.headingLabel.setStyleSheet("font-size: 25px; font-weight: bold;")

        self.compVisionLabel = QLabel("COMPUTER VISION AND IMAGE PROCESSING")

        branding.addWidget(self.headingLabel)
        branding.addWidget(self.compVisionLabel)

        header.addLayout(branding)
        header.addStretch()

        self.system_status = QLabel("System: Offline")
        header.addWidget(self.system_status)

        header.addSpacing(25)

        version_label = QLabel(f"Version {VERSION}")
        header.addWidget(version_label)

        main_layout.addLayout(header)

        main_layout.addWidget(self.create_separator())

        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)

        self.frame_holder = QGroupBox("CAMERA VIEW")

        frame_layout = QVBoxLayout(self.frame_holder)
        frame_layout.setContentsMargins(8, 12, 8, 8)

        self.cameraLabel = QLabel("CAMERA IS OFF")

        self.cameraLabel.setAlignment(Qt.AlignCenter)

        self.cameraLabel.setMinimumSize(300, 250)

        self.cameraLabel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        frame_layout.addWidget(self.cameraLabel, 1)

        camera_info = QHBoxLayout()

        self.resolutionLabel = QLabel("Resolution: NA")

        self.fpsLabel = QLabel("FPS: NA")

        camera_info.addWidget(self.resolutionLabel)
        camera_info.addStretch()
        camera_info.addWidget(self.fpsLabel)

        frame_layout.addLayout(camera_info)

        splitter.addWidget(self.frame_holder)

        self.side_panel = QWidget()

        side_layout = QVBoxLayout(self.side_panel)
        side_layout.setContentsMargins(8, 0, 4, 0)
        side_layout.setSpacing(10)

        side_layout.addWidget(QLabel("VISIONLAB CONTROL PANEL"))

        self.systemInfo_panel = QGroupBox("SYSTEM INFORMATION")

        system_layout = QFormLayout(self.systemInfo_panel)

        self.systemOnlineOfflineLabel = QLabel("Offline")

        self.cameraStatusLabel = QLabel("Stopped")

        self.cameraResolutionLabel = QLabel("NA")

        self.cameraFPSLabel = QLabel("NA")

        system_layout.addRow("System:", self.systemOnlineOfflineLabel)

        system_layout.addRow("Camera:", self.cameraStatusLabel)

        system_layout.addRow("Resolution:", self.cameraResolutionLabel)

        system_layout.addRow("FPS:", self.cameraFPSLabel)

        side_layout.addWidget(self.systemInfo_panel)

        self.visionMode_panel = QGroupBox("VISION MODE")

        vision_layout = QVBoxLayout(self.visionMode_panel)

        self.modeBox = QComboBox()

        self.modeBox.addItems([
            "Normal",
            "Grayscale",
            "Edges",
            "Object Detection"
        ])

        self.modeBox.currentTextChanged.connect(self.change_mode)

        vision_layout.addWidget(self.modeBox)

        side_layout.addWidget(self.visionMode_panel)

        self.information_panel = QGroupBox("PROCESSING INFORMATION")

        information_layout = QFormLayout(self.information_panel)

        self.currentModeLabel = QLabel("Normal")

        self.processingStatusLabel = QLabel("Idle")

        information_layout.addRow("Current mode:", self.currentModeLabel)

        information_layout.addRow("Processing:", self.processingStatusLabel)

        side_layout.addWidget(self.information_panel)

        side_layout.addStretch()

        self.startBtn = QPushButton("START SYSTEM")

        self.startBtn.clicked.connect(self.start_camera)

        self.stopBtn = QPushButton("STOP SYSTEM")

        self.stopBtn.clicked.connect(self.stop_camera)

        self.stopBtn.setEnabled(False)

        side_layout.addWidget(self.startBtn)
        side_layout.addWidget(self.stopBtn)

        splitter.addWidget(self.side_panel)

        splitter.setStretchFactor(0, 7)
        splitter.setStretchFactor(1, 3)

        splitter.setSizes([1100, 380])

        main_layout.addWidget(splitter, 1)

        main_layout.addWidget(self.create_separator())

        footer = QHBoxLayout()

        self.authorText = QLabel("VisionLab - Active Development")

        self.versionText = QLabel(f"VisionLab v{VERSION}")

        footer.addWidget(self.authorText)
        footer.addStretch()
        footer.addWidget(self.versionText)

        main_layout.addLayout(footer)

    def create_separator(self):

        line = QFrame()

        line.setFrameShape(QFrame.HLine)

        line.setFrameShadow(QFrame.Sunken)

        return line

    def start_camera(self):

        if self.camera_active:
            return

        self.cameraLabel.setText("Camera is starting...")

        self.systemOnlineOfflineLabel.setText("Starting")

        self.processingStatusLabel.setText("Initializing")

        QApplication.processEvents()

        self.camera = cv2.VideoCapture(CAMERA_INDEX)

        if not self.camera.isOpened():

            self.camera.release()
            self.camera = None

            self.cameraLabel.setText("Unable to access camera")

            self.systemOnlineOfflineLabel.setText("Offline")

            self.cameraStatusLabel.setText("Unavailable")

            self.processingStatusLabel.setText("Camera error")

            return

        self.camera_active = True

        self.prev_time = time.perf_counter()
        self.smoothed_fps = 0.0

        self.startBtn.setEnabled(False)
        self.stopBtn.setEnabled(True)

        self.modeBox.setEnabled(True)

        self.processingStatusLabel.setText("Running")

        self.timer.start(1)

    def stop_camera(self):

        self.timer.stop()

        if self.camera is not None:

            self.camera.release()
            self.camera = None

        self.camera_active = False

        self.startBtn.setEnabled(True)
        self.stopBtn.setEnabled(False)

        self.modeBox.setEnabled(True)

        self.cameraLabel.clear()
        self.cameraLabel.setText("CAMERA IS OFF")

        self.system_status.setText("System: Offline")

        self.systemOnlineOfflineLabel.setText("Offline")

        self.cameraStatusLabel.setText("Stopped")

        self.cameraResolutionLabel.setText("NA")

        self.cameraFPSLabel.setText("NA")

        self.resolutionLabel.setText("Resolution: NA")

        self.fpsLabel.setText("FPS: NA")

        self.processingStatusLabel.setText("Idle")

        self.current_pixmap = None

    def updateFrame(self):

        if self.camera is None:
            return

        success, frame = self.camera.read()

        if not success:
            return

        frame = cv2.flip(frame, 1)

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mode = self.modeBox.currentText()

        if mode == "Grayscale":

            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)

        elif mode == "Edges":

            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

            edges = cv2.Canny(gray, 100, 200)

            frame = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)

        elif mode == "Object Detection":

            results = self.model(frame, conf=0.40, verbose=False)

            frame = results[0].plot()

        self.display_image(frame, mode)

    def display_image(self, frame, mode):

        height, width, channels = frame.shape

        bytes_per_line = channels * width

        current_time = time.perf_counter()

        time_diff = current_time - self.prev_time

        instant_fps = (1 / time_diff if time_diff > 0 else 0)

        self.prev_time = current_time

        self.smoothed_fps = (
            self.alpha * instant_fps +
            (1 - self.alpha) * self.smoothed_fps
        )

        image = QImage(
            frame.data,
            width,
            height,
            bytes_per_line,
            QImage.Format_RGB888
        ).copy()

        self.current_pixmap = QPixmap.fromImage(image)

        self.show_camera_image()

        resolution = f"{width} x {height}"
        fps = int(self.smoothed_fps)

        self.system_status.setText("System: Online")

        self.systemOnlineOfflineLabel.setText("Online")

        self.cameraStatusLabel.setText("Running")

        self.cameraResolutionLabel.setText(resolution)

        self.cameraFPSLabel.setText(str(fps))

        self.resolutionLabel.setText(f"Resolution: {resolution}")

        self.fpsLabel.setText(f"FPS: {fps}")

        self.currentModeLabel.setText(mode)

    def show_camera_image(self):

        if self.current_pixmap is None:
            return

        size = self.cameraLabel.size()

        scaled = self.current_pixmap.scaled(
            size,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.cameraLabel.setPixmap(scaled)

    def change_mode(self, mode):

        self.currentModeLabel.setText(mode)

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.show_camera_image()

    def closeEvent(self, event):

        self.timer.stop()

        if self.camera is not None:

            self.camera.release()
            self.camera = None

        self.camera_active = False

        with open(STATUS_FILE, "w") as file:
            file.write("stopped")

        event.accept()


app = QApplication(sys.argv)

window = MainWindow()
window.showMaximized()

with open(STATUS_FILE, "w") as file:
    file.write("started")

sys.exit(app.exec())
