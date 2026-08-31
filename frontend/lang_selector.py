from PySide2.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox
from PySide2.QtCore import Qt, QTimer
import subprocess
import sys
import os

from frontend.splash_screen import ShadowPhishSplash  # Splash principal


class LanguageSelector(QWidget):
    def __init__(self, app):
        super().__init__()
        self.setWindowTitle("Select Language")
        self.setFixedSize(400, 200)
        self.app = app

        layout = QVBoxLayout()
        self.label = QLabel("Selecione o idioma / Select your language")
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        self.pt_btn = QPushButton("Português 🇧🇷")
        self.pt_btn.clicked.connect(self.start_portuguese)
        layout.addWidget(self.pt_btn)

        self.en_btn = QPushButton("English 🇺🇸")
        self.en_btn.clicked.connect(self.start_english)
        layout.addWidget(self.en_btn)

        self.setLayout(layout)

    def start_portuguese(self):
        self.start_app("ShadowPhish-PTBR.py")

    def start_english(self):
        self.start_app("ShadowPhish-EN.py")

    def start_app(self, filename):
        splash = ShadowPhishSplash()
        splash.show()

        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        full_path = os.path.join(base_dir, "backend", filename)

        if not os.path.exists(full_path):
            QMessageBox.critical(self, "Error", "Backend script not found:\n" + full_path)
            splash.close()
            return

        # 子进程的工作目录必须与仓库根目录一致。后端大量使用相对路径
        # （.sites / outputs / payloads / sim_ransomware），若沿用启动
        # main.py 时的目录，这些路径会全部落空，且失败时看不到任何提示。
        log_dir = os.path.join(base_dir, "logs")
        try:
            os.makedirs(log_dir, exist_ok=True)
            log_file = open(os.path.join(log_dir, "backend-launch.log"), "a", encoding="utf-8")
        except Exception:
            log_file = subprocess.DEVNULL

        def launch():
            subprocess.Popen(
                [sys.executable, full_path],
                cwd=base_dir,
                stdout=log_file,
                stderr=subprocess.STDOUT,
            )

        QTimer.singleShot(1500, launch)
        QTimer.singleShot(1800, lambda: (splash.close(), self.close(), self.app.quit()))
