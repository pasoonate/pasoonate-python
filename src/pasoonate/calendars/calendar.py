from __future__ import annotations

from abc import ABC, abstractmethod

from ..constants import Constants
from ..values import Date, DateTime


class Calendar(ABC):
    """Conversions between timestamps and the dates of one calendar.

    Subclasses only map dates to whole days since the Unix epoch, so everything
    except the public Julian day methods is exact integer arithmetic.
    """

    name: str

    def getName(self) -> str:
        return self.name

    @abstractmethod
    def dateToDays(self, year: int, month: int, day: int) -> int:
        """Days from 1970-01-01 to the date. A day past the end of the month runs into the next one."""

    @abstractmethod
    def daysToDate(self, days: int) -> Date:
        """The date that is the given number of days after 1970-01-01."""

    @abstractmethod
    def daysInMonth(self, year: int, month: int) -> int:
        ...

    @abstractmethod
    def isLeap(self, year: int) -> bool:
        ...

    def dateToTimestamp(self, year: int, month: int, day: int, hour: int = 0, minute: int = 0, second: int = 0) -> int:
        return (
            self.dateToDays(year, month, day) * Constants.DAY_IN_SECONDS
            + hour * Constants.HOUR_IN_SECONDS
            + minute * Constants.SECONDS_PER_MINUTE
            + second
        )

    def timestampToDate(self, timestamp: int) -> DateTime:
        days, seconds = divmod(timestamp, Constants.DAY_IN_SECONDS)
        hour, seconds = divmod(seconds, Constants.HOUR_IN_SECONDS)
        minute, second = divmod(seconds, Constants.SECONDS_PER_MINUTE)

        return DateTime(*self.daysToDate(days), hour, minute, second)

    def timestampToJulianDay(self, timestamp: int) -> float:
        return timestamp / Constants.DAY_IN_SECONDS + Constants.J1970

    def julianDayToTimestamp(self, julianDay: float) -> int:
        return round((julianDay - Constants.J1970) * Constants.DAY_IN_SECONDS)

    def dateToJulianDay(self, year: int, month: int, day: int, hour: int = 0, minute: int = 0, second: int = 0) -> float:
        return self.timestampToJulianDay(self.dateToTimestamp(year, month, day, hour, minute, second))

    def julianDayToDate(self, julianDay: float) -> DateTime:
        return self.timestampToDate(self.julianDayToTimestamp(julianDay))

    def dayOfWeek(self, timestamp: int) -> int:
        """From 0 for Saturday to 6 for Friday."""
        # 1970-01-01 was a Thursday.
        return (timestamp // Constants.DAY_IN_SECONDS + Constants.THURSDAY) % Constants.DAYS_PER_WEEK

    def dayOfYear(self, timestamp: int) -> int:
        days = timestamp // Constants.DAY_IN_SECONDS

        return days - self.dateToDays(self.daysToDate(days).year, 1, 1) + 1

    def weekOfMonth(self, timestamp: int) -> int:
        return self._week(timestamp, self.timestampToDate(timestamp).day)

    def weekOfYear(self, timestamp: int) -> int:
        return self._week(timestamp, self.dayOfYear(timestamp))

    def _week(self, timestamp: int, dayOfPeriod: int) -> int:
        """Week number of a day inside a month or year; weeks start on Saturday."""
        firstDayOfWeek = (self.dayOfWeek(timestamp) - dayOfPeriod + 1) % Constants.DAYS_PER_WEEK

        return (dayOfPeriod - 1 + firstDayOfWeek) // Constants.DAYS_PER_WEEK + 1

    @staticmethod
    def _checkMonth(month: int) -> None:
        if not 1 <= month <= Constants.MONTHS_PER_YEAR:
            raise ValueError(f'Month {month} is out of range')
