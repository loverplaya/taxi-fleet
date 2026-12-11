from constants import (
    CAR_IN_REPAIR,
    CAR_ON_LINE,
    CAR_WRITTEN_OFF,
    DRIVER_BUSY,
    DRIVER_FREE,
    ORDER_ACCEPTED,
    ORDER_CANCELED,
    ORDER_DONE,
)

ORDER_STATUS_COLORS = {
    ORDER_ACCEPTED: "#90caf9",
    ORDER_DONE: "#a5d6a7",
    ORDER_CANCELED: "#ffb74d",
}
DRIVER_STATUS_COLORS = {
    DRIVER_FREE: "#a5d6a7",
    DRIVER_BUSY: "#90caf9",
}
CAR_STATUS_COLORS = {
    CAR_ON_LINE: "#a5d6a7",
    CAR_IN_REPAIR: "#ffb74d",
    CAR_WRITTEN_OFF: "#e0e0e0",
}

APP_STYLE = """
QWidget { color: #111111; font-size: 14px; }
QWidget#root { background: #ffffff; }
QWidget#authPage, QWidget#workspace { background: #e1e7f0; }
QWidget#workspace { background: #ffffff; }

QLabel#header {
    background: #757575; color: #ffffff;
    font-size: 26px; padding: 10px 14px;
}
QWidget#topBar { background: #ffffff; }

QPushButton#tabButton {
    background: #ececec; border: 1px solid #333333;
    padding: 6px 20px; color: #111111;
}
QPushButton#tabButton:hover { background: #dcdcdc; }
QPushButton#tabButton:checked { background: #17b3c4; }

QPushButton#roleBadge {
    background: #d9d9d9; border: none; padding: 7px 28px; color: #111111;
}
QPushButton#roleBadge:hover { background: #c8c8c8; }

QFrame#panel { background: #d9d9d9; }
QLabel#panelTitle { font-size: 24px; padding-bottom: 6px; }

QPushButton#accent {
    background: #b78593; color: #ffffff; border: none;
    font-size: 19px; padding: 14px;
}
QPushButton#accent:hover { background: #a3707e; }
QPushButton#accent:disabled { background: #cfbac0; color: #f3f3f3; }

QPushButton#secondary {
    background: #ececec; border: 1px solid #888888; padding: 7px;
}
QPushButton#secondary:hover { background: #dedede; }

QFrame#card { background: #ffffff; border-radius: 8px; }
QLabel#cardTitle { font-size: 22px; font-weight: bold; }
QLabel#errorLabel { color: #c62828; }

QPushButton#roleButton {
    background: #cbd5e3; border: none; border-radius: 8px;
    font-size: 21px; padding: 8px;
}
QPushButton#roleButton:hover { background: #b7c4d8; }

QPushButton#primaryButton {
    background: #5b8def; color: #ffffff; border: none;
    border-radius: 6px; font-size: 18px; padding: 8px;
}
QPushButton#primaryButton:hover { background: #4a7bdc; }

QLineEdit, QComboBox, QDateEdit {
    background: #ffffff; border: 1px solid #b5b5b5;
    padding: 5px; min-height: 22px;
}
QLineEdit:read-only { background: #ececec; }
QComboBox QAbstractItemView {
    background: #ffffff; color: #111111;
    selection-background-color: #17b3c4; selection-color: #111111;
}

QTableWidget {
    background: #d9d9d9; gridline-color: #222222;
    border: 1px solid #222222; selection-background-color: #17b3c4;
    selection-color: #111111;
}
QHeaderView::section {
    background: #757575; color: #ffffff;
    padding: 5px; border: 1px solid #222222;
}

QMessageBox, QDialog { background: #f5f5f5; }
QMessageBox QPushButton { min-width: 80px; padding: 5px 12px; }
"""
