# frontend/theme.py
"""ShadowPhish 深色主题。

同时提供 Qt Style Sheet 与 QPalette，并通过 Fusion 样式强制生效——
在 Windows 默认样式 (windowsvista) 下，仅设置 QPalette 对多数控件无效，
这是原版界面看起来仍是浅色的根本原因。
"""

DARK_QSS = """
QWidget {
    background-color: #14161A;
    color: #E6E8EB;
    font-family: "Segoe UI", "Microsoft YaHei", "PingFang SC", sans-serif;
    font-size: 13px;
}

QMainWindow, QDialog, QMessageBox {
    background-color: #14161A;
}

QTabWidget::pane {
    border: 1px solid #2C313A;
    border-radius: 8px;
    background-color: #171A20;
    top: -1px;
}

QTabBar::tab {
    background-color: #1C1F26;
    color: #9AA4B2;
    border: 1px solid #2C313A;
    padding: 7px 14px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}

QTabBar::tab:selected {
    background-color: #242832;
    color: #00FF96;
    border-bottom-color: #242832;
}

QTabBar::tab:hover:!selected {
    background-color: #22262F;
    color: #E6E8EB;
}

QLabel {
    background-color: transparent;
    color: #E6E8EB;
    padding: 3px 0;
}

QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #0F1115;
    color: #E6E8EB;
    border: 1px solid #2C313A;
    border-radius: 6px;
    padding: 6px 8px;
    selection-background-color: #00D98A;
    selection-color: #0F1115;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #00D98A;
}

QPushButton {
    background-color: #242832;
    color: #E6E8EB;
    border: 1px solid #333945;
    border-radius: 6px;
    padding: 7px 14px;
}

QPushButton:hover {
    background-color: #2E333F;
    border-color: #00D98A;
}

QPushButton:pressed {
    background-color: #1A1D24;
}

QPushButton:disabled {
    background-color: #1A1D24;
    color: #5C6470;
    border-color: #262A33;
}

QComboBox {
    background-color: #0F1115;
    color: #E6E8EB;
    border: 1px solid #2C313A;
    border-radius: 6px;
    padding: 6px 10px;
    min-height: 18px;
}

QComboBox:hover, QComboBox:focus {
    border-color: #00D98A;
}

QComboBox::drop-down {
    border: none;
    width: 20px;
}

QComboBox QAbstractItemView {
    background-color: #1C1F26;
    color: #E6E8EB;
    border: 1px solid #2C313A;
    selection-background-color: #00D98A;
    selection-color: #0F1115;
}

QCheckBox {
    background-color: transparent;
    color: #E6E8EB;
    spacing: 8px;
    padding: 3px 0;
}

QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border: 1px solid #3A4150;
    border-radius: 4px;
    background-color: #0F1115;
}

QCheckBox::indicator:checked {
    background-color: #00D98A;
    border-color: #00D98A;
}

QScrollBar:vertical {
    background-color: #14161A;
    width: 12px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #333945;
    border-radius: 6px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background-color: #454D5C;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #14161A;
    height: 12px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background-color: #333945;
    border-radius: 6px;
    min-width: 24px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #454D5C;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

QToolTip {
    background-color: #1C1F26;
    color: #E6E8EB;
    border: 1px solid #2C313A;
    padding: 3px 6px;
}

QStatusBar {
    background-color: #171A20;
    color: #9AA4B2;
}

QMenuBar {
    background-color: #171A20;
    color: #E6E8EB;
}

QMenuBar::item:selected {
    background-color: #242832;
}

QMenu {
    background-color: #1C1F26;
    color: #E6E8EB;
    border: 1px solid #2C313A;
}

QMenu::item:selected {
    background-color: #242832;
}
"""


def dark_palette():
    """返回与主配色一致的 QPalette，用于兜底未受 QSS 覆盖的控件。"""
    from PySide2.QtGui import QPalette, QColor
    from PySide2.QtCore import Qt

    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(20, 22, 26))
    palette.setColor(QPalette.WindowText, QColor(230, 232, 235))
    palette.setColor(QPalette.Base, QColor(15, 17, 21))
    palette.setColor(QPalette.AlternateBase, QColor(28, 31, 38))
    palette.setColor(QPalette.ToolTipBase, QColor(28, 31, 38))
    palette.setColor(QPalette.ToolTipText, QColor(230, 232, 235))
    palette.setColor(QPalette.Text, QColor(230, 232, 235))
    palette.setColor(QPalette.Button, QColor(36, 40, 50))
    palette.setColor(QPalette.ButtonText, QColor(230, 232, 235))
    palette.setColor(QPalette.BrightText, QColor(255, 90, 90))
    palette.setColor(QPalette.Link, QColor(0, 217, 138))
    palette.setColor(QPalette.Highlight, QColor(0, 217, 138))
    palette.setColor(QPalette.HighlightedText, QColor(15, 17, 21))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(92, 100, 112))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(92, 100, 112))
    palette.setColor(QPalette.PlaceholderText, QColor(120, 130, 145))
    return palette


def apply_dark_theme(app):
    """把深色主题应用到整个 QApplication，可重复调用。"""
    app.setStyle("Fusion")
    app.setPalette(dark_palette())
    app.setStyleSheet(DARK_QSS)
    return app
