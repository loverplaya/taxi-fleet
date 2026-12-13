from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget

from constants import DRIVER_FREE, DRIVER_STATUSES
from services import driver_service, permissions
from ui.common import (
    add_field,
    confirm,
    fill_table,
    guarded,
    make_panel,
    make_table,
    require_selected,
)
from ui.styles import DRIVER_STATUS_COLORS

_HEADERS = ["ФИО", "Телефон", "№ Водит-го удост-я", "Статус"]


class DriversTab(QWidget):
    def __init__(self, role: str, parent=None):
        super().__init__(parent)
        self._can_edit = permissions.can_edit_drivers(role)
        self._drivers: dict[int, dict] = {}
        self._editing_id: int | None = None

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 12, 0, 0)
        root.setSpacing(28)
        if self._can_edit:
            root.addWidget(self._build_form_panel())
        root.addWidget(self._build_registry_panel(), 1)

    def _build_form_panel(self) -> QWidget:
        panel, layout, self.form_title = make_panel("Добавление водителя", width=360)

        self.name_edit = QLineEdit()
        self.name_edit.setMaxLength(100)
        self.name_edit.setPlaceholderText("Иванов Иван Иванович")
        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("+7 912 111-24-21")
        self.license_edit = QLineEdit()
        self.license_edit.setPlaceholderText("9900 123456")
        self.status_combo = QComboBox()
        self.status_combo.addItems(DRIVER_STATUSES)

        add_field(layout, "ФИО водителя", self.name_edit)
        add_field(layout, "Номер телефона водителя", self.phone_edit)
        add_field(layout, "Водительское удостоверение", self.license_edit)
        add_field(layout, "Статус", self.status_combo)

        self.hint_label = QLabel("")
        self.hint_label.setWordWrap(True)
        layout.addWidget(self.hint_label)
        layout.addStretch(1)

        clear_button = QPushButton("Очистить форму")
        clear_button.setObjectName("secondary")
        clear_button.clicked.connect(self._reset_form)
        layout.addWidget(clear_button)

        save_button = QPushButton("Сохранить водителя")
        save_button.setObjectName("accent")
        save_button.clicked.connect(self._on_save)
        layout.addWidget(save_button)
        return panel

    def _build_registry_panel(self) -> QWidget:
        panel, layout, _ = make_panel("Реестр водителей")
        self.table = make_table(_HEADERS)
        layout.addWidget(self.table, 1)

        if self._can_edit:
            buttons = QHBoxLayout()
            buttons.setSpacing(24)
            edit_button = QPushButton("Редактировать")
            remove_button = QPushButton("Снять с линии")
            for button in (edit_button, remove_button):
                button.setObjectName("accent")
                buttons.addWidget(button)
            layout.addLayout(buttons)
            edit_button.clicked.connect(self._on_edit)
            remove_button.clicked.connect(self._on_remove)
        return panel

    @guarded
    def refresh(self) -> None:
        self._load()

    def _load(self) -> None:
        drivers = driver_service.list_drivers()
        self._drivers = {d["id"]: d for d in drivers}
        rows = [[d["full_name"], d["phone"], d["license_number"], d["status"]] for d in drivers]
        fill_table(self.table, rows, [d["id"] for d in drivers], status_col=3, colors=DRIVER_STATUS_COLORS)

    def _reset_form(self) -> None:
        self._editing_id = None
        self.form_title.setText("Добавление водителя")
        self.name_edit.clear()
        self.phone_edit.clear()
        self.license_edit.clear()
        self.status_combo.setCurrentText(DRIVER_FREE)
        self.hint_label.clear()

    @guarded
    def _on_edit(self) -> None:
        driver = self._drivers[require_selected(self.table, "водителя")]
        self._editing_id = driver["id"]
        self.form_title.setText("Редактирование водителя")
        self.name_edit.setText(driver["full_name"])
        self.phone_edit.setText(driver["phone"])
        self.license_edit.setText(driver["license_number"])
        self.status_combo.setCurrentText(driver["status"])
        self.hint_label.setText("Статус «На заказе» меняется автоматически при назначении и закрытии заказа.")

    @guarded
    def _on_save(self) -> None:
        driver_service.save_driver(
            self._editing_id,
            self.name_edit.text(),
            self.phone_edit.text(),
            self.license_edit.text(),
            self.status_combo.currentText(),
        )
        self._reset_form()
        self._load()

    @guarded
    def _on_remove(self) -> None:
        driver = self._drivers[require_selected(self.table, "водителя")]
        if confirm(self, f"Снять водителя «{driver['full_name']}» с линии (удалить из реестра)?"):
            driver_service.delete_driver(driver["id"])
            if self._editing_id == driver["id"]:
                self._reset_form()
            self._load()
