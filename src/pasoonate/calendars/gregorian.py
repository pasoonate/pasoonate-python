from __future__ import annotations

from ..constants import Constants
from ..values import Date
from .calendar import Calendar

EPOCH = 719162  # Days from 0001-01-01 to 1970-01-01


class GregorianCalendar(Calendar):
    name = Constants.GREGORIAN

    def dateToDays(self, year: int, month: int, day: int) -> int:
        years = year - 1
        leapAdjustment = 0 if month <= 2 else (-1 if self.isLeap(year) else -2)

        return (
            365 * years + years // 4 - years // 100 + years // 400
            + (367 * month - 362) // 12 + leapAdjustment
            + day - 1 - EPOCH
        )

    def daysToDate(self, days: int) -> Date:
        quadricentennials, rest = divmod(days + EPOCH, 146097)
        centuries, rest = divmod(rest, 36524)
        quadrennials, rest = divmod(rest, 1461)
        years = rest // 365
        year = quadricentennials * 400 + centuries * 100 + quadrennials * 4 + years

        # The fourth century or year only appears on the last day of a leap cycle.
        if centuries != 4 and years != 4:
            year += 1

        dayOfYear = days - self.dateToDays(year, 1, 1)
        leapAdjustment = 0 if days < self.dateToDays(year, 3, 1) else (1 if self.isLeap(year) else 2)
        month = ((dayOfYear + leapAdjustment) * 12 + 373) // 367

        return Date(year, month, days - self.dateToDays(year, month, 1) + 1)

    def daysInMonth(self, year: int, month: int) -> int:
        self._checkMonth(month)

        if month == 2 and self.isLeap(year):
            return 29

        return (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[month - 1]

    def isLeap(self, year: int) -> bool:
        return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
