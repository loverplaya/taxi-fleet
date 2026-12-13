from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit, QPushButton, QWidget

from constants import CAR_ON_LINE, CAR_STATUSES
from services import car_service, permissions, tariff_service
from ui.common import (
    add_field,
    confirm,
    fill_table,
    guarded,
    make_panel,
    make_table,
    require_selected,
)
from ui.styles import CAR_STATUS_COLORS

_HEADERS = ["Марка и модель", "Гос. номер", "Класс", "Статус"]


class CarsTab(QWidget):
    def __init__(self, role: str, parent=None):
        super().__init__(parent)
        self._can_edit = permissions.can_edit_cars(role)
        self._cars: dict[int, dict] = {}
        self._editing_id: int | None = None

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 12, 0, 0)
        root.setSpacing(28)
        if self._can_edit:
            root.addWidget(self._build_form_panel())
        root.addWidget(self._build_registry_panel(), 1)

    def _build_form_panel(self) -> QWidget:
        panel, layout, self.form_title = make_panel("Добавление автомобиля", width=360)

        self.model_edit = QLineEdit()
        self.model_edit.setMaxLength(60)
        self.model_edit.setPlaceholderText("Hyundai Solaris")
        self.plate_edit = QLineEdit()
        self.plate_edit.setPlaceholderText("А123АА777")
        self.class_combo = QComboBox()
        self.status_combo = QComboBox()
        self.status_combo.addItems(CAR_STATUSES)

        add_field(layout, "Марка и модель", self.model_edit)
        add_field(layout, "Государственный номер", self.plate_edit)
        add_field(layout, "Класс (тариф)", self.class_combo)
        add_field(layout, "Статус", self.status_combo)
        layout.addStretch(1)

        clear_button = QPushButton("Очистить форму")
        clear_button.setObjectName("secondary")
        clear_button.clicked.connect(self._reset_form)
        layout.addWidget(clear_button)

        save_button = QPushButton("Сохранить ТС")
        save_button.setObjectName("accent")
        save_button.clicked.connect(self._on_save)
        layout.addWidget(save_button)
        return panel

    def _build_registry_panel(self) -> QWidget:
        panel, layout, _ = make_panel("Реестр автомобилей")
        self.table = make_table(_HEADERS)
        layout.addWidget(self.table, 1)

        if self._can_edit:
            buttons = QHBoxLayout()
            buttons.setSpacing(16)
            edit_button = QPushButton("Редактировать")
            repair_button = QPushButton("Снять с рейса")
            delete_button = QPushButton("Удалить")
            for button in (edit_button, repair_button, delete_button):
                button.setObjectName("accent")
                buttons.addWidget(button)
            layout.addLayout(buttons)
            edit_button.clicked.connect(self._on_edit)
            repair_button.clicked.connect(self._on_repair)
            delete_button.clicked.connect(self._on_delete)
        return panel

    @guarded
    def refresh(self) -> None:
        self._load()

    def _load(self) -> None:
        cars = car_service.list_cars()
        self._cars = {c["id"]: c for c in cars}
        rows = [[c["brand_model"], c["plate_number"], c["class_name"], c["status"]] for c in cars]
        fill_table(self.table, rows, [c["id"] for c in cars], status_col=3, colors=CAR_STATUS_COLORS)

        if self._can_edit:
            previous = self.class_combo.currentData()
            self.class_combo.clear()
            for tariff in tariff_service.list_tariffs():
                self.class_combo.addItem(tariff["name"], tariff["id"])
            index = self.class_combo.findData(previous)
            self.class_combo.setCurrentIndex(index if index >= 0 else 0)

    def _reset_form(self) -> None:
        self._editing_id = None
        self.form_title.setText("Добавление автомобиля")
        self.model_edit.clear()
        self.plate_edit.clear()
        self.class_combo.setCurrentIndex(0)
        self.status_combo.setCurrentText(CAR_ON_LINE)

    @guarded
    def _on_edit(self) -> None:
        car = self._cars[require_selected(self.table, "автомобиль")]
        self._editing_id = car["id"]
        self.form_title.setText("Редактирование автомобиля")
        self.model_edit.setText(car["brand_model"])
        self.plate_edit.setText(car["plate_number"])
        self.class_combo.setCurrentIndex(max(self.class_combo.findData(car["tariff_id"]), 0))
        self.status_combo.setCurrentText(car["status"])

    @guarded
    def _on_save(self) -> None:
        car_service.save_car(
            self._editing_id,
            self.model_edit.text(),
            self.plate_edit.text(),
            self.class_combo.currentData(),
            self.status_combo.currentText(),
        )
        self._reset_form()
        self._load()

    @guarded
    def _on_repair(self) -> None:
        car = self._cars[require_selected(self.table, "автомобиль")]
        if confirm(self, f"Снять автомобиль «{car['plate_number']}» с рейса и направить в ремонт?"):
            car_service.send_to_repair(car["id"])
            self._load()

    @guarded
    def _on_delete(self) -> None:
        car = self._cars[require_selected(self.table, "автомобиль")]
        if confirm(self, f"Удалить автомобиль «{car['plate_number']}» из реестра?"):
            car_service.delete_car(car["id"])
            if self._editing_id == car["id"]:
                self._reset_form()
            self._load()
