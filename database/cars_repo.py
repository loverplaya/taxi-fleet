_SELECT = (
    "SELECT c.id, c.brand_model, c.plate_number, c.tariff_id, "
    "t.name AS class_name, c.status "
    "FROM cars c JOIN tariffs t ON t.id = c.tariff_id"
)


def get_all(cur) -> list[dict]:
    cur.execute(f"{_SELECT} ORDER BY c.brand_model, c.plate_number")
    return cur.fetchall()


def get_by_id(cur, car_id: int, for_update: bool = False) -> dict | None:
    if for_update:
        cur.execute("SELECT id, status FROM cars WHERE id = %s FOR UPDATE", (car_id,))
    else:
        cur.execute(f"{_SELECT} WHERE c.id = %s", (car_id,))
    return cur.fetchone()


def plate_exists(cur, plate_number: str, exclude_id: int | None = None) -> bool:
    if exclude_id is None:
        cur.execute("SELECT 1 FROM cars WHERE plate_number = %s", (plate_number,))
    else:
        cur.execute(
            "SELECT 1 FROM cars WHERE plate_number = %s AND id <> %s",
            (plate_number, exclude_id),
        )
    return cur.fetchone() is not None


def insert(cur, brand_model: str, plate_number: str, tariff_id: int, status: str) -> int:
    cur.execute(
        "INSERT INTO cars (brand_model, plate_number, tariff_id, status) "
        "VALUES (%s, %s, %s, %s) RETURNING id",
        (brand_model, plate_number, tariff_id, status),
    )
    return cur.fetchone()["id"]


def update(cur, car_id: int, brand_model: str, plate_number: str, tariff_id: int, status: str) -> None:
    cur.execute(
        "UPDATE cars SET brand_model = %s, plate_number = %s, tariff_id = %s, status = %s "
        "WHERE id = %s",
        (brand_model, plate_number, tariff_id, status, car_id),
    )


def set_status(cur, car_id: int, status: str) -> None:
    cur.execute("UPDATE cars SET status = %s WHERE id = %s", (status, car_id))


def delete(cur, car_id: int) -> None:
    cur.execute("DELETE FROM cars WHERE id = %s", (car_id,))
