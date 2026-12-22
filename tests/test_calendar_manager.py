import time

import pytest

from pasoonate import DateFormat, Pasoonate, SimpleDateFormat

FULL = 'yyyy/MM/dd HH:mm:ss'


def jalali(text='1399/01/15 11:22:00'):
    return Pasoonate.make(0, 0).jalali(text)


@pytest.fixture(autouse=True)
def restore_defaults():
    yield
    Pasoonate.setLocale('fa')
    Pasoonate.setFormatter(SimpleDateFormat())


def test_format():
    date = Pasoonate.make(0, 0).gregorian('2021-10-25 13:01:05')

    assert date.format('yy M d H m s') == '21 10 25 13 1 5'
    assert date.jalali().format('dddd, dd MMMM yyyy - H:m') == 'دوشنبه, 03 آبان 1400 - 13:1'
    assert date.format('dddd ddd MMMM MMM', 'en') == 'Monday Mon Aban Abn'
    assert date.shia().format('MMMM', 'en') == 'Rabi al-Awwal'

    Pasoonate.setLocale('en')
    assert date.jalali().format('MMMM') == 'Aban'


def test_custom_formatter():
    Pasoonate.setFormatter(DateFormat())

    assert jalali().format('ignored') == '1399-1-15 11:22:0'


@pytest.mark.parametrize('text, expected', [
    ('1403/10/10 20:12:05', '1403/10/10 20:12:05'),
    ('1403-10-10 20:12:05', '1403/10/10 20:12:05'),
    ('1403/10/10 20:12', '1403/10/10 20:12:00'),
    ('1403/10/10', '1403/10/10 00:00:00'),
    ('۱۴۰۳/۱۰/۱۰', '1403/10/10 00:00:00'),
])
def test_date_given_to_calendar_method(text, expected):
    assert jalali(text).format(FULL) == expected


def test_parse():
    date = Pasoonate.make(0, 0).jalali()

    assert date.parse('dddd, d MMMM yyyy', 'دوشنبه, 3 آبان 1400').getDate() == (1400, 8, 3)
    assert date.parse('yyyy.MM.dd', '1401.02.03').getDate() == (1401, 2, 3)
    assert date.parse('yy/MM/dd', '99/01/01').getYear() % 100 == 99
    assert date.getYear() >= 1400

    for pattern, text in [('yyyy.MM.dd', '1401/02/03'), ('MMMM', 'nothing')]:
        with pytest.raises(ValueError):
            date.parse(pattern, text)


@pytest.mark.parametrize('start, method, count, expected', [
    ('1405/01/31', 'subMonth', 1, '1404/12/29'),
    ('1404/01/31', 'subMonth', 1, '1403/12/30'),
    ('1406/02/31', 'subMonth', 14, '1404/12/29'),
    ('1405/07/30', 'subMonth', 1, '1405/06/30'),
    ('1405/05/15', 'subMonth', 12, '1404/05/15'),
    ('1399/01/31', 'addMonth', 11, '1399/12/30'),
    ('1399/01/31', 'addMonth', -1, '1398/12/29'),
    ('1403/12/30', 'subYear', 1, '1402/12/29'),
    ('1403/12/30', 'subYear', 4, '1399/12/30'),
    ('1403/12/30', 'addYear', 1, '1404/12/29'),
    ('1403/12/30', 'addDay', 1, '1404/01/01'),
    ('1404/01/01', 'subSecond', 1, '1403/12/30'),
])
def test_arithmetic(start, method, count, expected):
    assert getattr(jalali(start), method)(count).format('yyyy/MM/dd') == expected


@pytest.mark.parametrize('method, expected', [
    ('startOfDay', '1399/01/15 00:00:00'),
    ('endOfDay', '1399/01/15 23:59:59'),
    ('startOfWeek', '1399/01/09 00:00:00'),
    ('endOfWeek', '1399/01/15 23:59:59'),
    ('startOfMonth', '1399/01/01 00:00:00'),
    ('endOfMonth', '1399/01/31 23:59:59'),
    ('startOfYear', '1399/01/01 00:00:00'),
    ('endOfYear', '1399/12/30 23:59:59'),
])
def test_modifiers(method, expected):
    assert getattr(jalali(), method)().format(FULL) == expected


