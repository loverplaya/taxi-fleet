from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from database import orders_repo
from database.connection import transaction
from errors import ValidationError


@dataclass(frozen=True)
class PeriodReport:
    date_from: date
    date_to: date
    orders_count: int
    revenue: Decimal


def build_report(date_from: date, date_to: date) -> PeriodReport:
    if date_from > date_to:
        raise ValidationError("Дата «с» не может быть позже даты «по».")
    with transaction() as cur:
        row = orders_repo.summary_for_period(cur, date_from, date_to)
    return PeriodReport(date_from, date_to, int(row["orders_count"]), Decimal(row["revenue"]))
