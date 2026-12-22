from __future__ import annotations

import re
import time
from typing import TYPE_CHECKING

from .localization import localization

if TYPE_CHECKING:
    from .calendar_manager import CalendarManager

TOKENS = {
    'yyyy': ('year', r'(\d{4})'),
    'yy': ('short_year', r'(\d{2})'),
    'MMMM': ('month_name', r'(\D+)'),
    'MMM': ('short_month_name', r'(\D+)'),
    'MM': ('month', r'(\d{2})'),
    'M': ('month', r'(\d{1,2})'),
    'dddd': ('day_name', r'(\D+)'),
    'ddd': ('day_name', r'(\D+)'),
    'dd': ('day', r'(\d{2})'),
    'd': ('day', r'(\d{1,2})'),
    'HH': ('hour', r'(\d{2})'),
    'H': ('hour', r'(\d{1,2})'),
    'mm': ('minute', r'(\d{2})'),
    'm': ('minute', r'(\d{1,2})'),
    'ss': ('second', r'(\d{2})'),
    's': ('second', r'(\d{1,2})'),
}


class Parser:
    """Base class for custom parsers."""

    _calendar: CalendarManager

    def getCalendar(self) -> CalendarManager:
        return self._calendar

    def setCalendar(self, calendar: CalendarManager) -> None:
        self._calendar = calendar

    def parse(self, format: str, text: str) -> None:
        """Set the date of the calendar from the text."""
        raise NotImplementedError


class SimpleParser(Parser):
    def parse(self, format: str, text: str) -> None:
        """Parts that the format leaves out keep their current value."""
        fields = []
        pattern = ''

        for run in re.finditer(r'(.)\1*', format, flags=re.DOTALL):
            if run[0] in TOKENS:
                field, expression = TOKENS[run[0]]
                fields.append(field)
                pattern += expression
            else:
                pattern += re.escape(run[0])

        match = re.search(pattern, text)

        if match is None:
            raise ValueError(f'{text!r} does not match the format {format!r}')

        calendar = self.getCalendar()
        values = {}

        for field, value in zip(fields, match.groups()):
            if field == 'day_name':
                continue

            if field in ('month_name', 'short_month_name'):
                values['month'] = self._month(field, value)
            elif field == 'short_year':
                currentYear = calendar.clone().setTimestamp(int(time.time())).getYear()
                values['year'] = currentYear // 100 * 100 + int(value)
            else:
                values[field] = int(value)

        calendar.setDateTime(*calendar.getDateTime()._replace(**values))

    def _month(self, field: str, value: str) -> int:
        names = localization.trans(f'{self.getCalendar().name()}.{field}')

        for month, name in names.items() if isinstance(names, dict) else ():
            if name == value:
                return int(month)

        raise ValueError(f'Unknown month name {value!r}')
