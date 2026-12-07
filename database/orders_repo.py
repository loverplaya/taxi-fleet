"""SQL-запросы к таблице orders."""
from decimal import Decimal

from constants import ORDER_ACCEPTED, ORDER_DONE

_SELECT = (
    "SELECT o.id, o.created_at, o.pickup_address, o.dest_address, "
    "t.name AS tariff_name, o.distance_km, o.cost, o.driver_id, "
    "d.full_name AS driver_name, o.status "
    "FROM orders o "
    "JOIN tariffs t ON t.id = o.tariff_id "
    "JOIN drivers d ON d.id = o.driver_id"
)


def get_all(cur, only_active: bool = False) -> list[dict]:
    query = _SELECT
    params: tuple = ()
    if only_active:
        query += " WHERE o.status = %s"
        params = (ORDER_ACCEPTED,)
    query += " ORDER BY o.created_at DESC, o.id DESC"
    cur.execute(query, params)
    return cur.fetchall()


def get_by_id(cur, order_id: int, for_update: bool = False) -> dict | None:
    if for_update:
        cur.execute(
            "SELECT id, driver_id, status FROM orders WHERE id = %s FOR UPDATE",
            (order_id,),
        )
    else:
        cur.execute(f"{_SELECT} WHERE o.id = %s", (order_id,))
    return cur.fetchone()


def insert(
    cur,
    pickup_address: str,
    dest_address: str,
    tariff_id: int,
    distance_km: Decimal,
    cost: Decimal,
    driver_id: int,
) -> int:
    cur.execute(
        "INSERT INTO orders "
        "(pickup_address, dest_address, tariff_id, distance_km, cost, driver_id, status) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id",
        (pickup_address, dest_address, tariff_id, distance_km, cost, driver_id, ORDER_ACCEPTED),
    )
    return cur.fetchone()["id"]


def close(cur, order_id: int, new_status: str) -> None:
    """Переводит заказ в конечный статус и фиксирует время закрытия."""
    cur.execute(
        "UPDATE orders SET status = %s, closed_at = CURRENT_TIMESTAMP WHERE id = %s",
        (new_status, order_id),
    )


def count_active_by_driver(cur, driver_id: int) -> int:
    cur.execute(
        "SELECT COUNT(*) AS n FROM orders WHERE driver_id = %s AND status = %s",
        (driver_id, ORDER_ACCEPTED),
    )
    return cur.fetchone()["n"]


def count_by_driver(cur, driver_id: int) -> int:
    cur.execute("SELECT COUNT(*) AS n FROM orders WHERE driver_id = %s", (driver_id,))
    return cur.fetchone()["n"]


def summary_for_period(cur, date_from, date_to) -> dict:
    """Количество и сумма завершённых заказов, закрытых в период [date_from; date_to]."""
    cur.execute(
        "SELECT COUNT(*) AS orders_count, COALESCE(SUM(cost), 0) AS revenue "
        "FROM orders "
        "WHERE status = %s AND closed_at >= %s AND closed_at < %s::date + 1",
        (ORDER_DONE, date_from, date_to),
    )
    return cur.fetchone()
