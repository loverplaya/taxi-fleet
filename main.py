import sys
import traceback

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMessageBox

from config import ConfigError, load_settings
from database import connection, init_db
from errors import AppError
from ui.main_window import MainWindow
from ui.styles import APP_STYLE


def _excepthook(exc_type, exc_value, exc_tb) -> None:
    # Непредвиденная ошибка не должна приводить к аварийному завершению
    traceback.print_exception(exc_type, exc_value, exc_tb)
    if QApplication.instance() is not None:
        QMessageBox.critical(None, "Непредвиденная ошибка", f"Произошла ошибка: {exc_value}")


def _prepare_database() -> bool:
    while True:
        try:
            init_db.initialize()
            return True
        except AppError as exc:
            box = QMessageBox()
            box.setIcon(QMessageBox.Icon.Critical)
            box.setWindowTitle("Ошибка базы данных")
            box.setText(str(exc))
            retry = box.addButton("Повторить", QMessageBox.ButtonRole.AcceptRole)
            box.addButton("Выход", QMessageBox.ButtonRole.RejectRole)
            box.exec()
            if box.clickedButton() is not retry:
                return False


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Информационная система таксопарка")
    app.setStyle("Fusion")
    hints = app.styleHints()
    if hasattr(hints, "setColorScheme"):
        hints.setColorScheme(Qt.ColorScheme.Light)
    app.setStyleSheet(APP_STYLE)
    sys.excepthook = _excepthook

    try:
        settings = load_settings()
    except ConfigError as exc:
        QMessageBox.critical(None, "Ошибка настроек", str(exc))
        return 1

    connection.configure(settings)
    if not _prepare_database():
        return 1

    window = MainWindow(settings.admin_password)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
