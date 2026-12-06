"""Pure, deterministic logic for the JP Business Days MCP server.

Implements Japan's national-holiday rules programmatically (current law,
i.e. the rules in force since the 2021 amendments):

- Fixed-date holidays (元日, 建国記念の日, 天皇誕生日 Feb 23, 昭和の日,
  憲法記念日, みどりの日, こどもの日, 山の日, 文化の日, 勤労感謝の日).
- "Happy Monday" holidays (成人の日, 海の日, 敬老の日, スポーツの日).
- Vernal / autumnal equinox days via the standard approximation formulas
  used for the Japanese calendar (valid 1980-2099).
- 振替休日 (substitute holiday): when a national holiday falls on a Sunday,
  the next day that is not itself a holiday becomes a holiday.
- 国民の休日 (citizens' holiday): a non-Sunday weekday whose previous and
  next days are both national holidays becomes a holiday.

A business day is a day that is neither Saturday/Sunday nor a holiday
(national, substitute, or citizens'). Everything is computed locally;
no API keys, no external calls.

Supported range: 2022-2099. The one-off Olympic-year shifts of 2020/2021
are not modelled (see NOTES.md).
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

MIN_YEAR = 2022
MAX_YEAR = 2099

WEEKDAYS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKDAYS_JA = ["月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"]

_ONE_DAY = timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """The n-th (1-based) occurrence of weekday (Mon=0) in the given month."""
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (n - 1))


def _vernal_equinox_day(year: int) -> int:
    """Day of March of the vernal equinox (standard approximation, 1980-2099)."""
    return int(20.8431 + 0.242194 * (year - 1980)) - int((year - 1980) / 4)


def _autumnal_equinox_day(year: int) -> int:
    """Day of September of the autumnal equinox (standard approximation, 1980-2099)."""
    return int(23.2488 + 0.242194 * (year - 1980)) - int((year - 1980) / 4)


def _base_holidays(year: int) -> dict[date, tuple[str, str]]:
    """National holidays (国民の祝日) only: date -> (name_en, name_ja)."""
    h: dict[date, tuple[str, str]] = {}

    def add(d: date, en: str, ja: str) -> None:
        h[d] = (en, ja)

    add(date(year, 1, 1), "New Year's Day", "元日")
    add(_nth_weekday(year, 1, 0, 2), "Coming of Age Day", "成人の日")
    add(date(year, 2, 11), "National Foundation Day", "建国記念の日")
    add(date(year, 2, 23), "The Emperor's Birthday", "天皇誕生日")
    add(date(year, 3, _vernal_equinox_day(year)), "Vernal Equinox Day", "春分の日")
    add(date(year, 4, 29), "Showa Day", "昭和の日")
    add(date(year, 5, 3), "Constitution Memorial Day", "憲法記念日")
    add(date(year, 5, 4), "Greenery Day", "みどりの日")
    add(date(year, 5, 5), "Children's Day", "こどもの日")
    add(_nth_weekday(year, 7, 0, 3), "Marine Day", "海の日")
    add(date(year, 8, 11), "Mountain Day", "山の日")
    add(_nth_weekday(year, 9, 0, 3), "Respect for the Aged Day", "敬老の日")
    add(date(year, 9, _autumnal_equinox_day(year)), "Autumnal Equinox Day", "秋分の日")
    add(_nth_weekday(year, 10, 0, 2), "Sports Day", "スポーツの日")
    add(date(year, 11, 3), "Culture Day", "文化の日")
    add(date(year, 11, 23), "Labor Thanksgiving Day", "勤労感謝の日")
    return h


@lru_cache(maxsize=None)
def _holidays_for_year_cached(year: int) -> dict:
    """All holidays (national + substitute + citizens') whose date is in `year`.

    Substitute and citizens' holidays are derived from the base holidays of
    the surrounding years as well, so year boundaries behave correctly.
    """
    base: dict[date, tuple[str, str]] = {}
    for y in (year - 1, year, year + 1):
        base.update(_base_holidays(y))

    # 振替休日: a national holiday on a Sunday pushes a substitute holiday to
    # the next day that is not itself a national holiday (and not already
    # taken by another substitute).
    substitutes: dict[date, tuple[str, str, str]] = {}
    for d in sorted(base):
        if d.weekday() == 6:  # Sunday
            nd = d + _ONE_DAY
            while nd in base or nd in substitutes:
                nd += _ONE_DAY
            en, ja = base[d]
            substitutes[nd] = (f"Substitute Holiday (for {en})", "振替休日", en)

    # 国民の休日: a day that is not a Sunday and not already a holiday, whose
    # previous and next days are both national holidays, becomes a holiday.
    citizens: dict[date, tuple[str, str]] = {}
    d = date(year - 1, 1, 1)
    last = date(year + 1, 12, 31)
    while d <= last:
        if (d.weekday() != 6 and d not in base and d not in substitutes
                and (d - _ONE_DAY) in base and (d + _ONE_DAY) in base):
            citizens[d] = ("Citizens' Holiday", "国民の休日")
        d += _ONE_DAY

    result: dict[date, dict] = {}
    for d, (en, ja) in base.items():
        if d.year == year:
            result[d] = {"name_en": en, "name_ja": ja, "type": "national_holiday"}
    for d, (en, ja, for_en) in substitutes.items():
        if d.year == year:
            result[d] = {"name_en": en, "name_ja": ja, "type": "substitute_holiday",
                         "substitute_for": for_en}
    for d, (en, ja) in citizens.items():
        if d.year == year:
            result[d] = {"name_en": en, "name_ja": ja, "type": "citizens_holiday"}
    return result


def holidays_for_year(year: int) -> dict:
    """Copy of the holiday map for `year`: date -> holiday info dict."""
    return dict(_holidays_for_year_cached(int(year)))


def _holiday_on(d: date) -> dict | None:
    return _holidays_for_year_cached(d.year).get(d)


def _parse_date(value: str) -> date | None:
    try:
        return date.fromisoformat(str(value).strip())
    except (ValueError, TypeError):
        return None


def _year_supported(d: date) -> bool:
    return MIN_YEAR <= d.year <= MAX_YEAR


def _describe(d: date) -> dict:
    hol = _holiday_on(d)
    weekend = d.weekday() >= 5
    is_business = not weekend and hol is None
    if hol is not None:
        reason = "holiday"
    elif weekend:
        reason = "weekend"
    else:
        reason = "business_day"
    return {"date": d.isoformat(),
            "weekday_en": WEEKDAYS_EN[d.weekday()],
            "weekday_ja": WEEKDAYS_JA[d.weekday()],
            "is_business_day": is_business,
            "is_weekend": weekend,
            "is_holiday": hol is not None,
            "holiday": hol,
            "reason": reason}


def is_business_day(date_str: str) -> dict:
    d = _parse_date(date_str)
    if d is None:
        return {"valid": False, "errors": [f"date must be YYYY-MM-DD, got {date_str!r}."]}
    if not _year_supported(d):
        return {"valid": False,
                "errors": [f"Supported years are {MIN_YEAR}-{MAX_YEAR}, got {d.year}."]}
    result = {"valid": True}
    result.update(_describe(d))
    return result


def list_holidays(year: int) -> dict:
    y = int(year)
    if not MIN_YEAR <= y <= MAX_YEAR:
        return {"valid": False,
                "errors": [f"Supported years are {MIN_YEAR}-{MAX_YEAR}, got {y}."]}
    hol = holidays_for_year(y)
    items = []
    for d in sorted(hol):
        info = hol[d]
        entry = {"date": d.isoformat(),
                 "weekday_en": WEEKDAYS_EN[d.weekday()],
                 "weekday_ja": WEEKDAYS_JA[d.weekday()],
                 "name_en": info["name_en"],
                 "name_ja": info["name_ja"],
                 "type": info["type"]}
        if "substitute_for" in info:
            entry["substitute_for"] = info["substitute_for"]
        items.append(entry)
    return {"valid": True, "year": y, "count": len(items), "holidays": items,
            "note": ("Includes substitute holidays (振替休日) and citizens' holidays "
                     "(国民の休日). Rules are the current law; the one-off 2020/2021 "
                     "Olympic-year shifts are not modelled.")}


def business_days_between(start: str, end: str) -> dict:
    s, e = _parse_date(start), _parse_date(end)
    if s is None or e is None:
        return {"valid": False, "errors": ["start and end must be YYYY-MM-DD dates."]}
    if not (_year_supported(s) and _year_supported(e)):
        return {"valid": False,
                "errors": [f"Supported years are {MIN_YEAR}-{MAX_YEAR}."]}
    if e < s:
        return {"valid": False, "errors": ["end must not be before start."]}
    total = business = weekend_days = holiday_weekdays = 0
    holidays_in_range = []
    d = s
    while d <= e:
        total += 1
        hol = _holiday_on(d)
        if hol is not None:
            holidays_in_range.append({"date": d.isoformat(), "name_en": hol["name_en"],
                                      "name_ja": hol["name_ja"], "type": hol["type"]})
        if d.weekday() >= 5:
            weekend_days += 1
        elif hol is not None:
            holiday_weekdays += 1
        else:
            business += 1
        d += _ONE_DAY
    return {"valid": True, "start": s.isoformat(), "end": e.isoformat(),
            "inclusive": True, "total_days": total, "business_days": business,
            "weekend_days": weekend_days, "holiday_weekdays": holiday_weekdays,
            "non_business_days": weekend_days + holiday_weekdays,
            "holidays_in_range": holidays_in_range,
            "note": ("Counts are inclusive of both start and end. A holiday that "
                     "falls on a weekend is counted in weekend_days, not in "
                     "holiday_weekdays, and is still listed in holidays_in_range.")}


def _step_business_days(d: date, n: int) -> date:
    """Move from d by n business days (n may be negative); d itself is not counted."""
    if n == 0:
        return d
    step = _ONE_DAY if n > 0 else -_ONE_DAY
    remaining = abs(n)
    cur = d
    while remaining > 0:
        cur += step
        if cur.weekday() < 5 and _holiday_on(cur) is None:
            remaining -= 1
    return cur


def add_business_days(date_str: str, n: int) -> dict:
    d = _parse_date(date_str)
    if d is None:
        return {"valid": False, "errors": [f"date must be YYYY-MM-DD, got {date_str!r}."]}
    if not _year_supported(d):
        return {"valid": False,
                "errors": [f"Supported years are {MIN_YEAR}-{MAX_YEAR}, got {d.year}."]}
    try:
        count = int(n)
    except (TypeError, ValueError):
        return {"valid": False, "errors": ["n must be an integer."]}
    result_date = _step_business_days(d, count)
    result = {"valid": True, "input_date": d.isoformat(), "business_days_to_move": count,
              "result_date": result_date.isoformat()}
    result.update({k: v for k, v in _describe(result_date).items() if k != "date"})
    return result


def next_business_day(date_str: str) -> dict:
    base = add_business_days(date_str, 1)
    if not base.get("valid"):
        return base
    return {"valid": True, "input_date": base["input_date"],
            "next_business_day": base["result_date"],
            "weekday_en": base["weekday_en"], "weekday_ja": base["weekday_ja"]}


def previous_business_day(date_str: str) -> dict:
    base = add_business_days(date_str, -1)
    if not base.get("valid"):
        return base
    return {"valid": True, "input_date": base["input_date"],
            "previous_business_day": base["result_date"],
            "weekday_en": base["weekday_en"], "weekday_ja": base["weekday_ja"]}
