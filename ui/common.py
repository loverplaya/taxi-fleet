import functools
from datetime import datetime
from decimal import Decimal

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHeaderView,
    QLabel,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from errors import AppError, ValidationError


# Диалогоговые окна

def show_error(parent, text: str) -> None:
    QMessageBox.warning(parent, "Ошибка", text)


def show_info(parent, text: str) -> None:
    QMessageBox.information(parent, "Сообщение", text)


def confirm(parent, text: str) -> bool:
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle("Подтверждение")
    box.setText(text)
    yes = box.addButton("Да", QMessageBox.ButtonRole.YesRole)
    no = box.addButton("Нет", QMessageBox.ButtonRole.NoRole)
    box.setDefaultButton(no)
    box.exec()
    return box.clickedButton() is yes


def guarded(func):
    @functools.wraps(func)
    def wrapper(self, *_signal_args):
        try:
            return func(self)
        except AppError as exc:
            show_error(self, str(exc))
        except Exception as exc:  # непредвиденная ошибка не должна закрывать программу
            show_error(self, f"Непредвиденная ошибка: {exc}")

    return wrapper


# Форматирование

def format_money(value) -> str:
    quantized = Decimal(value).quantize(Decimal("0.01"))
    return f"{quantized:,.2f}".replace(",", "\u00a0").replace(".", ",")


def format_datetime(value: datetime) -> str:
    return value.strftime("%d.%m.%Y %H:%M")


# Панели и поля

def make_panel(title: str, width: int | None = None):
    frame = QFrame()
    frame.setObjectName("panel")
    if width:
        frame.setFixedWidth(width)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(24, 16, 24, 24)
    layout.setSpacing(6)
    title_label = QLabel(title)
    title_label.setObjectName("panelTitle")
    title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    title_label.setWordWrap(True)
    layout.addWidget(title_label)
    return frame, layout, title_label


def add_field(layout, caption: str, widget: QWidget) -> None:
    label = QLabel(caption)
    layout.addSpacing(6)
    layout.addWidget(label)
    layout.addWidget(widget)


# Таблицы

def make_table(headers: list[str]) -> QTableWidget:
    table = QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(34)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.horizontalHeader().setHighlightSections(False)
    return table


def fill_table(table: QTableWidget, rows: list[list], ids: list | None = None,
               status_col: int | None = None, colors: dict | None = None) -> None:
    table.clearSelection()
    table.setRowCount(0)
    table.setRowCount(len(rows))
    for row_index, values in enumerate(rows):
        for col_index, value in enumerate(values):
            item = QTableWidgetItem(str(value))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if col_index == 0 and ids is not None:
                item.setData(Qt.ItemDataRole.UserRole, ids[row_index])
            if col_index == status_col and colors and value in colors:
                item.setBackground(QBrush(QColor(colors[value])))
                item.setForeground(QBrush(QColor("#111111")))
            table.setItem(row_index, col_index, item)


def selected_id(table: QTableWidget):
    rows = table.selectionModel().selectedRows()
    if not rows:
        return None
    item = table.item(rows[0].row(), 0)
    return item.data(Qt.ItemDataRole.UserRole) if item else None


def require_selected(table: QTableWidget, what: str):
    record_id = selected_id(table)
    if record_id is None:
        raise ValidationError(f"Выберите {what} в таблице.")
    return record_id
