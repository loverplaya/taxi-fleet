from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from constants import ROLES
from services import permissions


def _centered(page: QWidget, card: QFrame) -> None:
    outer = QVBoxLayout(page)
    outer.addStretch(1)
    row = QHBoxLayout()
    row.addStretch(1)
    row.addWidget(card)
    row.addStretch(1)
    outer.addLayout(row)
    outer.addStretch(1)


def _make_card(title: str):
    card = QFrame()
    card.setObjectName("card")
    card.setFixedWidth(420)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(36, 24, 36, 28)
    layout.setSpacing(12)
    label = QLabel(title)
    label.setObjectName("cardTitle")
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(label)
    return card, layout


class RolePage(QWidget):
    role_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("authPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        card, layout = _make_card("Выберите должность")
        for role in ROLES:
            button = QPushButton(role)
            button.setObjectName("roleButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda _checked=False, r=role: self.role_selected.emit(r))
            layout.addWidget(button)
        _centered(self, card)


class PasswordPage(QWidget):
    authenticated = pyqtSignal()
    back_requested = pyqtSignal()

    def __init__(self, admin_password: str, parent=None):
        super().__init__(parent)
        self.setObjectName("authPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._admin_password = admin_password

        card, layout = _make_card("Введите пароль")
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("Введите пароль")
        self.password_edit.returnPressed.connect(self._login)
        layout.addWidget(self.password_edit)

        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)

        login_button = QPushButton("Войти")
        login_button.setObjectName("primaryButton")
        login_button.clicked.connect(self._login)
        layout.addWidget(login_button)

        back_button = QPushButton("Назад")
        back_button.setObjectName("roleButton")
        back_button.clicked.connect(self.back_requested.emit)
        layout.addWidget(back_button)
        _centered(self, card)

    def reset(self) -> None:
        self.password_edit.clear()
        self.error_label.clear()
        self.password_edit.setFocus()

    def _login(self) -> None:
        if permissions.check_admin_password(self.password_edit.text(), self._admin_password):
            self.reset()
            self.authenticated.emit()
        else:
            self.password_edit.clear()
            self.error_label.setText("Неверный пароль. Доступ к функциям администратора не предоставлен.")
            self.password_edit.setFocus()
