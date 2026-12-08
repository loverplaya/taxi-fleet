"""Расчёт стоимости поездки.

Стоимость = Ставка посадки + (Дистанция * Стоимость за км),
округление до копеек по правилам математического округления.
"""
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def calculate_cost(base_rate, price_per_km, distance) -> Decimal:
    cost = Decimal(base_rate) + Decimal(distance) * Decimal(price_per_km)
    return cost.quantize(CENT, rounding=ROUND_HALF_UP)
