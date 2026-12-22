from typing import NamedTuple


class Date(NamedTuple):
    year: int
    month: int
    day: int


class Time(NamedTuple):
    hour: int
    minute: int
    second: int


class DateTime(NamedTuple):
    year: int
    month: int
    day: int
    hour: int = 0
    minute: int = 0
    second: int = 0


class Interval(NamedTuple):
    years: int
    months: int
    days: int
    hours: int
    minutes: int
    seconds: int
