"""SQL-запросы к таблице drivers."""
from constants import DRIVER_FREE

_COLUMNS = "id, full_name, phone, license_number, status"


def get_all(cur) -> list[dict]:
    cur.execute(f"SELECT {_COLUMNS} FROM drivers ORDER BY full_name, id")
    return cur.fetchall()


def get_free(cur) -> list[dict]:
    cur.execute(
        f"SELECT {_COLUMNS} FROM drivers WHERE status = %s ORDER BY full_name, id",
        (DRIVER_FREE,),
    )
    return cur.fetchall()


def get_by_id(cur, driver_id: int, for_update: bool = False) -> dict | None:
    query = f"SELECT {_COLUMNS} FROM drivers WHERE id = %s"
    if for_update:
        query += " FOR UPDATE"
    cur.execute(query, (driver_id,))
    return cur.fetchone()


def license_exists(cur, license_number: str, exclude_id: int | None = None) -> bool:
    if exclude_id is None:
        cur.execute("SELECT 1 FROM drivers WHERE license_number = %s", (license_number,))
    else:
        cur.execute(
            "SELECT 1 FROM drivers WHERE license_number = %s AND id <> %s",
            (license_number, exclude_id),
        )
    return cur.fetchone() is not None


def insert(cur, full_name: str, phone: str, license_number: str, status: str) -> int:
    cur.execute(
        "INSERT INTO drivers (full_name, phone, license_number, status) "
        "VALUES (%s, %s, %s, %s) RETURNING id",
        (full_name, phone, license_number, status),
    )
    return cur.fetchone()["id"]


def update(cur, driver_id: int, full_name: str, phone: str, license_number: str, status: str) -> None:
    cur.execute(
        "UPDATE drivers SET full_name = %s, phone = %s, license_number = %s, status = %s "
        "WHERE id = %s",
        (full_name, phone, license_number, status, driver_id),
    )


def set_status(cur, driver_id: int, status: str) -> None:
    cur.execute("UPDATE drivers SET status = %s WHERE id = %s", (status, driver_id))


def delete(cur, driver_id: int) -> None:
    cur.execute("DELETE FROM drivers WHERE id = %s", (driver_id,))
