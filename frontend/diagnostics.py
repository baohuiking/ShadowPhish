# frontend/diagnostics.py
"""启动期诊断：让后端子进程的错误可见。

后端以独立子进程启动、父进程随即退出，因此任何未捕获异常都只表现为
"窗口没出现"，控制台不会留下任何线索。本模块负责两件事：

1. 强制 stdout / stderr 使用 UTF-8，避免状态文本里的 ✅ 之类非 ASCII 字符
   在 GBK 控制台下抛出 UnicodeEncodeError，把真正的异常信息顶掉；
2. 安装全局 excepthook，把异常完整写入 logs/shadowphish-error.log，
   并在 GUI 可用时弹出对话框提示。
"""

import os
import sys
import traceback
from datetime import datetime

LOG_FILE = os.path.join("logs", "shadowphish-error.log")


def setup_console_encoding():
    """把标准输出切到 UTF-8，失败时静默跳过。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def log_exception(exc_type, exc_value, exc_tb):
    """把异常格式化后写入日志文件，返回格式化文本。"""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    text = "\n".join([
        "=" * 70,
        "[%s] ShadowPhish 未捕获异常 / Unhandled exception" % stamp,
        "".join(traceback.format_exception(exc_type, exc_value, exc_tb)),
        "",
    ])
    try:
        log_dir = os.path.dirname(LOG_FILE)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass
    return text


def install_excepthook():
    """接管 sys.excepthook：落盘 + 弹窗，再交回默认处理。"""

    def hook(exc_type, exc_value, exc_tb):
        text = log_exception(exc_type, exc_value, exc_tb)
        try:
            sys.stderr.write(text)
            sys.stderr.flush()
        except Exception:
            pass

        try:
            from PySide2.QtWidgets import QApplication, QMessageBox
            if QApplication.instance() is not None:
                QMessageBox.critical(
                    None,
                    "ShadowPhish Error",
                    "发生未捕获异常，详情已写入：\n%s\n\n%s: %s"
                    % (os.path.abspath(LOG_FILE), exc_type.__name__, exc_value),
                )
        except Exception:
            pass

        return sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = hook


def startup_guard():
    """在主入口最先调用：控制台编码 + 全局异常捕获。"""
    setup_console_encoding()
    install_excepthook()
