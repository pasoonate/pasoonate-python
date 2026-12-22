from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .localization import localization

if TYPE_CHECKING:
    from .calendar_manager import CalendarManager


class DateFormat:
    """Base class for custom formatters."""

    _calendar: CalendarManager

    def getCalendar(self) -> CalendarManager:
        return self._calendar

    def setCalendar(self, calendar: CalendarManager) -> None:
        self._calendar = calendar

    def format(self, pattern: str, locale: str | None = None) -> str:
        date = self.getCalendar().getDateTime()

        return f'{date.year}-{date.month}-{date.day} {date.hour}:{date.minute}:{date.second}'


class SimpleDateFormat(DateFormat):
    def format(self, pattern: str, locale: str | None = None) -> str:
        calendar = self.getCalendar()
        date = calendar.getDateTime()
        name = calendar.name()
        dayOfWeek = calendar.dayOfWeek()

        values = {
            'yyyy': str(date.year),
            'yy': f'{date.year % 100:02}',
            'MMMM': localization.trans(f'{name}.month_name.{date.month}', locale),
            'MMM': localization.trans(f'{name}.short_month_name.{date.month}', locale),
            'MM': f'{date.month:02}',
            'M': str(date.month),
            'dddd': localization.trans(f'{name}.day_name.{dayOfWeek}', locale),
            'ddd': localization.trans(f'{name}.short_day_name.{dayOfWeek}', locale),
            'dd': f'{date.day:02}',
            'd': str(date.day),
            'HH': f'{date.hour:02}',
            'H': str(date.hour),
            'mm': f'{date.minute:02}',
            'm': str(date.minute),
            'ss': f'{date.second:02}',
            's': str(date.second),
        }

        # Every run of one repeated character is either a token or literal text.
        return re.sub(r'(.)\1*', lambda run: values.get(run[0], run[0]), pattern, flags=re.DOTALL)
