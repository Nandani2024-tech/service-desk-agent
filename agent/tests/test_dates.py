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


# ---- Refused slots never become the requested slot (general rule; bug first seen on dev/fresh) ----
# Synthetic texts written for this test, not copied from any dev or fresh thread.
def _slot(msgs, today=THU_14):
    return D.resolve_slot([(f"m{i}", t) for i, t in enumerate(msgs)], today)


@pytest.mark.parametrize("msgs,exp_date,exp_window", [
    # customer asks morning, then turns down the afternoon the dealer offered -> morning stays
    (["Friday subah gaadi le aaunga", "dopahar ko ghar pe koi nahi hoga sir"], date(2027, 1, 15), "morning"),
    (["Friday subah gaadi le aaunga", "shaam ko bilkul nahi ho payega"], date(2027, 1, 15), "morning"),
    (["Can I come Friday morning?", "Afternoon won't work for me, sorry"], date(2027, 1, 15), "morning"),
    (["Friday morning please", "evening not possible"], date(2027, 1, 15), "morning"),
    # refusal of one day, acceptance of another in the same message -> the accepted one
    (["20 tareekh subah?", "20 bhi nahi ho payega, 22 subah kar do"], date(2027, 1, 22), "morning"),
    (["dopahar mein meeting hai. shaam rakh do Friday"], date(2027, 1, 15), "evening"),
    # negation BEFORE the mention is a reply to the dealer, not a refusal of the mention
    (["Friday dopahar?", "nahi, subah hi chahiye"], date(2027, 1, 15), "morning"),
])
def test_refused_mentions_are_dropped(msgs, exp_date, exp_window):
    st = _slot(msgs)
    assert (st.date, st.window) == (exp_date, exp_window)


def test_only_refused_window_leaves_slot_unchanged():
    # Customer asked Saturday morning; refusing the dealer's afternoon must not create a new window.
    st = _slot(["Sat morning pickup ho jayega?", "afternoon mein koi nahi hoga, sochta hu"], THU_14)
    assert (st.date, st.window) == (date(2027, 1, 16), "morning")


# ---- Fix 1: refusal BEFORE the mention ("Y, not X" / "instead of X" / bare "X nahi") ----
@pytest.mark.parametrize("msgs,exp_date,exp_window", [
    (["Monday evening slot please", "Sorry, make it Wednesday, not Monday. Same time."], date(2027, 1, 20), "evening"),
    (["Can you do Friday instead of Saturday, morning?"], date(2027, 1, 15), "morning"),
    (["Saturday nahi, Friday subah rakh do"], date(2027, 1, 15), "morning"),
    (["Not on the 19th, the 21st afternoon works"], date(2027, 1, 21), "afternoon"),
    # a plain request is untouched, and Hindi "nahi" before a mention still keeps it
    (["Friday dopahar?", "nahi, subah hi chahiye"], date(2027, 1, 15), "morning"),
    (["Is Monday afternoon free? Not too early please"], date(2027, 1, 18), "afternoon"),
])
def test_refusal_before_mention(msgs, exp_date, exp_window):
    st = _slot(msgs)
    assert (st.date, st.window) == (exp_date, exp_window)


# ---- Fix 9: pickup + drop in one request -> the pickup time is the slot ----
@pytest.mark.parametrize("msgs,exp_window", [
    (["Please pick up the car Friday morning and drop it back in the evening"], "morning"),
    (["Friday subah ghar se utha lena, shaam ko wapas chhod dena"], "morning"),
    (["Pickup Friday afternoon, deliver it back by evening"], "afternoon"),
    # no pickup cue: plain last-mention rule (self drop-off of the car is not a drop time)
    (["I'll drop the car Friday morning, evening is better actually"], "evening"),
])
def test_pickup_time_is_the_slot(msgs, exp_window):
    st = _slot(msgs)
    assert (st.date, st.window) == (date(2027, 1, 15), exp_window)
