from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from constants import ROLE_ADMIN
from services import permissions
from ui.auth_pages import PasswordPage, RolePage
from ui.cars_tab import CarsTab
from ui.drivers_tab import DriversTab
from ui.orders_tab import OrdersTab
from ui.reports_tab import ReportsTab

_TAB_TITLES = {
    permissions.TAB_ORDERS: "Заказы",
    permissions.TAB_DRIVERS: "Водители",
    permissions.TAB_CARS: "Автомобили",
    permissions.TAB_REPORTS: "Отчеты",
}
_TAB_CLASSES = {
    permissions.TAB_ORDERS: OrdersTab,
    permissions.TAB_DRIVERS: DriversTab,
    permissions.TAB_CARS: CarsTab,
    permissions.TAB_REPORTS: ReportsTab,
}

_PAGE_ROLE, _PAGE_PASSWORD, _PAGE_WORK = 0, 1, 2


class MainWindow(QMainWindow):
    def __init__(self, admin_password: str):
        super().__init__()
        self.setWindowTitle("Информационная система таксопарка")
        self.setMinimumSize(1000, 640)
        self.resize(1280, 800)

        self._tab_buttons: dict[str, QPushButton] = {}
        self._tab_widgets: dict[str, QWidget] = {}

        central = QWidget()
        central.setObjectName("root")
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        header = QLabel("Информационная система таксопарка")
        header.setObjectName("header")
        outer.addWidget(header)
        outer.addWidget(self._build_top_bar())

        self.pages = QStackedWidget()
        outer.addWidget(self.pages, 1)

        self.role_page = RolePage()
        self.password_page = PasswordPage(admin_password)
        self.work_page = self._build_work_page()
        self.pages.addWidget(self.role_page)
        self.pages.addWidget(self.password_page)
        self.pages.addWidget(self.work_page)

        self.role_page.role_selected.connect(self._on_role_selected)
        self.password_page.authenticated.connect(lambda: self._enter_workspace(ROLE_ADMIN))
        self.password_page.back_requested.connect(self._show_role_page)

        self._show_role_page()

    # построение интерфейса

    def _build_top_bar(self) -> QWidget:
        self.top_bar = QWidget()
        self.top_bar.setObjectName("topBar")
        layout = QHBoxLayout(self.top_bar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.tab_container = QWidget()
        self.tab_layout = QHBoxLayout(self.tab_container)
        self.tab_layout.setContentsMargins(0, 0, 0, 0)
        self.tab_layout.setSpacing(4)
        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)
        layout.addWidget(self.tab_container)
        layout.addStretch(1)

        self.role_badge = QPushButton("")
        self.role_badge.setObjectName("roleBadge")
        self.role_badge.setToolTip("Нажмите, чтобы сменить роль")
        self.role_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.role_badge.clicked.connect(self._show_role_page)
        layout.addWidget(self.role_badge)
        return self.top_bar

    def _build_work_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("workspace")
        page.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        self.tab_stack = QStackedWidget()
        layout.addWidget(self.tab_stack)
        return page

    # навигация

    def _clear_workspace(self) -> None:
        for button in self._tab_buttons.values():
            self._tab_group.removeButton(button)
            self.tab_layout.removeWidget(button)
            button.deleteLater()
        for widget in self._tab_widgets.values():
            self.tab_stack.removeWidget(widget)
            widget.deleteLater()
        self._tab_buttons.clear()
        self._tab_widgets.clear()

    def _show_role_page(self) -> None:
        self._clear_workspace()
        self.top_bar.hide()
        self.pages.setCurrentIndex(_PAGE_ROLE)

    def _on_role_selected(self, role: str) -> None:
        if role == ROLE_ADMIN:
            self.password_page.reset()
            self.role_badge.setText(role)
            self.tab_container.hide()
            self.top_bar.show()
            self.pages.setCurrentIndex(_PAGE_PASSWORD)
        else:
            self._enter_workspace(role)

    def _enter_workspace(self, role: str) -> None:
        self._clear_workspace()
        self.role_badge.setText(role)

        keys = permissions.visible_tabs(role)
        for key in keys:
            widget = _TAB_CLASSES[key](role)
            self.tab_stack.addWidget(widget)
            self._tab_widgets[key] = widget

            button = QPushButton(_TAB_TITLES[key])
            button.setObjectName("tabButton")
            button.setCheckable(True)
            button.clicked.connect(lambda _checked=False, k=key: self._switch_tab(k))
            self._tab_group.addButton(button)
            self.tab_layout.addWidget(button)
            self._tab_buttons[key] = button

        self.tab_container.show()
        self.top_bar.show()
        self.pages.setCurrentIndex(_PAGE_WORK)
        self._switch_tab(keys[0])

    def _switch_tab(self, key: str) -> None:
        self._tab_buttons[key].setChecked(True)
        widget = self._tab_widgets[key]
        self.tab_stack.setCurrentWidget(widget)
        widget.refresh()
