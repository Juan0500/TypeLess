import sys

from PySide6.QtWidgets import QApplication

from typeless.adapters import (
    PynputGlobalHotkey,
    PynputKeyboardCapture,
    PynputTextInjector,
)
from typeless.application import TypeLessApplication
from typeless.domain import CaptureSession
from typeless.ui import MainWindow


def main() -> int:
    qt_application = QApplication(sys.argv)
    qt_application.setApplicationName("TypeLess")
    qt_application.setOrganizationName("TypeLess")

    application = TypeLessApplication(
        session=CaptureSession(),
        capture=PynputKeyboardCapture(),
        injector=PynputTextInjector(),
        hotkey=PynputGlobalHotkey(),
    )
    window = MainWindow(application)
    window.show()
    application.start_services()
    return qt_application.exec()


if __name__ == "__main__":
    raise SystemExit(main())