def test_year_modifiers_from_a_long_month():
    assert jalali('1404/01/31').endOfYear().getDate() == (1404, 12, 29)
    assert Pasoonate.make(0, 0).shia('1444/02/30').startOfYear().getDate() == (1444, 1, 1)


def test_position():
    date = jalali('1399/11/17')

    assert date.isFriday() and date.isWeekend() and not date.isWeekday()
    assert jalali('1399/01/11').dayOfYear() == 11
    assert jalali('1399/12/11').daysInMonth() == 30
    assert (jalali('1399/01/15').weekOfMonth(), jalali('1399/01/16').weekOfMonth()) == (3, 4)


def test_timezone():
    date = Pasoonate.make(0, 'Asia/Tehran').gregorian()

    assert date.getTimezoneOffset() == 12600
    assert date.getTime() == (3, 30, 0)
    assert date.getUTCTime() == (0, 0, 0)
    assert date.setUTCHour(1).getHour() == 4
    assert Pasoonate.make(1656633600, 'Asia/Tehran').getTimezoneOffset() == 16200
    assert Pasoonate.make(10**14).getTimestamp() == 10**14


def test_relative_days():
    now = Pasoonate.make().jalali()
    yesterday, tomorrow = now.clone().subDay(1), now.clone().addDay(1)

    assert now.isToday() and not now.isPast() and not now.isFuture()
    assert yesterday.isYesterday() and yesterday.isPast() and not yesterday.isToday()
    assert tomorrow.isTomorrow() and tomorrow.isFuture() and not tomorrow.isToday()
    assert now.name() == 'jalali'


def test_same_day_uses_midnight():
    date = jalali('1400/01/01 23:00:00')

    assert date.isSameDay(jalali('1400/01/01 01:00:00'))
    assert not date.isSameDay(jalali('1400/01/02 01:00:00'))


def test_comparison():
    a, b = jalali('1400/01/01'), jalali('1400/01/02')

    assert a.beforeThan(b) and b.afterThan(a) and a.equal(a.clone())
    assert a.min(b) is a and a.max(b) is b
    assert a.between(a, b) and not b.addDay(1).between(a, a)


def test_age_and_diff():
    birthday, today = jalali('1370/12/29 12:00:00'), jalali('1400/01/01 11:00:00')

    assert today.age(birthday) == birthday.age(today) == (29, 0, 1, 23, 0, 0)
    assert jalali('1400/06/31').age(jalali('1400/07/30')) == (0, 1, 0, 0, 0, 0)
    assert jalali('1400/01/03').diff(jalali('1400/01/01')) == (0, 0, 2, 48, 2880, 172800)


def test_diff_for_humans():
    now = Pasoonate.make(None, 0).jalali()
    past, future = now.clone().subHour(2), now.clone().addMinute(5)

    assert now.diffForHumans(past) == '2 ساعت پیش'
    assert now.diffForHumans(now) == 'اکنون'

    Pasoonate.setLocale('en')
    assert now.diffForHumans(future) == '5 minute from now'
    assert past.diffForHumans(now) == '2 hour after'
    assert jalali('1400/02/03').diffForHumans(jalali('1399/01/01')) == '1 year 1 month 2 day before'


def test_clone_is_independent():
    date = jalali()
    copy = date.clone().addDay(1)

    assert copy.name() == 'jalali'
    assert date.getDay() == 15 and copy.getDay() == 16


def test_calendar_is_required():
    with pytest.raises(RuntimeError):
        Pasoonate.make().getYear()

    with pytest.raises(ValueError):
        Pasoonate.make().name('unknown')

    assert Pasoonate.make(int(time.time())).name() == ''
