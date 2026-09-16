import sys
import cv2
import time
import subprocess
import os

with open("visionlab_status.txt", "w") as file:
    file.write("starting")

BACKGROUND = "assets/main-bg.png"

subprocess.Popen([sys.executable, "splash.py"])

from ultralytics import YOLO

from PySide6.QtCore import QTimer, Qt, QFileSystemWatcher
from PySide6.QtGui import QImage, QPixmap, QPainter, QPainterPath, QIcon, QFontDatabase
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QComboBox,
    QFrame
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        font_id = QFontDatabase.addApplicationFont("assets/fonts/Aileron-Regular.otf")
        font_id = QFontDatabase.addApplicationFont("assets/fonts/Goldman-Regular.ttf")

        self.prev_time = time.time()
        self.smoothed_fps = 0.0

        self.model = YOLO("yolo26n.pt")

        self.camera = cv2.VideoCapture(0) #Change to 1 to use external camera
        self.timer = QTimer()
        self.timer.timeout.connect(self.updateFrame)

        self.setWindowTitle("VisionLab")
        self.resize(1920, 1040)

        self.background = QLabel(self)
        self.background.setGeometry(self.rect())
        pixmap = QPixmap(BACKGROUND)
        self.background.setPixmap(pixmap)
        self.background.setScaledContents(True)
        self.background.lower()

        self.setWindowIcon(QIcon("assets/logo.png"))

        self.cameraLabel = QLabel("CAMERA IS OFF")
        self.cameraLabel.setObjectName("cameraLabel")
        self.cameraLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cameraLabel.setContentsMargins(0, 0, 0, 0)
        self.cameraLabel.setScaledContents(False)


        self.frame_holder = QFrame()
        self.frame_holder.setObjectName("frame_holder")


        self.headingLabel = QLabel("VisionLab")
        self.headingLabel.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.headingLabel.setObjectName("headingLabel")

        self.compVisionLabel = QLabel("WHERE VISION MEETS INTELLIGENCE")
        self.compVisionLabel.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.compVisionLabel.setObjectName("compVisionLabel")

        self.systemInfo_panel = QWidget()
        self.systemInfo_panel.setObjectName("systemInfo_panel")
        self.systemInfo_panel.setFixedWidth(350)
        self.systemInfoPanelHeading = QLabel("SYSTEM INFO")
        self.systemInfoPanelHeading.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 20px; font-family: 'Aileron';")

        self.systemOnlineOfflineLabel = QLabel("\u2b24 System Offline")
        self.systemOnlineOfflineLabel.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.systemOnlineOfflineLabel.setObjectName("systemOnlineOfflineLabel")

        self.cameraStatusLabel = QLabel(f'Camera:{"&nbsp;" * 55}<span style="color: red; font-weight: bold;">STOPED</span>')
        self.cameraStatusLabel.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.cameraStatusLabel.setObjectName("systemInfoPannelSubInfo")

        self.cameraResolutionLabel = QLabel(f'Resolution:{" " * 59}NA')
        self.cameraResolutionLabel.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.cameraResolutionLabel.setObjectName("systemInfoPannelSubInfo")

        self.cameraFPSLabel = QLabel(f'FPS:{" " * 71}NA')
        self.cameraFPSLabel.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.cameraFPSLabel.setObjectName("systemInfoPannelSubInfo")

        self.visionMode_panel = QWidget()
        self.visionMode_panel.setObjectName("visionMode_panel")
        self.visionMode_panel.setFixedWidth(350)

        self.visionModePanelHeading = QLabel("VISION MODE")
        self.visionModePanelHeading.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 20px; font-family: 'Aileron';")
        
        self.modeBox = QComboBox()
        self.modeBox.setObjectName("modeBox")
        self.modeBox.addItem("Normal")
        self.modeBox.addItem("Grayscale")
        self.modeBox.addItem("Edges")

        self.information_panel = QWidget()
        self.information_panel.setObjectName("information_panel")
        self.information_panel.setFixedWidth(350)
        
        self.informationPanelHeading = QLabel("INFORMATION")
        self.informationPanelHeading.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 20px; font-family: 'Aileron';")

        self.currentModeLabel = QLabel(f'Current Mode:{" " * 43}Normal')
        self.currentModeLabel.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.currentModeLabel.setObjectName("systemInfoPannelSubInfo")

        self.startBtn = QPushButton("   START SYSTEM")
        self.startBtn.setObjectName("startBtn")
        self.startBtn.clicked.connect(self.start_camera)

        self.stopBtn = QPushButton("STOP SYSTEM")
        self.stopBtn.setObjectName("stopBtn")
        self.stopBtn.clicked.connect(self.stop_camera)
        self.stopBtn.hide()

        self.visionlabversionText = QLabel("VisionLab v1.3.0")
        self.visionlabversionText.setStyleSheet("color: #fbf9f3; font-size: 14px")
        self.visionlabversionText.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.visionlabAuthorText = QLabel(" * This project is in active development, so the screenshots & videos provided in the README may vary from the actual product.")
        self.visionlabAuthorText.setStyleSheet("color: #fbf9f3; font-size: 14px")
        self.visionlabAuthorText.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.side_panel = QWidget()
        self.side_panel.setObjectName("sidePanel")
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.bottomBar_panel = QWidget()
        self.bottomBar_panel.setObjectName("bottomBar_panel")

        bottomBar_layout = QHBoxLayout(self.bottomBar_panel)
        bottomBar_layout.addWidget(self.visionlabAuthorText)
        bottomBar_layout.addWidget(self.visionlabversionText)
        

        frameSidePanelLayoutHolder_layout = QHBoxLayout()
        frameSidePanelLayoutHolder_layout.setContentsMargins(20, 0, 20, 0)
        frameSidePanelLayoutHolder_layout.addWidget(self.frame_holder, stretch=68)
        frameSidePanelLayoutHolder_layout.addWidget(self.side_panel, stretch=32)

        main_layout.addLayout(frameSidePanelLayoutHolder_layout, stretch=95)
        main_layout.addWidget(self.bottomBar_panel, stretch=5)

        frame_layout = QVBoxLayout(self.frame_holder)
        frame_layout.setContentsMargins(2, 0, 2, 0)
        frame_layout.addWidget(self.cameraLabel)

        systemInfo_layout = QVBoxLayout(self.systemInfo_panel)
        systemInfo_layout.addWidget(self.systemInfoPanelHeading)
        systemInfo_layout.addWidget(self.systemOnlineOfflineLabel)
        systemInfo_layout.addWidget(self.cameraStatusLabel)
        systemInfo_layout.addWidget(self.cameraResolutionLabel)
        systemInfo_layout.addWidget(self.cameraFPSLabel)

        visionModePanel_layout = QVBoxLayout(self.visionMode_panel)
        visionModePanel_layout.addWidget(self.visionModePanelHeading)
        visionModePanel_layout.setSpacing(12)
        visionModePanel_layout.addWidget(self.modeBox)

        informationPanel_layout = QVBoxLayout(self.information_panel)
        informationPanel_layout.addWidget(self.informationPanelHeading)
        informationPanel_layout.addWidget(self.currentModeLabel)
        
        side_layout = QVBoxLayout(self.side_panel)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        side_layout.setContentsMargins(0, 35, 0, 35)
        side_layout.setSpacing(0)
        side_layout.addWidget(self.headingLabel)
        side_layout.addWidget(self.compVisionLabel)
        side_layout.addStretch(1)
        side_layout.addWidget(self.systemInfo_panel)
        side_layout.addStretch(1)
        side_layout.addWidget(self.visionMode_panel)
        side_layout.addStretch(1)
        side_layout.addWidget(self.information_panel)
        side_layout.addStretch(1)
        side_layout.addWidget(self.startBtn)
        side_layout.addWidget(self.stopBtn)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def start_camera(self):

        self.cameraLabel.setText("Camera is starting...")
        self.systemOnlineOfflineLabel.setText("\u2b24 System is Starting")
        self.systemOnlineOfflineLabel.setStyleSheet("color: green")
        self.cameraStatusLabel.setText(f'Camera:{"&nbsp;" * 45}<span style="color: green; font-weight: bold;">STARTING...</span>')
        self.startBtn.hide()
        self.stopBtn.show()

        QApplication.processEvents()

        if not self.camera.isOpened():
            self.camera.open(0)

        self.timer.start(1)

    def stop_camera(self):
        self.timer.stop()
        self.camera.release()
        self.cameraLabel.setText("Camera is off")
        self.systemOnlineOfflineLabel.setText("\u2b24 System Offline")
        self.systemOnlineOfflineLabel.setStyleSheet("color: red")
        self.cameraStatusLabel.setText(f'Camera:{"&nbsp;" * 55}<span style="color: red; font-weight: bold;">STOPED</span>')
        self.cameraResolutionLabel.setText(f'Resolution:{" " * 59}NA')
        self.cameraFPSLabel.setText(f'FPS:{" " * 71}NA')
        self.startBtn.show()
        self.stopBtn.hide()
    
    def updateFrame(self):

        mode = self.modeBox.currentText()

        success, frame = self.camera.read()
        
        if not success:
            return

        frame = cv2.flip(frame, 1)

        results = self.model(frame, conf=0.40, verbose=False)
        frame = results[0].plot()
        
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        if mode == "Normal":
            pass
        elif mode == "Grayscale":
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
        elif mode == "Edges":
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
            frame = cv2.Canny(frame, 100, 200)
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)

        self.display_image(frame, mode)

    def display_image(self, frame, mode):
        height, width, channels = frame.shape
        bytes_per_line = channels * width

        current_time = time.time()
        time_diff = current_time - self.prev_time
        instant_fps = 1 / time_diff if time_diff > 0 else 0
        self.prev_time = current_time
        alpha = 0.1 
        self.smoothed_fps = (alpha * instant_fps) + ((1 - alpha) * self.smoothed_fps)

        image = QImage(
            frame.data,
            width,
            height,
            bytes_per_line,
            QImage.Format_RGB888
        )

        pixmap = QPixmap.fromImage(image)

        scaled_pixmap = pixmap.scaled(
            self.cameraLabel.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
            Qt.AlignmentFlag.AlignCenter
        )

        rounded_pixmap = QPixmap(scaled_pixmap.size())
        rounded_pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(rounded_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(0, 0, scaled_pixmap.width(), scaled_pixmap.height(), 5, 5)
        
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, scaled_pixmap)
        painter.end()

        self.cameraLabel.setPixmap(rounded_pixmap)
        self.systemOnlineOfflineLabel.setText("\u2b24 System Online")
        self.systemOnlineOfflineLabel.setStyleSheet("color: green")
        self.cameraStatusLabel.setText(f'Camera:{"&nbsp;" * 50}<span style="color: green; font-weight: bold;">RUNNING</span>')
        self.cameraResolutionLabel.setText(f"Resolution:{' ' * 47}{width} × {height}")
        self.cameraFPSLabel.setText(f'FPS:{" " * 71}{int(self.smoothed_fps)}')
        self.currentModeLabel.setText(f'Current Mode:{" " * 43}{mode}')
        self.cameraLabel.setContentsMargins(0, 0, 0, 0)

    def closeEvent(self, event):
        self.timer.stop()
        self.camera.release()
        with open("visionlab_status.txt", "w") as file:
            file.write("stoped")
        event.accept()

    def resizeEvent(self, event):
        self.background.setGeometry(self.rect())
        super().resizeEvent(event)
        
with open("style.qss", "r") as file:
    stylesheet = file.read()

app = QApplication(sys.argv)
app.setStyleSheet(stylesheet)

window = MainWindow()
window.showMaximized()

with open("visionlab_status.txt", "w") as file:
    file.write("started")

sys.exit(app.exec())
