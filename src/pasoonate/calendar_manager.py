from __future__ import annotations

import copy
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from .calendars import Calendar, GregorianCalendar, IslamicCalendar, JalaliCalendar, ShiaCalendar
from .constants import Constants
from .formatter import DateFormat, SimpleDateFormat
from .localization import localization
from .parser import Parser, SimpleParser
from .values import Date, DateTime, Interval, Time

CALENDARS: dict[str, Calendar] = {
    calendar.name: calendar
    for calendar in (GregorianCalendar(), JalaliCalendar(), IslamicCalendar(), ShiaCalendar())
}


def _timezoneOffset(timestamp: int, timezone: str | None) -> int:
    """Offset in seconds of the timezone (None for the one of the system) at the given moment."""
    zone = ZoneInfo(timezone) if timezone else None

    def offsetAt(moment: float) -> int:
        offset = datetime.fromtimestamp(moment, zone).astimezone(zone).utcoffset()

        return int(offset.total_seconds()) if offset else 0

    try:
        return offsetAt(timestamp)
    except (OverflowError, OSError, ValueError):
        # datetime cannot represent the moment, so use the current offset.
        return offsetAt(time.time())


class CalendarManager:
    """A moment in time, read and changed through the selected calendar."""

    def __init__(
        self,
        timestamp: int | None = None,
        timezoneOffset: int | str | None = None,
        formatter: DateFormat | None = None,
        parser: Parser | None = None,
    ) -> None:
        self._calendar: Calendar | None = None
        self._formatter = formatter or SimpleDateFormat()
        self._parser = parser or SimpleParser()
        self._timestamp = int(time.time()) if timestamp is None else timestamp
        self._timezoneOffset = (
            timezoneOffset if isinstance(timezoneOffset, int) else _timezoneOffset(self._timestamp, timezoneOffset)
        )

    def __repr__(self) -> str:
        return (
            f'<CalendarManager {self.name() or "no calendar"} '
            f'timestamp={self._timestamp} timezoneOffset={self._timezoneOffset}>'
        )

    # Calendars

    def gregorian(self, dateTime: str | None = None) -> CalendarManager:
        return self._select(Constants.GREGORIAN, dateTime)

    def jalali(self, dateTime: str | None = None) -> CalendarManager:
        return self._select(Constants.JALALI, dateTime)

    def islamic(self, dateTime: str | None = None) -> CalendarManager:
        return self._select(Constants.ISLAMIC, dateTime)

    def shia(self, dateTime: str | None = None) -> CalendarManager:
        return self._select(Constants.SHIA, dateTime)

    def name(self, calendar: str | None = None) -> str:
        """Name of the selected calendar, after selecting the given one if there is one."""
        if calendar:
            if calendar.lower() not in CALENDARS:
                raise ValueError(f'Unknown calendar {calendar!r}')

            self._calendar = CALENDARS[calendar.lower()]

        return self._calendar.getName() if self._calendar else ''

    def parse(self, pattern: str, text: str) -> CalendarManager:
        # Work on a copy because the parser is shared between instances and threads.
        parser = copy.copy(self._parser)
        parser.setCalendar(self)
        parser.parse(pattern, text)

        return self

    def format(self, pattern: str, locale: str | None = None) -> str:
        formatter = copy.copy(self._formatter)
        formatter.setCalendar(self)

        return formatter.format(pattern, locale)

    def clone(self) -> CalendarManager:
        return copy.copy(self)

    def _select(self, name: str, dateTime: str | None) -> CalendarManager:
        self._calendar = CALENDARS[name]

        if dateTime:
            separator = '/' if '/' in dateTime else '-'
            timePattern = ('', ' HH:mm', ' HH:mm:ss')[min(dateTime.count(':'), 2)]
            self.parse(f'yyyy{separator}MM{separator}dd{timePattern}', dateTime)

        return self

    def _current(self) -> Calendar:
        if self._calendar is None:
            raise RuntimeError('Select a calendar first, for example with jalali()')

        return self._calendar

    def _localTimestamp(self) -> int:
        return self._timestamp + self._timezoneOffset

    # Getters and setters

    def getTimestamp(self) -> int:
        return self._timestamp

    def setTimestamp(self, timestamp: int) -> CalendarManager:
        self._timestamp = timestamp

        return self

    def getTimezoneOffset(self) -> int:
        """Offset in seconds."""
        return self._timezoneOffset

    def setTimezoneOffset(self, timezoneOffset: int) -> CalendarManager:
        """Set the offset in seconds."""
        self._timezoneOffset = timezoneOffset

        return self

    def getJulianDayNumber(self) -> float:
        """Julian day of the local date and time."""
        return self._current().timestampToJulianDay(self._localTimestamp())

    def setJulianDayNumber(self, julianDay: float) -> CalendarManager:
        self._timestamp = self._current().julianDayToTimestamp(julianDay) - self._timezoneOffset

        return self

    def getDateTime(self) -> DateTime:
        return self._current().timestampToDate(self._localTimestamp())

    def setDateTime(self, year: int, month: int, day: int, hour: int, minute: int, second: int) -> CalendarManager:
        self._timestamp = self._current().dateToTimestamp(year, month, day, hour, minute, second) - self._timezoneOffset

        return self

    def getDate(self) -> Date:
        return Date(*self.getDateTime()[:3])

    def setDate(self, year: int, month: int, day: int) -> CalendarManager:
        return self.setDateTime(year, month, day, *self.getTime())

    def getTime(self) -> Time:
        return Time(*self.getDateTime()[3:])

    def setTime(self, hour: int, minute: int, second: int) -> CalendarManager:
        return self.setDateTime(*self.getDate(), hour, minute, second)

    def getYear(self) -> int:
        return self.getDateTime().year

    def setYear(self, year: int) -> CalendarManager:
        return self.setDateTime(*self.getDateTime()._replace(year=year))

    def getMonth(self) -> int:
        return self.getDateTime().month

    def setMonth(self, month: int) -> CalendarManager:
        return self.setDateTime(*self.getDateTime()._replace(month=month))

    def getDay(self) -> int:
        return self.getDateTime().day

    def setDay(self, day: int) -> CalendarManager:
        return self.setDateTime(*self.getDateTime()._replace(day=day))

    def getHour(self) -> int:
        return self.getDateTime().hour

    def setHour(self, hour: int) -> CalendarManager:
        return self.setDateTime(*self.getDateTime()._replace(hour=hour))

    def getMinute(self) -> int:
        return self.getDateTime().minute

    def setMinute(self, minute: int) -> CalendarManager:
        return self.setDateTime(*self.getDateTime()._replace(minute=minute))

    def getSecond(self) -> int:
        return self.getDateTime().second

    def setSecond(self, second: int) -> CalendarManager:
        return self.setDateTime(*self.getDateTime()._replace(second=second))

    # UTC getters and setters

    def getUTCDateTime(self) -> DateTime:
        return self._current().timestampToDate(self._timestamp)

    def setUTCDateTime(self, year: int, month: int, day: int, hour: int, minute: int, second: int) -> CalendarManager:
        self._timestamp = self._current().dateToTimestamp(year, month, day, hour, minute, second)

        return self

    def getUTCDate(self) -> Date:
        return Date(*self.getUTCDateTime()[:3])

    def setUTCDate(self, year: int, month: int, day: int) -> CalendarManager:
        return self.setUTCDateTime(year, month, day, *self.getUTCTime())

    def getUTCTime(self) -> Time:
        return Time(*self.getUTCDateTime()[3:])

    def setUTCTime(self, hour: int, minute: int, second: int) -> CalendarManager:
        return self.setUTCDateTime(*self.getUTCDate(), hour, minute, second)

    def getUTCYear(self) -> int:
        return self.getUTCDateTime().year

    def setUTCYear(self, year: int) -> CalendarManager:
        return self.setUTCDateTime(*self.getUTCDateTime()._replace(year=year))

    def getUTCMonth(self) -> int:
        return self.getUTCDateTime().month

    def setUTCMonth(self, month: int) -> CalendarManager:
        return self.setUTCDateTime(*self.getUTCDateTime()._replace(month=month))

    def getUTCDay(self) -> int:
        return self.getUTCDateTime().day

    def setUTCDay(self, day: int) -> CalendarManager:
        return self.setUTCDateTime(*self.getUTCDateTime()._replace(day=day))

    def getUTCHour(self) -> int:
        return self.getUTCDateTime().hour

    def setUTCHour(self, hour: int) -> CalendarManager:
        return self.setUTCDateTime(*self.getUTCDateTime()._replace(hour=hour))

    def getUTCMinute(self) -> int:
        return self.getUTCDateTime().minute

    def setUTCMinute(self, minute: int) -> CalendarManager:
        return self.setUTCDateTime(*self.getUTCDateTime()._replace(minute=minute))

    def getUTCSecond(self) -> int:
        return self.getUTCDateTime().second

    def setUTCSecond(self, second: int) -> CalendarManager:
        return self.setUTCDateTime(*self.getUTCDateTime()._replace(second=second))

    # Position in the week, month and year

    def dayOfWeek(self) -> int:
        """From 0 for Saturday to 6 for Friday."""
        return self._current().dayOfWeek(self._localTimestamp())

    def dayOfYear(self) -> int:
        return self._current().dayOfYear(self._localTimestamp())

    def weekOfMonth(self) -> int:
        return self._current().weekOfMonth(self._localTimestamp())

    def weekOfYear(self) -> int:
        return self._current().weekOfYear(self._localTimestamp())

    def daysInMonth(self) -> int:
        return self._current().daysInMonth(self.getYear(), self.getMonth())

    def isLeapYear(self) -> bool:
        return self._current().isLeap(self.getYear())

    # Addition and subtraction

    def addYear(self, count: int) -> CalendarManager:
        return self.addMonth(count * Constants.MONTHS_PER_YEAR)

    def addMonth(self, count: int) -> CalendarManager:
        """Add months; the day moves back to the end of the month when the month is shorter."""
        date = self.getDateTime()
        years, month = divmod(date.month - 1 + count, Constants.MONTHS_PER_YEAR)
        year, month = date.year + years, month + 1
        day = min(date.day, self._current().daysInMonth(year, month))

        return self.setDateTime(year, month, day, *date[3:])

    def addDay(self, count: int) -> CalendarManager:
        return self.addSecond(count * Constants.DAY_IN_SECONDS)

    def addHour(self, count: int) -> CalendarManager:
        return self.addSecond(count * Constants.HOUR_IN_SECONDS)

    def addMinute(self, count: int) -> CalendarManager:
        return self.addSecond(count * Constants.SECONDS_PER_MINUTE)

    def addSecond(self, count: int) -> CalendarManager:
        self._timestamp += count

        return self

    def subYear(self, count: int) -> CalendarManager:
        return self.addYear(-count)

    def subMonth(self, count: int) -> CalendarManager:
        return self.addMonth(-count)

    def subDay(self, count: int) -> CalendarManager:
        return self.addDay(-count)

    def subHour(self, count: int) -> CalendarManager:
        return self.addHour(-count)

    def subMinute(self, count: int) -> CalendarManager:
        return self.addMinute(-count)

    def subSecond(self, count: int) -> CalendarManager:
        return self.addSecond(-count)

    # Modifiers

    def startOfDay(self) -> CalendarManager:
        return self.setTime(0, 0, 0)

    def endOfDay(self) -> CalendarManager:
        return self.setTime(23, 59, 59)

    def startOfWeek(self) -> CalendarManager:
        """Go to the Saturday of the same week."""
        return self.subDay(self.dayOfWeek()).startOfDay()

    def endOfWeek(self) -> CalendarManager:
        """Go to the Friday of the same week."""
        return self.addDay(Constants.FRIDAY - self.dayOfWeek()).endOfDay()

    def startOfMonth(self) -> CalendarManager:
        return self.setDay(1).startOfDay()

    def endOfMonth(self) -> CalendarManager:
        return self.setDay(self.daysInMonth()).endOfDay()

    def startOfYear(self) -> CalendarManager:
        return self.setDate(self.getYear(), 1, 1).startOfDay()

    def endOfYear(self) -> CalendarManager:
        return self.setDate(self.getYear(), Constants.MONTHS_PER_YEAR, 1).endOfMonth()

    # Comparison

    def equal(self, other: CalendarManager) -> bool:
        return self._timestamp == other._timestamp

    def afterThan(self, other: CalendarManager) -> bool:
        return self._timestamp > other._timestamp

    def afterThanOrEqual(self, other: CalendarManager) -> bool:
        return self._timestamp >= other._timestamp

    def beforeThan(self, other: CalendarManager) -> bool:
        return self._timestamp < other._timestamp

    def beforeThanOrEqual(self, other: CalendarManager) -> bool:
        return self._timestamp <= other._timestamp

    def between(self, start: CalendarManager, end: CalendarManager) -> bool:
        return start._timestamp <= self._timestamp <= end._timestamp

    def min(self, other: CalendarManager) -> CalendarManager:
        return self if self._timestamp <= other._timestamp else other

    def max(self, other: CalendarManager) -> CalendarManager:
        return self if self._timestamp >= other._timestamp else other

    def isWeekday(self) -> bool:
        return not self.isWeekend()

    def isWeekend(self) -> bool:
        return self.isFriday()

    def isSaturday(self) -> bool:
        return self.dayOfWeek() == Constants.SATURDAY

    def isSunday(self) -> bool:
        return self.dayOfWeek() == Constants.SUNDAY

    def isMonday(self) -> bool:
        return self.dayOfWeek() == Constants.MONDAY

    def isTuesday(self) -> bool:
        return self.dayOfWeek() == Constants.TUESDAY

    def isWednesday(self) -> bool:
        return self.dayOfWeek() == Constants.WEDNESDAY

    def isThursday(self) -> bool:
        return self.dayOfWeek() == Constants.THURSDAY

    def isFriday(self) -> bool:
        return self.dayOfWeek() == Constants.FRIDAY

    def isYesterday(self) -> bool:
        return self._daysFrom(int(time.time())) == -1

    def isToday(self) -> bool:
        return self._daysFrom(int(time.time())) == 0

    def isTomorrow(self) -> bool:
        return self._daysFrom(int(time.time())) == 1

    def isPast(self) -> bool:
        """Whether the day is before today."""
        return self._daysFrom(int(time.time())) < 0

    def isFuture(self) -> bool:
        """Whether the day is after today."""
        return self._daysFrom(int(time.time())) > 0

    def isSameDay(self, other: CalendarManager) -> bool:
        """Whether both moments are on the same day in the timezone of this one."""
        return self._daysFrom(other._timestamp) == 0

    def _daysFrom(self, timestamp: int) -> int:
        """Midnights between the given moment and this one, in the timezone of this one."""
        day = (timestamp + self._timezoneOffset) // Constants.DAY_IN_SECONDS

        return self._localTimestamp() // Constants.DAY_IN_SECONDS - day

    # Difference

    def age(self, instance: CalendarManager) -> Interval:
        """Calendar distance to the other moment, split into years, months, days and so on."""
        start = self.min(instance).clone().setTimezoneOffset(self._timezoneOffset)
        end = self.max(instance).clone().setTimezoneOffset(self._timezoneOffset)
        start._calendar = end._calendar = self._current()

        startDate, endDate = start.getDateTime(), end.getDateTime()
        months = (endDate.year - startDate.year) * Constants.MONTHS_PER_YEAR + endDate.month - startDate.month

        if start.clone().addMonth(months).afterThan(end):
            months -= 1

        seconds = start.addMonth(months).diffInSeconds(end)
        days, seconds = divmod(seconds, Constants.DAY_IN_SECONDS)
        hours, seconds = divmod(seconds, Constants.HOUR_IN_SECONDS)
        minutes, seconds = divmod(seconds, Constants.SECONDS_PER_MINUTE)

        return Interval(*divmod(months, Constants.MONTHS_PER_YEAR), days, hours, minutes, seconds)

    def diff(self, instance: CalendarManager) -> Interval:
        """The whole distance expressed in each unit, so one day is also 24 hours and 1440 minutes."""
        return Interval(
            self.diffInYears(instance),
            self.diffInMonths(instance),
            self.diffInDays(instance),
            self.diffInHours(instance),
            self.diffInMinutes(instance),
            self.diffInSeconds(instance),
        )

    def diffInSeconds(self, instance: CalendarManager) -> int:
        return abs(self._timestamp - instance._timestamp)

    def diffInMinutes(self, instance: CalendarManager) -> int:
        return self.diffInSeconds(instance) // Constants.SECONDS_PER_MINUTE

    def diffInHours(self, instance: CalendarManager) -> int:
        return self.diffInSeconds(instance) // Constants.HOUR_IN_SECONDS

    def diffInDays(self, instance: CalendarManager) -> int:
        return self.diffInSeconds(instance) // Constants.DAY_IN_SECONDS

    def diffInMonths(self, instance: CalendarManager) -> int:
        """Difference in average months."""
        return self.diffInSeconds(instance) // Constants.MONTH_IN_SECONDS

    def diffInYears(self, instance: CalendarManager) -> int:
        """Difference in average years."""
        return self.diffInSeconds(instance) // Constants.YEAR_IN_SECONDS

    def diffForHumans(self, instance: CalendarManager) -> str:
        """Describe the other moment as seen from this one, such as '2 day ago' when this one is now."""
        units = ('year', 'month', 'day', 'hour', 'minute', 'second')
        parts = [
            f'{count} {localization.trans(f"diff.{unit}")}'
            for unit, count in zip(units, self.age(instance))
            if count
        ]

        if not parts:
            return localization.trans('diff.now')

        isNow = abs(self._timestamp - time.time()) < Constants.SECONDS_PER_MINUTE

        if instance.beforeThan(self):
            suffix = 'ago' if isNow else 'before'
        else:
            suffix = 'from_now' if isNow else 'after'

        return ' '.join([*parts, localization.trans(f'diff.{suffix}')])
