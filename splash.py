import sys
import os

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication, QWidget, QLabel


STATUS_FILE = "visionlab_status.txt"
BACKGROUND = "assets/splash-bg.png"


class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.FramelessWindowHint
        )

        self.setFixedSize(700, 400)

        self.background = QLabel(self)
        self.background.setGeometry(0, 0, 700, 400)

        pixmap = QPixmap(BACKGROUND)
        self.background.setPixmap(pixmap.scaled(700, 400, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))

        self.background.lower()

        self.checkTimer = QTimer()
        self.checkTimer.timeout.connect(self.check_status)
        self.checkTimer.start(100)

    def check_status(self):
        if not os.path.exists(STATUS_FILE):
            return

        with open(STATUS_FILE, "r") as file:
            status = file.read().strip()

        if status == "started":
            self.close()


app = QApplication(sys.argv)

window = SplashScreen()
window.show()

sys.exit(app.exec())