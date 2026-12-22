# pasoonate-python

Pasoonate provides date-time methods and conversion between calendars. It has the same API as
[pasoonate-php](https://github.com/pasoonate/pasoonate-php) and
[pasoonate-js](https://github.com/pasoonate/pasoonate-js).

Requires Python 3.9 or later.

```bash
pip install git+https://github.com/pasoonate/pasoonate-python
```

```python
from pasoonate import Pasoonate

now = Pasoonate.make()                             # Now, in the timezone of the system
now = Pasoonate.make(1333857600, 'Asia/Tehran')    # A timestamp and a timezone name
now = Pasoonate.make(1333857600, 12600)            # Or an offset in seconds

now.jalali().format('yyyy-MM-dd')                  # 1391-01-20
now.jalali('1398/02/01 20:00:00').gregorian().getDateTime()
# DateTime(year=2019, month=4, day=21, hour=20, minute=0, second=0)

now.jalali().parse('yyyy-MM-dd', '1403-10-10').addDay(3).format('dddd d MMMM yyyy', 'en')
# Thursday 13 Dey 1403
```

Methods change the instance and return it. Use `clone()` to keep the original.

The timezone offset is fixed when the instance is made. It does not follow daylight saving time when the date changes.

## Calendars

| Method | Calendar |
| --- | --- |
| `gregorian()` | Gregorian |
| `jalali()` | Jalali |
| `islamic()` | Arithmetic Hijri calendar |
| `shia()` | Official Hijri calendar of Iran for 1435 to 1448, arithmetic for other years |

Each one accepts an optional date such as `'1403/10/10'` or `'1403-10-10 20:00:00'`.

## Methods

- **Read and change:** `get` and `set` with `Timestamp`, `TimezoneOffset` (seconds), `JulianDayNumber`, `DateTime`,
  `Date`, `Time`, `Year`, `Month`, `Day`, `Hour`, `Minute`, `Second`. The date and time ones also have a UTC form, such
  as `getUTCHour()`.
- **Position:** `dayOfWeek()` (0 for Saturday to 6 for Friday), `dayOfYear()`, `weekOfMonth()`, `weekOfYear()`,
  `daysInMonth()`, `isLeapYear()`
- **Add and subtract:** `add` and `sub` with `Year`, `Month`, `Day`, `Hour`, `Minute`, `Second`
- **Modify:** `startOf` and `endOf` with `Day`, `Week`, `Month`, `Year`
- **Compare:** `equal()`, `afterThan()`, `afterThanOrEqual()`, `beforeThan()`, `beforeThanOrEqual()`, `between()`,
  `min()`, `max()`, `isSameDay()`, `isToday()`, `isYesterday()`, `isTomorrow()`, `isPast()`, `isFuture()`,
  `isWeekday()`, `isWeekend()`, `isSaturday()` to `isFriday()`
- **Difference:** `age()`, `diff()`, `diffForHumans()`, `diffInSeconds()`, `diffInMinutes()`, `diffInHours()`,
  `diffInDays()`, `diffInMonths()`, `diffInYears()`

`setYear()`, `setMonth()` and `setDay()` run into the next month when the day does not exist. `addYear()` and
`addMonth()` stop at the end of the month instead.

## Format

| Token | Meaning | Token | Meaning |
| --- | --- | --- | --- |
| `yyyy`, `yy` | Year | `HH`, `H` | Hour |
| `MMMM`, `MMM` | Month name | `mm`, `m` | Minute |
| `MM`, `M` | Month | `ss`, `s` | Second |
| `dddd`, `ddd` | Day name | `dd`, `d` | Day |

`parse()` uses the same tokens and raises `ValueError` when the text does not match.

Names are in Persian by default. Use `Pasoonate.setLocale('en')` or pass a locale to `format()`.

## Tests

```bash
pip install -e '.[dev]'
pytest
```
