"""Создание базы данных и таблиц.

Запуск вручную (из корня проекта):
    python -m database.init_db           # создать БД и таблицы
    python -m database.init_db --demo    # + загрузить демонстрационные данные
"""
import argparse
import sys
from pathlib import Path

import psycopg2
from psycopg2 import sql

from database import connection
from database.connection import transaction
from errors import AppError, DatabaseUnavailableError

_DIR = Path(__file__).resolve().parent


def _read_sql(name: str) -> str:
    return (_DIR / name).read_text(encoding="utf-8")


def ensure_database() -> None:
    """Проверяет наличие базы данных и создаёт её (UTF-8), если её нет."""
    try:
        connection.open_raw().close()
        return
    except (psycopg2.OperationalError, UnicodeDecodeError) as first_error:
        # Подключиться к нужной БД не удалось, возможно БД не существует.
        try:
            admin_conn = connection.open_raw("postgres")
        except (psycopg2.OperationalError, UnicodeDecodeError):
            raise first_error
        try:
            admin_conn.autocommit = True
            with admin_conn.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (connection.database_name(),))
                if cur.fetchone():
                    raise first_error  # БД есть — проблема в параметрах доступа
                cur.execute(
                    sql.SQL("CREATE DATABASE {} ENCODING 'UTF8'").format(
                        sql.Identifier(connection.database_name())
                    )
                )
        finally:
            admin_conn.close()


def apply_schema() -> None:
    with transaction() as cur:
        cur.execute(_read_sql("schema.sql"))


def load_demo_data() -> bool:
    """Загружает демо-данные, если таблица водителей пуста. Возвращает True, если загрузил."""
    with transaction() as cur:
        cur.execute("SELECT COUNT(*) AS n FROM drivers")
        if cur.fetchone()["n"]:
            return False
        cur.execute(_read_sql("demo_data.sql"))
    return True


def initialize(with_demo: bool = False) -> None:
    """Готовит БД к работе. Исключения приводятся к AppError."""
    try:
        ensure_database()
    except (psycopg2.Error, UnicodeDecodeError) as exc:
        raise DatabaseUnavailableError(
            "Не удалось подключиться к серверу PostgreSQL.\n"
            "Проверьте, что сервер запущен, а параметры в файле .env указаны верно."
        ) from exc
    apply_schema()
    if with_demo:
        load_demo_data()


def main() -> int:
    from config import ConfigError, load_settings

    parser = argparse.ArgumentParser(description="Инициализация БД таксопарка")
    parser.add_argument("--demo", action="store_true", help="загрузить демонстрационные данные")
    args = parser.parse_args()

    try:
        connection.configure(load_settings())
        initialize(with_demo=args.demo)
    except (ConfigError, AppError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    print("База данных готова.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
