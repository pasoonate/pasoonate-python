from __future__ import annotations

from ..constants import Constants
from ..values import Date
from .calendar import Calendar

EPOCH = 492267  # Days from 0001/01/01 to 1970-01-01


class JalaliCalendar(Calendar):
    name = Constants.JALALI

    def dateToDays(self, year: int, month: int, day: int) -> int:
        return self._daysBeforeYear(year) + self._daysBeforeMonth(month) + day - 1 - EPOCH

    def daysToDate(self, days: int) -> Date:
        days += EPOCH
        year = int(days // Constants.DAYS_OF_TROPICAL_JALALI_YEAR) + 1

        while days < self._daysBeforeYear(year):
            year -= 1

        while days >= self._daysBeforeYear(year + 1):
            year += 1

        dayOfYear = days - self._daysBeforeYear(year)
        month = (dayOfYear // 31 if dayOfYear < 186 else (dayOfYear - 6) // 30) + 1

        return Date(year, month, dayOfYear - self._daysBeforeMonth(month) + 1)

    def daysInMonth(self, year: int, month: int) -> int:
        self._checkMonth(month)

        if month <= 6:
            return 31

        return 30 if month < 12 or self.isLeap(year) else 29

    def isLeap(self, year: int) -> bool:
        return year % 33 in self._leapRemains(year)

    @staticmethod
    def _daysBeforeMonth(month: int) -> int:
        return (month - 1) * 31 if month <= 7 else (month - 1) * 30 + 6

    def _daysBeforeYear(self, year: int) -> int:
        cycle, remain = divmod(year - 1, 33)
        leapYears = cycle * 8 - 1 + sum(leapRemain <= remain for leapRemain in self._leapRemains(year))

        return (year - 1) * Constants.DAYS_OF_JALALI_YEAR + leapYears

    @staticmethod
    def _leapRemains(year: int) -> tuple[int, ...]:
        return (1, 5, 9, 13, 17, 21, 26, 30) if year < 1200 else (1, 5, 9, 13, 17, 22, 26, 30)
