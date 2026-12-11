from constants import CAR_IN_REPAIR, CAR_STATUSES
from database import cars_repo, tariffs_repo
from database.connection import transaction
from errors import BusinessRuleError
from services import validators


def list_cars() -> list[dict]:
    with transaction() as cur:
        return cars_repo.get_all(cur)


def save_car(car_id, brand_model, plate_number, tariff_id, status) -> int:
    """Добавляет (car_id is None) или изменяет автомобиль. Возвращает id."""
    brand_model = validators.validate_brand_model(brand_model)
    plate_number = validators.validate_plate(plate_number)
    status = validators.validate_status(status, CAR_STATUSES)

    with transaction() as cur:
        if tariff_id is None or tariffs_repo.get_by_id(cur, tariff_id) is None:
            raise BusinessRuleError("Выберите класс автомобиля из списка.")
        if cars_repo.plate_exists(cur, plate_number, exclude_id=car_id):
            raise BusinessRuleError("Автомобиль с таким государственным номером уже существует.")

        if car_id is None:
            return cars_repo.insert(cur, brand_model, plate_number, tariff_id, status)

        if cars_repo.get_by_id(cur, car_id, for_update=True) is None:
            raise BusinessRuleError("Автомобиль не найден. Возможно, он уже удалён.")
        cars_repo.update(cur, car_id, brand_model, plate_number, tariff_id, status)
        return car_id


def send_to_repair(car_id: int) -> None:
    """Снимает автомобиль с рейса: статус «В ремонте»."""
    with transaction() as cur:
        car = cars_repo.get_by_id(cur, car_id, for_update=True)
        if car is None:
            raise BusinessRuleError("Автомобиль не найден. Возможно, он уже удалён.")
        if car["status"] == CAR_IN_REPAIR:
            raise BusinessRuleError("Автомобиль уже находится в ремонте.")
        cars_repo.set_status(cur, car_id, CAR_IN_REPAIR)


def delete_car(car_id: int) -> None:
    with transaction() as cur:
        if cars_repo.get_by_id(cur, car_id, for_update=True) is None:
            raise BusinessRuleError("Автомобиль не найден. Возможно, он уже удалён.")
        cars_repo.delete(cur, car_id)
