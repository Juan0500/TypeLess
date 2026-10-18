import os
from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication

from typeless.adapters import (
    PynputKeyboardCapture,
    WindowsGlobalHotkey,
    WindowsTextInjector,
)
from typeless.application import TypeLessApplication
from typeless.application.library import FragmentLibrary
from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.domain import CaptureSession
from typeless.ui import MainWindow


def main() -> int:
    qt_application = QApplication(sys.argv)
    qt_application.setApplicationName("TypeLess")
    qt_application.setOrganizationName("TypeLess")

    application = TypeLessApplication(
        session=CaptureSession(),
        capture=PynputKeyboardCapture(),
        injector=WindowsTextInjector(),
        hotkey=WindowsGlobalHotkey(),
        library=FragmentLibrary(SqliteFragmentRepository(
            Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
            / "TypeLess" / "fragments.sqlite3",
            WindowsDataProtector(),
        )),
    )
    window = MainWindow(application)
    window.show()
    application.start_services()
    qt_application.aboutToQuit.connect(application.shutdown)
    try:
        return qt_application.exec()
    finally:
        application.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())

