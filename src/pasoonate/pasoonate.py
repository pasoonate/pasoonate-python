from __future__ import annotations

from typing import Any

from .calendar_manager import CalendarManager
from .constants import Constants
from .formatter import DateFormat, SimpleDateFormat
from .localization import localization
from .parser import Parser, SimpleParser


class Pasoonate(Constants):
    localization = localization
    formatter: DateFormat = SimpleDateFormat()
    parser: Parser = SimpleParser()

    @staticmethod
    def make(timestamp: int | None = None, timezoneOffset: int | str | None = None) -> CalendarManager:
        """Create a date.

        The timestamp defaults to now. The timezone is an offset in seconds or a name
        such as 'Asia/Tehran', and defaults to the timezone of the system.
        """
        return CalendarManager(timestamp, timezoneOffset, Pasoonate.formatter, Pasoonate.parser)

    @staticmethod
    def clone(instance: CalendarManager) -> CalendarManager:
        return instance.clone()

    @staticmethod
    def trans(key: str, locale: str | None = None) -> Any:
        return localization.trans(key, locale)

    @staticmethod
    def setLocale(locale: str) -> None:
        localization.setLocale(locale)

    @staticmethod
    def getLocale() -> str:
        return localization.getLocale()

    @staticmethod
    def isLocale(locale: str) -> bool:
        return localization.isLocale(locale)

    @staticmethod
    def setFormatter(formatter: DateFormat) -> None:
        Pasoonate.formatter = formatter

    @staticmethod
    def setParser(parser: Parser) -> None:
        Pasoonate.parser = parser
