from constants import DRIVER_BUSY, DRIVER_FREE, ORDER_ACCEPTED, ORDER_CANCELED, ORDER_DONE
from database import drivers_repo, orders_repo, tariffs_repo
from database.connection import transaction
from errors import BusinessRuleError, ValidationError
from services import validators
from services.pricing import calculate_cost


def list_orders(only_active: bool = False) -> list[dict]:
    with transaction() as cur:
        return orders_repo.get_all(cur, only_active)


def create_order(pickup, destination, tariff_id, distance_text, driver_id) -> int:
    pickup = validators.validate_address(pickup, "адрес отправления")
    destination = validators.validate_address(destination, "адрес назначения")
    distance = validators.parse_distance(distance_text)
    if tariff_id is None:
        raise ValidationError("Выберите тариф.")
    if driver_id is None:
        raise ValidationError("Выберите свободного водителя.")

    with transaction() as cur:
        tariff = tariffs_repo.get_by_id(cur, tariff_id)
        if tariff is None:
            raise BusinessRuleError("Выбранный тариф не найден.")

        driver = drivers_repo.get_by_id(cur, driver_id, for_update=True)
        if driver is None:
            raise BusinessRuleError("Выбранный водитель не найден.")
        if driver["status"] != DRIVER_FREE:
            raise BusinessRuleError("Выбранный водитель уже занят. Выберите другого водителя.")

        cost = calculate_cost(tariff["base_rate"], tariff["price_per_km"], distance)
        order_id = orders_repo.insert(cur, pickup, destination, tariff_id, distance, cost, driver_id)
        drivers_repo.set_status(cur, driver_id, DRIVER_BUSY)
        return order_id


def complete_order(order_id: int) -> None:
    _close_order(order_id, ORDER_DONE)


def cancel_order(order_id: int) -> None:
    _close_order(order_id, ORDER_CANCELED)


def _close_order(order_id: int, new_status: str) -> None:
    with transaction() as cur:
        order = orders_repo.get_by_id(cur, order_id, for_update=True)
        if order is None:
            raise BusinessRuleError("Заказ не найден.")
        if order["status"] != ORDER_ACCEPTED:
            raise BusinessRuleError(
                f"Заказ уже имеет статус «{order['status']}», изменить его нельзя."
            )
        orders_repo.close(cur, order_id, new_status)
        drivers_repo.set_status(cur, order["driver_id"], DRIVER_FREE)
