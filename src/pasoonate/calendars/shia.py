from __future__ import annotations

from itertools import accumulate

from ..constants import Constants
from ..values import Date
from .calendar import Calendar
from .islamic import IslamicCalendar

# Month lengths of the official calendar of Iran.
# 1435-1447 match the Calendar Center data in https://github.com/roozbehp/qamari.
# The last three months of 1448 are a prediction and need a check once that calendar is published.
MONTH_LENGTHS = {
    1435: (29, 30, 29, 30, 29, 30, 29, 30, 30, 30, 29, 30),
    1436: (29, 30, 29, 29, 30, 29, 30, 29, 30, 29, 30, 30),
    1437: (29, 30, 30, 29, 30, 29, 29, 30, 29, 29, 30, 30),
    1438: (29, 30, 30, 30, 29, 30, 29, 29, 30, 29, 29, 30),
    1439: (29, 30, 30, 30, 30, 29, 30, 29, 29, 30, 29, 29),
    1440: (30, 29, 30, 30, 30, 29, 30, 30, 29, 29, 30, 29),
    1441: (29, 30, 29, 30, 30, 29, 30, 30, 29, 30, 29, 30),
    1442: (29, 29, 30, 29, 30, 29, 30, 30, 29, 30, 30, 29),
    1443: (29, 30, 30, 29, 29, 30, 29, 30, 30, 29, 30, 29),
    1444: (30, 30, 29, 30, 29, 29, 30, 29, 30, 29, 30, 29),
    1445: (30, 30, 30, 29, 30, 29, 29, 30, 29, 30, 29, 29),
    1446: (30, 30, 30, 29, 30, 30, 29, 30, 29, 29, 29, 30),
    1447: (29, 30, 30, 29, 30, 30, 30, 29, 30, 29, 29, 29),
    1448: (30, 29, 30, 29, 30, 30, 30, 29, 30, 29, 30, 29),
}

FIRST_YEAR = min(MONTH_LENGTHS)
END_YEAR = max(MONTH_LENGTHS) + 1
FIRST_YEAR_START = 16014  # Days from 1970-01-01 to 1435/01/01, 2013-11-05

# First day of every year in the table and of the year after it.
YEAR_STARTS = dict(zip(
    range(FIRST_YEAR, END_YEAR + 1),
    accumulate((sum(MONTH_LENGTHS[year]) for year in range(FIRST_YEAR, END_YEAR)), initial=FIRST_YEAR_START),
))


class ShiaCalendar(Calendar):
    """The official Hijri calendar of Iran; years outside the table follow the arithmetic calendar."""

    name = Constants.SHIA

    def __init__(self) -> None:
        self._arithmetic = IslamicCalendar()

    def dateToDays(self, year: int, month: int, day: int) -> int:
        self._checkMonth(month)

        return self._yearStart(year) + sum(self.daysInMonth(year, m) for m in range(1, month)) + day - 1

    def daysToDate(self, days: int) -> Date:
        year = self._arithmetic.daysToDate(days).year

        while days < self._yearStart(year):
            year -= 1

        while days >= self._yearStart(year + 1):
            year += 1

        day = days - self._yearStart(year) + 1
        month = 1

        while day > self.daysInMonth(year, month):
            day -= self.daysInMonth(year, month)
            month += 1

        return Date(year, month, day)

    def daysInMonth(self, year: int, month: int) -> int:
        self._checkMonth(month)

        if year in MONTH_LENGTHS:
            return MONTH_LENGTHS[year][month - 1]

        return self._arithmetic.daysInMonth(year, month)

    def isLeap(self, year: int) -> bool:
        return self._yearStart(year + 1) - self._yearStart(year) > Constants.DAYS_OF_SHIA_YEAR

    def _yearStart(self, year: int) -> int:
        if year in YEAR_STARTS:
            return YEAR_STARTS[year]

        # Continue from the nearest edge of the table so that no day is skipped or repeated.
        edge = FIRST_YEAR if year < FIRST_YEAR else END_YEAR

        return YEAR_STARTS[edge] + self._arithmetic.dateToDays(year, 1, 1) - self._arithmetic.dateToDays(edge, 1, 1)
