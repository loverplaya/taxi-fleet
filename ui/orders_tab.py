from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QWidget,
)
from PyQt6.QtCore import Qt

from constants import ORDER_ACCEPTED
from errors import AppError, BusinessRuleError, ValidationError
from services import driver_service, order_service, permissions, pricing, tariff_service, validators
from ui.common import (
    add_field,
    confirm,
    fill_table,
    format_datetime,
    format_money,
    guarded,
    make_panel,
    make_table,
    require_selected,
    selected_id,
)
from ui.styles import ORDER_STATUS_COLORS

_HEADERS = ["Дата/Время", "Откуда", "Куда", "Тариф", "Стоимость", "Водитель", "Статус"]


class OrdersTab(QWidget):
    def __init__(self, role: str, parent=None):
        super().__init__(parent)
        self._can_manage = permissions.can_manage_orders(role)
        self._orders: dict[int, dict] = {}
        self._tariffs: dict[int, dict] = {}

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 12, 0, 0)
        root.setSpacing(28)
        if self._can_manage:
            root.addWidget(self._build_form_panel())
        root.addWidget(self._build_journal_panel(), 1)

    # построение интерфейса

    def _build_form_panel(self) -> QWidget:
        panel, layout, _ = make_panel("Новый заказ", width=360)

        self.pickup_edit = QLineEdit()
        self.pickup_edit.setMaxLength(200)
        self.pickup_edit.setPlaceholderText("Например, ул. Ленина, 10")
        self.dest_edit = QLineEdit()
        self.dest_edit.setMaxLength(200)
        self.dest_edit.setPlaceholderText("Например, ул. Ленина, 11")
        self.tariff_combo = QComboBox()
        self.distance_edit = QLineEdit()
        self.distance_edit.setPlaceholderText("Например, 5,5")
        self.distance_edit.setValidator(
            QRegularExpressionValidator(QRegularExpression(r"^\d{0,4}([.,]\d{0,2})?$"))
        )
        self.cost_edit = QLineEdit()
        self.cost_edit.setReadOnly(True)
        self.cost_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.driver_combo = QComboBox()

        add_field(layout, "Адрес отправления", self.pickup_edit)
        add_field(layout, "Адрес назначения", self.dest_edit)
        add_field(layout, "Тариф", self.tariff_combo)
        add_field(layout, "Расстояние (км.)", self.distance_edit)
        add_field(layout, "Стоимость (руб.)", self.cost_edit)
        add_field(layout, "Водитель", self.driver_combo)
        layout.addStretch(1)

        self.create_button = QPushButton("Создать заказ")
        self.create_button.setObjectName("accent")
        layout.addWidget(self.create_button)

        self.tariff_combo.currentIndexChanged.connect(self._update_cost)
        self.distance_edit.textChanged.connect(self._update_cost)
        self.create_button.clicked.connect(self._on_create)
        return panel

    def _build_journal_panel(self) -> QWidget:
        panel, layout, _ = make_panel("Журнал заказов")

        self.only_active = QCheckBox("Только активные (статус «Принят»)")
        self.only_active.toggled.connect(self.refresh)
        layout.addWidget(self.only_active)

        self.table = make_table(_HEADERS)
        layout.addWidget(self.table, 1)
        self.table.itemSelectionChanged.connect(self._update_buttons)

        if self._can_manage:
            buttons = QHBoxLayout()
            buttons.setSpacing(24)
            self.complete_button = QPushButton("Завершить поездку")
            self.cancel_button = QPushButton("Отменить заказ")
            for button in (self.complete_button, self.cancel_button):
                button.setObjectName("accent")
                buttons.addWidget(button)
            layout.addLayout(buttons)
            self.complete_button.clicked.connect(self._on_complete)
            self.cancel_button.clicked.connect(self._on_cancel)
            self._update_buttons()
        return panel

    # загрузка данных

    @guarded
    def refresh(self) -> None:
        self._load()

    def _load(self) -> None:
        orders = order_service.list_orders(self.only_active.isChecked())
        self._orders = {o["id"]: o for o in orders}
        rows = [
            [
                format_datetime(o["created_at"]),
                o["pickup_address"],
                o["dest_address"],
                o["tariff_name"],
                f"{format_money(o['cost'])} руб.",
                o["driver_name"],
                o["status"],
            ]
            for o in orders
        ]
        fill_table(self.table, rows, [o["id"] for o in orders], status_col=6, colors=ORDER_STATUS_COLORS)
        if self._can_manage:
            self._load_form_data()
            self._update_buttons()

    def _load_form_data(self) -> None:
        tariffs = tariff_service.list_tariffs()
        drivers = driver_service.list_free_drivers()

        prev_tariff = self.tariff_combo.currentData()
        prev_driver = self.driver_combo.currentData()

        self._tariffs = {t["id"]: t for t in tariffs}
        self.tariff_combo.blockSignals(True)
        self.tariff_combo.clear()
        for tariff in tariffs:
            self.tariff_combo.addItem(tariff["name"], tariff["id"])
        index = self.tariff_combo.findData(prev_tariff)
        self.tariff_combo.setCurrentIndex(index if index >= 0 else 0)
        self.tariff_combo.blockSignals(False)

        self.driver_combo.clear()
        for driver in drivers:
            self.driver_combo.addItem(driver["full_name"], driver["id"])
        if drivers:
            index = self.driver_combo.findData(prev_driver)
            self.driver_combo.setCurrentIndex(index if index >= 0 else 0)
        else:
            self.driver_combo.addItem("Нет свободных водителей", None)

        self._update_cost()

    # обработчики

    def _update_cost(self, *_args) -> None:
        tariff = self._tariffs.get(self.tariff_combo.currentData())
        if tariff is None:
            self.cost_edit.clear()
            return
        try:
            distance = validators.parse_distance(self.distance_edit.text())
        except ValidationError:
            self.cost_edit.clear()
            return
        cost = pricing.calculate_cost(tariff["base_rate"], tariff["price_per_km"], distance)
        self.cost_edit.setText(format_money(cost))

    def _update_buttons(self) -> None:
        if not self._can_manage:
            return
        order = self._orders.get(selected_id(self.table))
        active = order is not None and order["status"] == ORDER_ACCEPTED
        self.complete_button.setEnabled(active)
        self.cancel_button.setEnabled(active)

    @guarded
    def _on_create(self) -> None:
        try:
            order_service.create_order(
                self.pickup_edit.text(),
                self.dest_edit.text(),
                self.tariff_combo.currentData(),
                self.distance_edit.text(),
                self.driver_combo.currentData(),
            )
        except BusinessRuleError:
            self._reload_quietly()
            raise
        self.pickup_edit.clear()
        self.dest_edit.clear()
        self.distance_edit.clear()
        self._load()

    def _reload_quietly(self) -> None:
        try:
            self._load()
        except AppError:
            pass

    @guarded
    def _on_complete(self) -> None:
        order_id = require_selected(self.table, "заказ")
        if confirm(self, "Завершить поездку по выбранному заказу?"):
            order_service.complete_order(order_id)
            self._load()

    @guarded
    def _on_cancel(self) -> None:
        order_id = require_selected(self.table, "заказ")
        if confirm(self, "Отменить выбранный заказ?"):
            order_service.cancel_order(order_id)
            self._load()
