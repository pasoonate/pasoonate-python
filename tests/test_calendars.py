import pytest

from pasoonate import Pasoonate
from pasoonate.calendars import GregorianCalendar, IslamicCalendar, JalaliCalendar, ShiaCalendar

PATTERN = 'yyyy/MM/dd'


@pytest.mark.parametrize('jalali, gregorian', [
    ('1210/01/01', '1831/03/21'),
    ('1309/12/30', '1931/03/21'),
    ('1310/01/01', '1931/03/22'),
    ('1342/01/01', '1963/03/21'),
    ('1342/03/15', '1963/06/05'),
    ('1342/12/30', '1964/03/20'),
    ('1343/01/01', '1964/03/21'),
    ('1375/12/30', '1997/03/20'),
    ('1376/01/01', '1997/03/21'),
    ('1376/12/29', '1998/03/20'),
    ('1377/01/01', '1998/03/21'),
    ('1403/12/30', '2025/03/20'),
    ('1404/01/01', '2025/03/21'),
    ('1408/01/01', '2029/03/20'),
    ('1408/12/30', '2030/03/20'),
    ('1409/01/01', '2030/03/21'),
    ('1409/07/01', '2030/09/23'),
    ('1409/12/29', '2031/03/20'),
    ('1410/01/01', '2031/03/21'),
    ('1441/12/30', '2063/03/20'),
    ('1442/01/01', '2063/03/21'),
])
def test_jalali_year_boundaries(jalali, gregorian):
    assert Pasoonate.make(0, 0).gregorian().parse(PATTERN, gregorian).jalali().format(PATTERN) == jalali
    assert Pasoonate.make(0, 0).jalali().parse(PATTERN, jalali).gregorian().format(PATTERN) == gregorian


@pytest.mark.parametrize('calendar, years', [
    (GregorianCalendar(), range(1600, 2101)),
    (JalaliCalendar(), range(1100, 1600)),
    (IslamicCalendar(), range(1300, 1601)),
    (ShiaCalendar(), range(1300, 1601)),
])
def test_every_day_follows_the_previous_one(calendar, years):
    days = calendar.dateToDays(years[0], 1, 1)

    for year in years:
        for month in range(1, 13):
            for day in range(1, calendar.daysInMonth(year, month) + 1):
                assert calendar.daysToDate(days) == (year, month, day)
                assert calendar.dateToDays(year, month, day) == days
                days += 1

        assert calendar.dateToDays(year + 1, 1, 1) == days


# Month starts published by the Calendar Center of the University of Tehran.
@pytest.mark.parametrize('shia, gregorian', [
    ('1435/01/01', '2013/11/05'),
    ('1440/01/01', '2018/09/11'),
    ('1440/08/01', '2019/04/07'),
    ('1440/09/01', '2019/05/07'),
    ('1440/10/01', '2019/06/05'),
    ('1440/11/01', '2019/07/04'),
    ('1440/12/01', '2019/08/03'),
    ('1443/01/01', '2021/08/10'),
    ('1443/08/01', '2022/03/04'),
    ('1443/09/01', '2022/04/03'),
    ('1443/10/01', '2022/05/03'),
    ('1443/11/01', '2022/06/01'),
    ('1443/12/01', '2022/07/01'),
    ('1446/02/30', '2024/09/04'),
])
def test_shia_official_dates(shia, gregorian):
    assert Pasoonate.make(0, 0).shia().parse(PATTERN, shia).gregorian().format(PATTERN) == gregorian
    assert Pasoonate.make(0, 0).gregorian().parse(PATTERN, gregorian).shia().format(PATTERN) == shia


def test_leap_years():
    date = Pasoonate.make(0, 0)

    assert all(date.jalali().setDate(year, 1, 1).isLeapYear() for year in (1309, 1342, 1375, 1399, 1403, 1408, 1412))
    assert not any(date.jalali().setDate(year, 1, 1).isLeapYear() for year in (1308, 1341, 1376, 1400, 1404, 1409))
    assert date.gregorian().setDate(2000, 1, 1).isLeapYear()
    assert not date.gregorian().setDate(1900, 1, 1).isLeapYear()
    assert date.shia().setDate(1440, 1, 1).isLeapYear()
    assert not date.shia().setDate(1443, 1, 1).isLeapYear()


def test_julian_day():
    assert Pasoonate.make(0, 0).gregorian().getJulianDayNumber() == 2440587.5

    julianDay = Pasoonate.make(0, 0).jalali().setDateTime(1405, 7, 1, 10, 20, 30).getJulianDayNumber()
    date = Pasoonate.make(0, 0).jalali().setDateTime(1405, 3, 31, 0, 0, 0).setJulianDayNumber(julianDay)

    assert date.getDateTime() == (1405, 7, 1, 10, 20, 30)


def test_month_out_of_range():
    with pytest.raises(ValueError):
        JalaliCalendar().daysInMonth(1400, 13)
