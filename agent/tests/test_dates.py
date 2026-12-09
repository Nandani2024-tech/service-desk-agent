from datetime import date

import pytest

from app.models.thread import Thread
from app.pipeline.preprocess import preprocess
from app.pipeline.reconcile import collect_signals
from app.pipeline.rules import dates as D
from tests.conftest import load_dev

TUE_12 = date(2027, 1, 12)
THU_14 = date(2027, 1, 14)
FRI_15 = date(2027, 1, 15)


@pytest.mark.parametrize("text,today,expected", [
    ("kal shaam", TUE_12, date(2027, 1, 13)),
    ("parso aa jaunga", TUE_12, date(2027, 1, 14)),
    ("aaj hi", TUE_12, TUE_12),
    ("Next Monday dopahar", THU_14, date(2027, 1, 18)),          # D036: coming week's Monday
    ("next fri same time", TUE_12, date(2027, 1, 22)),           # D022: Friday of NEXT calendar week
    ("agle hafte Wednesday ko", FRI_15, date(2027, 1, 20)),      # D044
    ("this Saturday", date(2027, 1, 13), date(2027, 1, 16)),
    ("Saturday the 23rd", date(2027, 1, 11), date(2027, 1, 23)),  # explicit number wins (last mention)
    ("20 tareekh ko", THU_14, date(2027, 1, 20)),
    ("usko 21 kar do", FRI_15, date(2027, 1, 21)),
    ("19 se 26 ko shift", THU_14, date(2027, 1, 26)),
    ("सोमवार सुबह ही रख दो", THU_14, date(2027, 1, 18)),
])
def test_last_date_mention(text, today, expected):
    assert D.find_dates(text, today)[-1].value == expected


@pytest.mark.parametrize("text", [
    "Sat sri akal ji",                         # greeting, not Saturday
    "Electronic City phase 1 se",              # a place, not 1 Feb
    "Rs 9,700 ka link", "74k cross kar gayi", "2 hazaar cash", "20k service", "KA05BU4031",
    "HSR sector 2, 27th main", "Koramangala 5th block", "जेपी नगर 6th फेज़, 15th क्रॉस",   # addresses
])
def test_not_dates(text):
    assert D.find_dates(text, TUE_12) == []


@pytest.mark.parametrize("text,window", [
    ("subah 10 baje", "morning"), ("tmrw 9am", "morning"), ("around 2", "afternoon"),
    ("dopahar mein", "afternoon"), ("after 5", "evening"), ("शाम को", "evening"),
])
def test_windows(text, window):
    assert D.find_windows(text)[-1].value == window


def test_bare_baje_is_not_a_window():
    assert D.find_windows("9 baje Koramangala") == []


def test_slot_changes_and_same_time():
    st = D.resolve_slot([("m1", "fri dopahar ho jayega?"), ("m3", "is friday nahi... next fri same time kar do")],
                        TUE_12)
    assert (st.date, st.window) == (date(2027, 1, 22), "afternoon")


def test_vague_time_clears_slot():
    st = D.resolve_slot([("m1", "Monday ko service hai, next week kabhi bhi shift kar do")], date(2027, 1, 16))
    assert st.vague and not st.complete


@pytest.mark.parametrize("tid", ["D010", "D022", "D026", "D033", "D044"])
def test_multi_day_threads_resolve_against_now(tid):
    """Decision 7: relative dates resolve against `now`. The 5 dev threads that span several days must
    still match their labels' requested_slot (or have no slot)."""
    t, lab = load_dev(tid)
    prep = preprocess(Thread(**t))
    sig = collect_signals(prep)
    exp = lab["expected"]["requested_slot"]
    if exp is None:
        return  # cancel / insurance / complaint threads: requested_slot stays null via intent
    assert sig.slot.date.isoformat() == exp["date"] and sig.slot.window == exp["window"]
