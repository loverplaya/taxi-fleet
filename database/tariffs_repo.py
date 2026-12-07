"""SQL-запросы к таблице tariffs."""


def get_all(cur) -> list[dict]:
    cur.execute("SELECT id, name, base_rate, price_per_km FROM tariffs ORDER BY id")
    return cur.fetchall()


def get_by_id(cur, tariff_id: int) -> dict | None:
    cur.execute(
        "SELECT id, name, base_rate, price_per_km FROM tariffs WHERE id = %s",
        (tariff_id,),
    )
    return cur.fetchone()
