"""Calendar bimonthly periods used by the legacy dashboard."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

_LABELS = ("GENNAIO-FEBBRAIO", "MARZO-APRILE", "MAGGIO-GIUGNO",
           "LUGLIO-AGOSTO", "SETTEMBRE-OTTOBRE", "NOVEMBRE-DICEMBRE")


@dataclass(frozen=True, order=True)
class BillingPeriod:
    year: int
    start_month: int

    @property
    def end_month(self) -> int:
        return self.start_month + 1

    @property
    def key(self) -> str:
        return f"{self.year:04d}-{self.start_month:02d}"

    @property
    def label(self) -> str:
        return f"{_LABELS[(self.start_month - 1) // 2]} {self.year}"

    @property
    def start_date(self) -> date:
        return date(self.year, self.start_month, 1)

    @classmethod
    def containing(cls, day: date) -> "BillingPeriod":
        return cls(day.year, ((day.month - 1) // 2) * 2 + 1)


def recent_periods(day: date, count: int = 6) -> list[BillingPeriod]:
    if count < 1:
        raise ValueError("count must be positive")
    current = BillingPeriod.containing(day)
    result: list[BillingPeriod] = []
    year, month = current.year, current.start_month
    for _ in range(count):
        result.append(BillingPeriod(year, month))
        month -= 2
        if month < 1:
            year -= 1
            month = 11
    return list(reversed(result))
