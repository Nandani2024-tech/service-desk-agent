"""Dates and windows from Hinglish / Hindi / English text, resolved against the thread's `now`.

Rules (checked against dev labels, see docs/01 §2.3):
- aaj/today = +0, kal/tomorrow/tmrw = +1, parso = +2 (all against `now`, never the wall clock).
  "day after tomorrow" is +2 only: the "tomorrow" inside it is not a second mention (found on dev/gauntlet).
- A weekday alone ("Saturday", "this fri") = the coming one (1..7 days ahead).
- "next <weekday>" / "agle hafte <weekday>" = that weekday in the NEXT calendar week (Mon-Sun):
  next Monday said on Thu 14 = 18; next fri said on Tue 12 = 22.
- A bare day number with a date cue ("19th", "25 ko", "20 tareekh", "21 kar do") = that day in
  now's month, or next month if the day has already passed.
- "se" (from) is NOT a date cue ("phase 1 se" is a place), and a bare "9 baje" is NOT a window
  (it could be night): only explicit am/pm or window words count.
- Windows: subah/morning/9am -> morning; dopahar/afternoon/around 2/2pm -> afternoon;
  shaam/evening/after 5 -> evening. "same time" keeps the previous window.
- Within a message the LAST mention wins; across messages the latest message wins.
- A mention the customer turns down in the same clause ("dopahar mein ghar pe koi nahi hoga",
  "afternoon nahi ho payega", "Saturday won't work") is NOT a request: it is dropped, so a slot the
  dealer offered and the customer refused can never become the booked slot (found on dev/fresh D082).
- A refusal right BEFORE the mention also drops it: "I meant Thursday, not Tuesday", "instead of
  Tuesday"; so does a bare "nahi" right after it ("Tuesday nahi, Thursday").
- An explicit month name next to the day number ("15 February", "Feb 15th", "15 फरवरी") sets the month
  (this year, or next year if that date has passed); without one, the day is in now's month or the next.
  Found on dev/gauntlet: "15 February" said on 14 Jan was read as 15 Jan and booked.
- A weekday that only restates a numbered date ("22 tareekh (Friday)", "Friday the 22nd") is the same
  date, not a second, later mention: it is dropped when it is the numbered date's weekday.
- Pickup + drop in one request ("pick it up in the morning, drop it back in the evening"): the slot is
  the pickup time, so a mention tied to the drop/return is dropped when another mention of the same kind
  is left.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable, Optional

from app.pipeline.rules.lexicon import compile_any, word

WEEKDAYS: dict[int, list[str]] = {
    0: ["monday", "mon", "somvar", "somwar", "सोमवार"],
    1: ["tuesday", "tues", "tue", "mangalvar", "mangalwar", "मंगलवार"],
    2: ["wednesday", "weds", "wed", "budhvar", "budhwar", "बुधवार"],
    3: ["thursday", "thurs", "thur", "thu", "guruvar", "guruwar", "brihaspativar", "गुरुवार", "बृहस्पतिवार"],
    4: ["friday", "fri", "shukravar", "shukrawar", "शुक्रवार"],
    5: ["saturday", "sat", "shanivar", "shaniwar", "शनिवार"],
    6: ["sunday", "sun", "ravivar", "raviwar", "itwar", "itvaar", "रविवार", "इतवार"],
}
_WD_LOOKUP = {alias: wd for wd, aliases in WEEKDAYS.items() for alias in aliases}
_WD_RE = re.compile(word("|".join(sorted(_WD_LOOKUP, key=len, reverse=True))), re.IGNORECASE)
_NOT_WEEKDAY_AFTER = re.compile(r"^\s+(?:sri|shri)\b", re.IGNORECASE)  # "Sat sri akal"
_NEXT_BEFORE = re.compile(r"(?:next|agle\s+hafte|agle\s+week|agle|अगले\s+हफ्ते|अगले)\s*$", re.IGNORECASE)

_RELATIVE = [
    (re.compile(word(r"day\s+after\s+tomorrow|parso|parson|परसों|परसो"), re.IGNORECASE), 2),
    (re.compile(word(r"tomorrow|tmrw|tmr|tomorow|kal|कल"), re.IGNORECASE), 1),
    (re.compile(word(r"today|aaj|aj|आज"), re.IGNORECASE), 0),
]

MONTHS: dict[int, list[str]] = {
    1: ["january", "jan", "जनवरी"], 2: ["february", "feb", "फरवरी", "फ़रवरी"], 3: ["march", "mar", "मार्च"],
    4: ["april", "apr", "अप्रैल"], 5: ["may", "मई"], 6: ["june", "jun", "जून"], 7: ["july", "jul", "जुलाई"],
    8: ["august", "aug", "अगस्त"], 9: ["september", "sept", "sep", "सितंबर", "सितम्बर"],
    10: ["october", "oct", "अक्टूबर"], 11: ["november", "nov", "नवंबर", "नवम्बर"],
    12: ["december", "dec", "दिसंबर", "दिसम्बर"],
}
_MONTH_LOOKUP = {alias: mo for mo, aliases in MONTHS.items() for alias in aliases}
# "may" alone is left out ("2 may be enough"); "मई" and the other names stay.
_MONTHS = "|".join(a for a in sorted(_MONTH_LOOKUP, key=len, reverse=True) if a != "may")
# Month right after the number: "15 Feb", "15th of February", "15-feb", "15 फरवरी".
_MONTH_AFTER = re.compile(rf"^(?:st|nd|rd|th)?\s*(?:-|of\s+)?\s*({_MONTHS})(?![\wऀ-ॿ])", re.IGNORECASE)
# Month right before the number: "Feb 15", "February 15th". Short forms that are common words are left out.
_MONTH_BEFORE = re.compile(
    rf"(?<![\wऀ-ॿ])({'|'.join(a for a in sorted(_MONTH_LOOKUP, key=len, reverse=True) if a not in ('may', 'mar', 'jun', 'jul'))})"
    rf"\.?\s+$", re.IGNORECASE)
_WEEKDAY_RESTATE_REACH = 20  # chars between a numbered date and a weekday that restates it
_WINDOW_WORDS = r"subah|morning|dopahar|afternoon|shaam|sham|evening|सुबह|दोपहर|शाम"
_ORDINAL_OR_CUE = re.compile(
    rf"^(?:st|nd|rd|th)|^\s*(?:-|\s)?(?:{_MONTHS})(?![\wऀ-ॿ])|^\s+(?:ko|tareekh|tarikh|तारीख|wala|wali|kar\s+do|kar\s+dena|karo|"
    rf"{_WINDOW_WORDS})(?![\wऀ-ॿ])|^\s+(?:को|तारीख)",
    re.IGNORECASE)
_THE_BEFORE = re.compile(r"(?:\bthe|\bon)\s+$", re.IGNORECASE)
# "15th cross", "27th main", "5th block", "6th फेज़": Bengaluru addresses, not dates.
_ADDRESS_AFTER = re.compile(
    r"^(?:st|nd|rd|th)?\s*(?:cross|main|block|phase|stage|sector|floor|road|street|avenue|lane|layout|"
    r"क्रॉस|मेन|ब्लॉक|फेज़|फेज|सेक्टर|मंजिल|रोड)", re.IGNORECASE)

_WINDOWS = [
    ("morning", re.compile(word(r"morning|subah|subha|सुबह|\d{1,2}\s*(?:am|a\.m\.)"), re.IGNORECASE)),
    ("afternoon", re.compile(word(r"afternoon|dopahar|dopehar|दोपहर|noon|(?:12|1|2|3|4)\s*(?:pm|p\.m\.)|around\s+[1-4]"),
                             re.IGNORECASE)),
    ("evening", re.compile(word(r"evening|shaam|sham|शाम|(?:5|6|7|8)\s*(?:pm|p\.m\.)|after\s+[5-7]"), re.IGNORECASE)),
]
_VAGUE = compile_any(r"kabhi\s+bhi", r"any\s*(?:day|time)\s+next\s+week", r"next\s+week\s+(?:any|some)",
                     r"agle\s+hafte\s+kabhi", r"koi\s+bhi\s+din", r"कभी\s+भी", r"whenever", r"jab\s+bhi")
_NEXT_WEEK_ALONE = compile_any(r"next\s+week", r"agle\s+hafte", r"अगले\s+हफ्ते")
THIS_WEEK = compile_any(r"this\s+week", r"is\s+hafte", r"इस\s+हफ्ते", r"weekend", r"वीकेंड", r"is\s+week")
TODAY_TOMORROW = compile_any(word(r"today|tomorrow|tmrw|aaj|kal|आज|कल"))
NO_RUSH = compile_any(r"koi\s+jaldi\s+nahi", r"कोई\s+जल्दी\s+नहीं", r"no\s+rush", r"no\s+hurry", r"jaldi\s+nahi\s+hai")


# Refusal words AFTER a date/window in the same clause. Negation BEFORE the mention is a reply to the
# dealer ("nahi, subah hi chahiye") and keeps the mention.
_REFUSAL = compile_any(
    r"nahi\s+(?:ho\s+pa\w*|hoga|hogi|chalega|chalegi|ho\s+sak\w*|banega|jamega|possible|aa\s+pa\w*)",
    r"nahin\s+(?:ho\s+pa\w*|hoga|chalega)", r"koi\s+nahi\s+hoga", r"meeting\s+hai", r"\bbusy\b",
    r"नहीं\s+(?:हो\s+पा\w*|होगा|चलेगा|आ\s+पा\w*)", r"कोई\s+नहीं\s+होगा",
    r"(?:won'?t|doesn'?t|does\s+not|will\s+not|wouldn'?t)\s+work", r"not\s+(?:possible|convenient|free|okay|ok)\b",
    r"can'?t\s+(?:make|come|do)", r"cannot\s+(?:make|come|do)", r"\bnot\s+(?:that|this)\s+(?:day|time|slot)")
_CLAUSE_END = re.compile(r"[.,;!?\u0964\n]|(?<![\wऀ-ॿ])(?:but|lekin|magar|however)(?![\wऀ-ॿ])", re.IGNORECASE)
_REFUSAL_REACH = 45  # chars after the mention


# Negation immediately before the mention ("not Tuesday", "not on the 19th", "instead of Tuesday").
# Hindi "nahi" BEFORE a mention stays a reply to the dealer ("nahi, subah hi chahiye") and keeps it.
_REFUSED_BEFORE = re.compile(r"(?:\bnot|\binstead\s+of|\brather\s+than)\s+(?:on\s+|the\s+|this\s+|coming\s+)*$",
                             re.IGNORECASE)
# A bare "nahi" right after the mention ("Tuesday nahi, Thursday chalega").
_NAHI_RIGHT_AFTER = re.compile(r"^[\wऀ-ॿ]*\s*(?:ko\s+|को\s+)?(?:nahi|nahin|नहीं)(?![\wऀ-ॿ])", re.IGNORECASE)


def refused(text: str, pos: int) -> bool:
    """True if the customer turns down the date/window mentioned at `pos` (same clause, either side)."""
    if _REFUSED_BEFORE.search(text[max(0, pos - 25):pos]):
        return True
    if _NAHI_RIGHT_AFTER.match(text[pos:pos + 30]):
        return True
    tail = text[pos:pos + _REFUSAL_REACH]
    end = _CLAUSE_END.search(tail, 1)
    return bool(_REFUSAL.search(tail[:end.start()] if end else tail))


# Drop/return of the car after the job: in a pickup + drop request this time is not the slot.
_DROP_AFTER = compile_any(r"^(?:(?!\b(?:and|aur|then|phir|but)\b)[^.,;!?\u0964\n]){0,20}?(?:wapas|waapas|vapas|वापस|chhod\w*|chod\w*|छोड़\w*|drop\w*|"
                          r"deliver\w*|return\w*|bring\s+(?:it\s+)?back)")
_DROP_BEFORE = compile_any(r"(?:drop\w*|deliver\w*|return\w*|bring\s+(?:it\s+)?back|wapas|vapas|वापस)"
                           r"(?:\s+(?:it|the\s+car|back))*\s+(?:by|in\s+the|at|on|around)?\s*$")
_PICKUP_CUE = compile_any(r"pick\s*-?\s*up", r"pick\s+(?:it|the\s+car)\s+up", r"\bcollect", r"utha\s*l\w*",
                          r"le\s+ja\w*", r"उठा", r"ले\s+जा")


def _is_drop_time(text: str, pos: int) -> bool:
    return bool(_DROP_AFTER.search(text[pos:pos + 45]) or _DROP_BEFORE.search(text[max(0, pos - 30):pos]))


def keep_requested(text: str, mentions: list["Mention"]) -> list["Mention"]:
    """Mentions the customer actually requests: refused ones dropped; in a pickup + drop request the
    drop/return time is dropped when another mention of the same kind remains."""
    kept = [m for m in mentions if not refused(text, m.pos)]
    if len(kept) > 1 and _PICKUP_CUE.search(text):
        pickup_side = [m for m in kept if not _is_drop_time(text, m.pos)]
        if pickup_side:
            kept = pickup_side
    return kept


@dataclass
class Mention:
    pos: int
    kind: str  # "date" | "window"
    value: object


@dataclass
class SlotState:
    date: Optional[date] = None
    window: Optional[str] = None
    vague: bool = False
    source_msg: Optional[str] = None  # id of the message that last changed the slot

    @property
    def complete(self) -> bool:
        return self.date is not None and self.window is not None


def coming_weekday(today: date, wd: int) -> date:
    delta = (wd - today.weekday()) % 7
    return today + timedelta(days=delta or 7)


def next_week_weekday(today: date, wd: int) -> date:
    next_monday = today + timedelta(days=7 - today.weekday())
    return next_monday + timedelta(days=wd)


def day_number_to_date(today: date, day: int) -> Optional[date]:
    year, month = today.year, today.month
    if day < today.day:
        month += 1
        if month == 13:
            year, month = year + 1, 1
    try:
        return date(year, month, day)
    except ValueError:
        return None


def explicit_month_date(today: date, month: int, day: int) -> Optional[date]:
    """Day + named month: this year, or next year if that date has already passed."""
    for year in (today.year, today.year + 1):
        try:
            d = date(year, month, day)
        except ValueError:
            return None
        if d >= today:
            return d
    return None


def find_dates(text: str, today: date) -> list[Mention]:
    out: list[Mention] = []
    weekdays: list[tuple[int, int, int, Mention]] = []  # (start, end, weekday, mention)
    for m in _WD_RE.finditer(text):
        if _NOT_WEEKDAY_AFTER.match(text[m.end():]):
            continue
        wd = _WD_LOOKUP[m.group(0).lower()]
        before = text[max(0, m.start() - 14):m.start()]
        d = next_week_weekday(today, wd) if _NEXT_BEFORE.search(before) else coming_weekday(today, wd)
        weekdays.append((m.start(), m.end(), wd, Mention(m.start(), "date", d)))
    # Longest phrase first; a shorter word inside it ("tomorrow" in "day after tomorrow") is not a second mention.
    taken: list[tuple[int, int]] = []
    for rx, offset in _RELATIVE:
        for m in rx.finditer(text):
            if any(a <= m.start() < b for a, b in taken):
                continue
            taken.append(m.span())
            out.append(Mention(m.start(), "date", today + timedelta(days=offset)))
    numbered: list[tuple[int, int, Mention]] = []  # (start, end, mention)
    for m in re.finditer(r"(?<![\d\w.,:/₹])(\d{1,2})(?![\d])", text):
        day = int(m.group(1))
        if not 1 <= day <= 31:
            continue
        after, before = text[m.end():m.end() + 16], text[max(0, m.start() - 5):m.start()]
        if _ADDRESS_AFTER.match(after):
            continue
        mo_after = _MONTH_AFTER.match(text[m.end():m.end() + 20])
        mo_before = _MONTH_BEFORE.search(text[max(0, m.start() - 12):m.start()])
        if not (_ORDINAL_OR_CUE.match(after) or _THE_BEFORE.search(before) or mo_before):
            continue
        mo = mo_after or mo_before
        d = (explicit_month_date(today, _MONTH_LOOKUP[mo.group(1).lower()], day) if mo
             else day_number_to_date(today, day))
        if d:
            mention = Mention(m.start(), "date", d)
            out.append(mention)
            numbered.append((m.start(), m.end(), mention))
    for w_start, w_end, wd, mention in weekdays:
        restates = any(n.value.weekday() == wd and (0 <= w_start - n_end <= _WEEKDAY_RESTATE_REACH
                                                    or 0 <= n_start - w_end <= _WEEKDAY_RESTATE_REACH)
                       for n_start, n_end, n in numbered)
        if not restates:
            out.append(mention)
    return sorted(out, key=lambda x: x.pos)


def find_windows(text: str) -> list[Mention]:
    out = [Mention(m.start(), "window", name) for name, rx in _WINDOWS for m in rx.finditer(text)]
    return sorted(out, key=lambda x: x.pos)


def resolve_slot(messages: Iterable[tuple[str, str]], today: date) -> SlotState:
    """messages: (message_id, text) of trusted customer messages, oldest first."""
    st = SlotState()
    for mid, text in messages:
        dates = keep_requested(text, find_dates(text, today))
        windows = keep_requested(text, find_windows(text))
        vague = bool(_VAGUE.search(text)) or (bool(_NEXT_WEEK_ALONE.search(text)) and not dates)
        if vague and not windows:
            # "next week kabhi bhi shift kar do": the customer wants a change but gave no usable slot.
            last_date_pos = dates[-1].pos if dates else -1
            vague_pos = (_VAGUE.search(text) or _NEXT_WEEK_ALONE.search(text)).start()
            if vague_pos > last_date_pos:
                st = SlotState(vague=True, source_msg=mid)
                continue
        if dates:
            st.date = dates[-1].value
            st.vague = False
            st.source_msg = mid
            if windows:
                st.window = windows[-1].value
            # No window in this message ("same time", or only the day moved): keep the earlier window.
        elif windows:
            st.window = windows[-1].value
            st.source_msg = mid
    return st


def days_until(d: date, today: date) -> int:
    return (d - today).days
