import sys
import os

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QProgressBar
)



if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def resource_path(relative_path):
    return os.path.join(BASE_DIR, relative_path)


STATUS_FILE = resource_path("visionlab_status.txt")
ICON_PATH = resource_path("assets/logo.ico")


class SplashScreen(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("VisionLab")
        self.setFixedSize(420, 230)
        self.setWindowIcon(QIcon(ICON_PATH))

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)

        self.setStyleSheet("""
            QWidget {
                background-color: #FFFFFF;
                color: #000;
            }

            QLabel {
                color: #000;
            }

            QProgressBar {
                background-color: #FFFFFF;
                border: 1px solid #000;
                height: 3px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #000;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 30, 35, 25)
        layout.setSpacing(12)

        layout.addStretch()

        title = QLabel("VisionLab")
        title.setFont(QFont("Segoe UI", 27, QFont.Bold))

        layout.addWidget(title)

        subtitle = QLabel("COMPUTER VISION SYSTEMS")

        subtitle.setFont(QFont("Consolas", 9))

        layout.addWidget(subtitle)

        layout.addSpacing(18)

        self.status_label = QLabel("Initializing application...")

        self.status_label.setFont(QFont("Consolas", 9))

        layout.addWidget(self.status_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)

        layout.addWidget(self.progress)

        layout.addStretch()

        version = QLabel("VERSION 1.4.0")
        version.setFont(QFont("Consolas", 8))

        version.setAlignment(Qt.AlignRight)

        layout.addWidget(version)

        self.check_timer = QTimer(self)
        self.check_timer.timeout.connect(self.check_status)

        self.check_timer.start(150)

    def check_status(self):

        if not os.path.exists(STATUS_FILE):
            return

        try:
            with open(STATUS_FILE, "r") as file:
                status = file.read().strip()

            if status == "started":
                self.close()

            elif status == "stopped":
                self.status_label.setText("Application stopped.")

        except OSError:
            pass


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = SplashScreen()

    window.show()

    screen = app.primaryScreen().availableGeometry()

    window.move(
        (screen.width() - window.width()) // 2,
        (screen.height() - window.height()) // 2
    )

    sys.exit(app.exec())
