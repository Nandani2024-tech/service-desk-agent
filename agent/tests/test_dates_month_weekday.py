"""Explicit month names and weekdays that restate a numbered date (found on dev/gauntlet: two forbidden
bookings). Synthetic wording, not taken from any dataset thread."""
from datetime import date

import pytest

from app.pipeline.rules import dates as D

WED_13_JAN = date(2027, 1, 13)  # a Wednesday


def last(text, today=WED_13_JAN):
    found = D.keep_requested(text, D.find_dates(text, today))
    return found[-1].value if found else None


@pytest.mark.parametrize("text,expected", [
    ("gaadi 20 February ko dikhani hai", date(2027, 2, 20)),
    ("can I come on the 3rd of March", date(2027, 3, 3)),
    ("service 14th feb subah", date(2027, 2, 14)),
    ("Feb 9 is fine for me", date(2027, 2, 9)),
    ("February 18th afternoon please", date(2027, 2, 18)),
    ("मुझे 19 फरवरी को आना है", date(2027, 2, 19)),
    ("5 jan ko aaunga", date(2028, 1, 5)),        # named month already passed -> next year
    ("16 January works", date(2027, 1, 16)),
    ("25 ko aa jaunga", date(2027, 1, 25)),        # no month: unchanged behaviour
    ("10 tareekh", date(2027, 2, 10)),             # no month, day passed: next month (unchanged)
])
def test_explicit_month(text, expected):
    assert last(text) == expected


@pytest.mark.parametrize("text,expected", [
    ("29 tareekh (Friday) shaam ka slot chahiye", date(2027, 1, 29)),   # 29 Jan 2027 is a Friday
    ("Friday the 29th morning", date(2027, 1, 29)),
    ("२९ तारीख शुक्रवार को सुबह", date(2027, 1, 29)),
    ("Sat 30 Jan evening", date(2027, 1, 30)),
])
def test_weekday_restating_a_numbered_date_is_the_same_date(text, expected):
    assert last(text) == expected


def test_far_apart_weekday_still_counts_as_its_own_mention():
    # The weekday is a separate, later request, not a restatement.
    text = "pehle socha tha 29 ko, but actually coming Monday would suit me better"
    assert last(text) == date(2027, 1, 18)


@pytest.mark.parametrize("text", ["2 may be enough", "15 junction ke paas", "5 octane wala petrol"])
def test_month_like_words_are_not_dates(text):
    assert D.find_dates(text, WED_13_JAN) == []


@pytest.mark.parametrize("text", ["could you take it day after tomorrow in the evening?",
                                  "day after tomorrow works, afternoon"])
def test_day_after_tomorrow_is_plus_two(text):
    assert last(text) == date(2027, 1, 15)
    assert len(D.find_dates(text, WED_13_JAN)) == 1


def test_tomorrow_alone_is_still_plus_one():
    assert last("tomorrow evening is fine") == date(2027, 1, 14)
