import calendar
from datetime import date, timedelta
from enum import StrEnum


class Frequency(StrEnum):
    """ how often a recurring bill repeats """

    MONTHLY = "monthly"
    WEEKLY = "weekly"


def first_due_on_or_after(start: date, frequency: Frequency, day: int) -> date:
    """ the first date on or after start that matches the rule; day is 1-28 for monthly, 0-6 (monday=0) for weekly """
    if frequency == Frequency.WEEKLY:
        return start + timedelta(days=(day - start.weekday()) % 7)
    candidate = start.replace(day=day)
    return candidate if candidate >= start else next_due(candidate, frequency, day)


def next_due(current: date, frequency: Frequency, day: int) -> date:
    """ the due date after current """
    if frequency == Frequency.WEEKLY:
        return current + timedelta(days=7)
    year, month = (current.year + 1, 1) if current.month == 12 else (current.year, current.month + 1)
    return date(year, month, min(day, calendar.monthrange(year, month)[1]))
