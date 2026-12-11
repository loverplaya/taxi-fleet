"""Права доступа ролей пользователей."""
import hmac

from constants import ROLE_ADMIN, ROLE_DISPATCHER, ROLE_DRIVER

TAB_ORDERS = "orders"
TAB_DRIVERS = "drivers"
TAB_CARS = "cars"
TAB_REPORTS = "reports"

_VISIBLE_TABS = {
    ROLE_DRIVER: (TAB_ORDERS,),
    ROLE_DISPATCHER: (TAB_ORDERS, TAB_DRIVERS, TAB_CARS),
    ROLE_ADMIN: (TAB_ORDERS, TAB_DRIVERS, TAB_CARS, TAB_REPORTS),
}


def visible_tabs(role: str) -> tuple[str, ...]:
    return _VISIBLE_TABS.get(role, ())


def can_manage_orders(role: str) -> bool:
    """Создание, завершение и отмена заказов."""
    return role in (ROLE_DISPATCHER, ROLE_ADMIN)


def can_edit_drivers(role: str) -> bool:
    return role == ROLE_ADMIN


def can_edit_cars(role: str) -> bool:
    return role == ROLE_ADMIN


def check_admin_password(entered: str, expected: str) -> bool:
    return hmac.compare_digest(entered.encode("utf-8"), expected.encode("utf-8"))
