from __future__ import annotations

from ..constants import Constants
from ..values import Date
from .calendar import Calendar

EPOCH = -492148  # Days from 1970-01-01 to 0001/01/01


class IslamicCalendar(Calendar):
    """The arithmetic calendar with 11 leap years in every 30 years."""

    name = Constants.ISLAMIC

    def dateToDays(self, year: int, month: int, day: int) -> int:
        return (
            EPOCH
            + (year - 1) * Constants.DAYS_OF_ISLAMIC_YEAR + (11 * year + 3) // 30
            + (59 * (month - 1) + 1) // 2
            + day - 1
        )

    def daysToDate(self, days: int) -> Date:
        year = (30 * (days - EPOCH) + 10646) // 10631
        dayOfYear = days - self.dateToDays(year, 1, 1)
        month = min(12, 2 * dayOfYear // 59 + 1)

        return Date(year, month, days - self.dateToDays(year, month, 1) + 1)

    def daysInMonth(self, year: int, month: int) -> int:
        self._checkMonth(month)

        if month == 12 and self.isLeap(year):
            return 30

        return 30 if month % 2 else 29

    def isLeap(self, year: int) -> bool:
        return (11 * year + 14) % 30 < 11
