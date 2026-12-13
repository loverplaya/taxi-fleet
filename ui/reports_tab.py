from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QDateEdit, QHBoxLayout, QPushButton, QWidget

from services import report_service
from ui.common import add_field, fill_table, format_money, guarded, make_panel, make_table


class ReportsTab(QWidget):
    def __init__(self, role: str, parent=None):
        super().__init__(parent)
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 12, 0, 0)
        root.setSpacing(28)
        root.addWidget(self._build_params_panel())
        root.addWidget(self._build_stats_panel(), 1)

    def _build_params_panel(self) -> QWidget:
        panel, layout, _ = make_panel("Параметры отчета", width=360)

        today = QDate.currentDate()
        self.date_from = self._make_date_edit(QDate(today.year(), today.month(), 1))
        self.date_to = self._make_date_edit(today)
        add_field(layout, "Дата с", self.date_from)
        add_field(layout, "Дата по", self.date_to)
        layout.addStretch(1)

        build_button = QPushButton("Сформировать")
        build_button.setObjectName("accent")
        build_button.clicked.connect(self._on_build)
        layout.addWidget(build_button)
        return panel

    def _build_stats_panel(self) -> QWidget:
        panel, layout, _ = make_panel("Статистика за период")
        self.table = make_table(["Период", "Количество заказов", "Выручка"])
        layout.addWidget(self.table, 1)
        return panel

    @staticmethod
    def _make_date_edit(value: QDate) -> QDateEdit:
        edit = QDateEdit(value)
        edit.setCalendarPopup(True)
        edit.setDisplayFormat("dd.MM.yyyy")
        return edit

    def refresh(self) -> None:
        """Отчёт формируется по кнопке, при открытии вкладки ничего не загружается"""

    @guarded
    def _on_build(self) -> None:
        report = report_service.build_report(
            self.date_from.date().toPyDate(),
            self.date_to.date().toPyDate(),
        )
        period = f"{report.date_from:%d.%m.%Y} - {report.date_to:%d.%m.%Y}"
        fill_table(
            self.table,
            [[period, report.orders_count, f"{format_money(report.revenue)} руб."]],
        )
