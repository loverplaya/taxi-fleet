"""Подключение к PostgreSQL и управление транзакциями."""
from contextlib import contextmanager

import psycopg2
from psycopg2 import errors as pg_errors
from psycopg2.extras import RealDictCursor

from config import Settings
from errors import (
    BusinessRuleError,
    DatabaseOperationError,
    DatabaseUnavailableError,
)

_settings: Settings | None = None

_UNAVAILABLE_MESSAGE = (
    "Не удалось подключиться к серверу PostgreSQL.\n"
    "Проверьте, что сервер запущен, а параметры в файле .env указаны верно."
)

# сообщения ошибки
_UNIQUE_MESSAGES = {
    "drivers_license_unique": "Водитель с таким номером водительского удостоверения уже существует.",
    "cars_plate_unique": "Автомобиль с таким государственным номером уже существует.",
    "orders_one_active_per_driver": "Этот водитель уже занят другим заказом.",
    "tariffs_name_unique": "Тариф с таким названием уже существует.",
}


def configure(settings: Settings) -> None:
    """Запоминает параметры подключения."""
    global _settings
    _settings = settings


def open_raw(dbname: str | None = None):
    """Открывает сырое соединение без перевода исключений."""
    if _settings is None:
        raise RuntimeError("Подключение к БД не настроено: вызовите configure().")
    return psycopg2.connect(
        host=_settings.db_host,
        port=_settings.db_port,
        dbname=dbname or _settings.db_name,
        user=_settings.db_user,
        password=_settings.db_password,
        client_encoding="UTF8",
        connect_timeout=5,
    )


def database_name() -> str:
    if _settings is None:
        raise RuntimeError("Подключение к БД не настроено: вызовите configure().")
    return _settings.db_name


def _translate(exc: Exception) -> Exception:
    """Переводит исключение psycopg2 в исключение приложения."""
    if isinstance(exc, (psycopg2.OperationalError, psycopg2.InterfaceError, UnicodeDecodeError)):
        return DatabaseUnavailableError(_UNAVAILABLE_MESSAGE)
    if isinstance(exc, pg_errors.UniqueViolation):
        name = getattr(exc.diag, "constraint_name", None)
        return BusinessRuleError(_UNIQUE_MESSAGES.get(name, "Запись с такими данными уже существует."))
    if isinstance(exc, pg_errors.ForeignKeyViolation):
        return BusinessRuleError("Операция невозможна: запись связана с другими данными.")
    if isinstance(exc, pg_errors.CheckViolation):
        return BusinessRuleError("Значение не соответствует ограничениям базы данных.")
    return DatabaseOperationError("Ошибка при работе с базой данных. Повторите операцию.")


def _safe_rollback(conn) -> None:
    try:
        conn.rollback()
    except Exception:  # соединение могло быть уже потеряно
        pass


@contextmanager
def transaction():
    """Выдаёт курсор (строки — словари). Коммит при успехе, откат при ошибке."""
    try:
        conn = open_raw()
    except (psycopg2.Error, UnicodeDecodeError) as exc:
        raise _translate(exc) from exc

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
        conn.commit()
    except (psycopg2.Error, UnicodeDecodeError) as exc:
        _safe_rollback(conn)
        raise _translate(exc) from exc
    except Exception:
        _safe_rollback(conn)
        raise
    finally:
        conn.close()
