from constants import DRIVER_BUSY, DRIVER_FREE, DRIVER_STATUSES
from database import drivers_repo, orders_repo
from database.connection import transaction
from errors import BusinessRuleError
from services import validators


def list_drivers() -> list[dict]:
    with transaction() as cur:
        return drivers_repo.get_all(cur)


def list_free_drivers() -> list[dict]:
    with transaction() as cur:
        return drivers_repo.get_free(cur)


def save_driver(driver_id, full_name, phone, license_number, status) -> int:
    """Добавляет (driver_id is None) или изменяет водителя. Возвращает id."""
    full_name = validators.validate_full_name(full_name)
    phone = validators.validate_phone(phone)
    license_number = validators.validate_license(license_number)
    status = validators.validate_status(status, DRIVER_STATUSES)

    with transaction() as cur:
        if drivers_repo.license_exists(cur, license_number, exclude_id=driver_id):
            raise BusinessRuleError("Водитель с таким номером водительского удостоверения уже существует.")

        if driver_id is None:
            if status != DRIVER_FREE:
                raise BusinessRuleError(
                    "Нового водителя можно добавить только со статусом «Свободен». "
                    "Статус «На заказе» устанавливается автоматически при назначении заказа."
                )
            return drivers_repo.insert(cur, full_name, phone, license_number, status)

        if drivers_repo.get_by_id(cur, driver_id, for_update=True) is None:
            raise BusinessRuleError("Водитель не найден. Возможно, он уже удалён.")

        has_active = orders_repo.count_active_by_driver(cur, driver_id) > 0
        if has_active and status == DRIVER_FREE:
            raise BusinessRuleError(
                "Нельзя сделать водителя свободным: у него есть активный заказ. "
                "Завершите или отмените заказ."
            )
        if not has_active and status == DRIVER_BUSY:
            raise BusinessRuleError(
                "Статус «На заказе» устанавливается автоматически при назначении заказа."
            )
        drivers_repo.update(cur, driver_id, full_name, phone, license_number, status)
        return driver_id


def delete_driver(driver_id: int) -> None:
    with transaction() as cur:
        driver = drivers_repo.get_by_id(cur, driver_id, for_update=True)
        if driver is None:
            raise BusinessRuleError("Водитель не найден. Возможно, он уже удалён.")
        if orders_repo.count_active_by_driver(cur, driver_id) > 0:
            raise BusinessRuleError("Нельзя снять водителя с линии: у него есть активный заказ.")
        if orders_repo.count_by_driver(cur, driver_id) > 0:
            raise BusinessRuleError(
                "Нельзя снять водителя с линии: в журнале есть связанные с ним заказы."
            )
        drivers_repo.delete(cur, driver_id)
