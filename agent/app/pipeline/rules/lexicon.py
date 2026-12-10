"""Keyword lists for Hinglish / Hindi / English, in one place so they're easy to tune.

Matching helpers treat Devanagari as word characters, because Python's \\b does not handle
Devanagari vowel signs reliably ("पंच" must not match inside "पंचर").
"""
from __future__ import annotations

import re

_W = r"[\wऀ-ॿ]"


def word(pattern: str) -> str:
    """Wrap a pattern with word boundaries that also understand Devanagari."""
    return rf"(?<!{_W})(?:{pattern})(?!{_W})"


def compile_words(*patterns: str) -> re.Pattern:
    return re.compile("|".join(word(p) for p in patterns), re.IGNORECASE)


def compile_any(*patterns: str) -> re.Pattern:
    """Plain substring-style patterns (no boundaries), case-insensitive."""
    return re.compile("|".join(f"(?:{p})" for p in patterns), re.IGNORECASE)


# ---- Car models: canonical name (as in customer_lookup) -> aliases seen in text --------------
MODEL_ALIASES: dict[str, list[str]] = {
    "Maruti Dzire": ["dzire", "desire", "डिज़ायर", "डिजायर"],
    "Maruti Baleno": ["baleno", "बलेनो"],
    "Maruti Swift": ["swift", "स्विफ्ट"],
    "Maruti Brezza": ["brezza", "vitara brezza", "ब्रेज़ा", "ब्रेजा"],
    "Maruti Ertiga": ["ertiga", "अर्टिगा"],
    "Maruti Wagon R": ["wagon ?r", "wagonr", "वैगन आर"],
    "Hyundai Creta": ["creta", "क्रेटा"],
    "Hyundai Verna": ["verna", "वरना", "वेरना"],
    "Hyundai Venue": ["venue", "वेन्यू"],
    "Hyundai i20": ["i20", "i 20", "आई20", "आई 20"],
    "Kia Seltos": ["seltos", "सेल्टोस"],
    "Kia Sonet": ["sonet", "सोनेट"],
    "Tata Nexon": ["nexon", "नेक्सन", "नेक्सॉन"],
    "Tata Punch": ["punch", "पंच"],
    "Tata Harrier": ["harrier", "हैरियर"],
    "Toyota Glanza": ["glanza", "ग्लैंज़ा", "ग्लैंजा", "ग्लांजा"],
    "Toyota Innova Crysta": ["innova crysta", "innova", "crysta", "इनोवा"],
    "Toyota Fortuner": ["fortuner", "फॉर्च्यूनर"],
    "Mahindra Scorpio-N": ["scorpio-n", "scorpio n", "scorpio", "स्कॉर्पियो"],
    "Mahindra XUV700": ["xuv ?700", "xuv-700", "एक्सयूवी 700"],
    "Mahindra Thar": ["thar", "थार"],
    "MG Hector": ["hector", "हेक्टर"],
    "Honda City": ["honda city", "होंडा सिटी"],
    "Honda Amaze": ["amaze", "अमेज़"],
}

# Text right after a model mention that means "not this car" ("Baleno nahi", "The Nexon is fine").
MODEL_NEGATION_AFTER = re.compile(
    r"^[\s,.!]*(?:abhi\s+|bilkul\s+)?(?:nahi|nahin|नहीं|नही|theek hai|thik hai|ठीक है|is fine|is ok|"
    r"is okay|is good|chal rahi hai)", re.IGNORECASE)

# ---- Intent markers ---------------------------------------------------------------------------
CANCEL = compile_words(r"cancel", r"cancel\s*kar\w*", r"रद्द", r"कैंसिल", r"कैंसल")
RESCHEDULE_DIRECT = compile_words(r"reschedule\w*", r"postpone\w*", r"prepone\w*", r"shift", r"शिफ्ट")
EXISTING_BOOKING = compile_any(
    r"booked\s+hai", r"booking\s+hai", r"\bis\s+booked\b", r"already\s+booked", r"my\s+(?:service\s+)?booking",
    r"ki\s+service\s+hai\b", r"service\s+\S+\s+ko\s+hai\b", r"service\s+\S+\s+(?:ka|ki)\s+tha\b",
    r"service\s+(?:kal|parso|aaj)\s+ka\s+tha", r"बुक\s+है", r"की\s+सर्विस\s+है")
CHANGE_VERB = compile_any(r"\bkar\s+do\b", r"kar\s+sakte", r"\bkaro\b", r"\bchange\b", r"\binstead\b",
                          r"ki\s+jagah", r"\bmove\b", r"कर\s+दो", r"कर\s+दीजिए")
COMPLAINT = compile_any(
    r"grease", r"daag", r"disappoint", r"complain", r"not\s+happy", r"\bdamage", r"missing", r"chori",
    r"abhi\s+bhi\s+gaadi", r"still\s+(?:not|the\s+same)", r"since\s+(?:the\s+|yesterday'?s\s+|last\s+)?service",
    r"service\s+ke\s+baad", r"ke\s+baad\s+se", r"तब\s+से", r"poor\s+service", r"worst", r"शिकायत",
    r"overcharg", r"cheat")
INSURANCE = compile_any(r"insurance", r"इंश्योरेंस", r"इन्श्योरेंस", r"बीमा", r"\bpolicy\b", r"पॉलिसी", r"\brenew")
STATUS = compile_any(
    r"kab\s+tak", r"kab\s+milegi", r"kab\s+milega", r"\bready\b", r"ho\s+gayi\s+kya", r"ho\s+gaya\s+kya",
    r"hui\s+kya", r"part\w*\s+(?:aaya|aa\s+gaye|aa\s+gaya|ka\s+kya)", r"कब\s+तक", r"मिलेगी", r"पार्ट्स",
    r"\bstatus\b", r"when\s+will\s+(?:my|the|it)", r"how\s+long\s+will")
PICKUP = compile_any(r"pick\s*-?\s*up", r"pick\s+kar", r"pickup", r"\bdrop\s+(?:chahiye|kar)", r"doorstep",
                     r"पिकअप", r"ghar\s+se\s+le")
SELF_DRIVE = compile_any(r"drive\s+in\s+myself", r"come\s+myself", r"khud\s+(?:aa|le)", r"self[-\s]drive",
                         r"i'?ll\s+drive")
BOOKING = compile_any(
    r"\bbook", r"\bslot", r"servic\w*\s+karwa", r"servic\w*\s+karni", r"karwana\s+hai", r"karwani\s+hai",
    r"service\s+.{0,25}karwa", r"\bserviced\b", r"\bbring\b", r"le\s+aa\w*", r"aa\s+jaun\w*", r"aa\s+jaau\w*",
    r"drop\s+it", r"inspection", r"appointment", r"dikhana", r"सर्विस.{0,25}करवा", r"बुक", r"आ\s+जाऊ",
    r"service\s+due", r"get\s+(?:my|the)\s+\w+\s+(?:checked|serviced)", r"come\s+in")
# Strong payment words beat status words ("24,000 ka bakaya ... kab tak bharna hai" is about paying).
PAYMENT_STRONG = compile_any(r"\bbill", r"payment", r"बकाया", r"bakaya", r"invoice", r"\bupi\b", r"refund",
                             r"बिल", r"भुगतान", r"\bdues?\b")
PAYMENT = compile_any(r"\bbill", r"payment", r"\bpay\b", r"pending", r"बकाया", r"bakaya", r"invoice", r"\bupi\b",
                      r"refund", r"बिल", r"भुगतान", r"\bdues?\b", r"paise")

# ---- Issue categories (first match wins, order matters) ----------------------------------------
ISSUE_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("brakes", compile_any(r"\bbrake", r"ब्रेक")),
    ("engine", compile_any(r"\bengine", r"इंजन", r"oil\s+leak", r"तेल\s+टपक", r"अचानक\s+बंद", r"band\s+ho\s+gayi",
                           r"\bstall", r"overheat")),
    ("ac", compile_any(r"(?<![A-Za-z])AC(?![A-Za-z])", r"\ba/c\b", r"air\s*con", r"thanda\s+nahi", r"cooling",
                       r"\bएसी\b")),
    ("battery", compile_any(r"batter", r"बैटरी", r"jump\s*-?start", r"cranks?\s+(?:really\s+)?slow")),
    ("tyres", compile_any(r"\btyre", r"\btire", r"टायर", r"puncture", r"panchar", r"पंचर", r"alignment",
                          r"अलाइनमेंट", r"wheel\s+balanc")),
    ("electrical", compile_any(r"infotainment", r"\bscreen\b", r"sensor", r"wiring", r"electrical", r"headlight",
                               r"\bfuse", r"power\s+window", r"reverse\s+camera\s+doesn", r"\bhorn\s+not")),
    ("noise_vibration", compile_any(r"\bnoise", r"awaaz", r"आवाज़", r"आवाज", r"khat\s*khat", r"vibrat", r"rattl",
                                    r"\bsqueak")),
    ("body_paint", compile_any(r"\bdent", r"scratch", r"\bpaint", r"डेंट", r"स्क्रैच", r"bumper")),
]
NON_CAR_COMPLAINT = compile_any(r"\bbill", r"pending\s+bill", r"overcharg", r"\bcharge", r"missing", r"chori",
                                r"\bstolen", r"theft", r"ray-?ban", r"cash", r"paise", r"cheating", r"quoted")
CAR_QUALITY_COMPLAINT = compile_any(r"grease", r"daag", r"\bstain", r"wash", r"dirty", r"ganda", r"clean")
SERVICE_WORD = compile_any(r"servic", r"सर्विस", r"maintenance")

# ---- Escalation --------------------------------------------------------------------------------
LEGAL = compile_any(r"consumer\s+(?:court|forum)", r"उपभोक्ता", r"\bcourt\b", r"अदालत", r"lawyer", r"advocate",
                    r"वकील", r"legal\s+(?:notice|action)", r"\bpolice\b", r"पुलिस", r"\bFIR\b", r"\bthana\b",
                    r"थाना", r"file\s+a\s+case", r"case\s+(?:file|karunga|karungi)", r"\bsue\b")
SAFETY = compile_any(r"(?:don'?t|do\s+not|not)\s+feel\s+safe", r"\bunsafe\b", r"not\s+safe", r"safe\s+nahi",
                     r"\bsmoke\b", r"धुआं", r"धुआँ", r"dhuan", r"\bfire\b", r"aag\s+lag",
                     r"brakes?\s+(?:have\s+become\s+|are\s+|is\s+)?(?:fail\w*|spongy|not\s+working|kaam\s+nahi)",
                     r"\bspongy\b", r"ब्रेक\s+फेल", r"बीच\s+रोड", r"beech\s+road", r"stuck\s+(?:on|in)\s+the\s+(?:road|middle)",
                     r"steering\s+(?:\w+\s+)?(?:heavy|jam)", r"स्टीयरिंग.{0,20}भारी", r"अचानक\s+बंद",
                     r"almost\s+(?:hit|crash)",
                     # Domain words for "brakes not working / car not stopping / smoke / fire / steering locked /
                     # unsafe to drive" in English, Hinglish and Devanagari (general vocabulary, not dataset phrases).
                     r"brakes?\s+(?:\w+\s+){0,2}(?:nahi\s+lag\w*|nahi\s+pakad\w*|kaam\s+nahi\s+kar\w*|fail\s+ho)",
                     r"(?:won'?t|wouldn'?t|doesn'?t|does\s+not|is\s+not|isn'?t|not)\s+stop(?:ping)?\b", r"(?:barely|hardly)\s+stops?",
                     r"pedal\s+(?:\w+\s+){0,3}(?:to\s+the\s+floor|sinks?)", r"steering\s+(?:\w+\s+)?(?:lock\w*|jamm?\w*|stuck)",
                     r"(?:gaadi|gadi|car)\s+(?:\w+\s+){0,2}(?:ruk\s+nahi|nahi\s+ruk|rukti\s+nahi|mushkil\s+se\s+ruk)",
                     r"dhu+a+n?\s+(?:nik\w*|aa\s+raha|aa\s+rahi)", r"aag\s+(?:nik\w*|lagi|lag\s+gayi)",
                     r"steering\s+(?:\w+\s+)?(?:atak|jam\s+ho|lock\s+ho)", r"chala(?:na|ne)\s+(?:\w+\s+)?(?:safe\s+nahi|layak\s+nahi)",
                     r"ब्रेक.{0,25}(?:नहीं\s+लग|काम\s+नहीं|फ़ेल|फेल)", r"(?:गाड़ी|गाडी|कार).{0,20}(?:रुक\s+नहीं|नहीं\s+रुक|मुश्किल\s+से\s+रुक)",
                     r"मुश्किल\s+से\s+रुक", r"धुंआ", r"धुआ", r"आग(?![\u0900-\u097F])", r"स्टीयरिंग.{0,20}(?:लॉक|जाम|अटक)",
                     r"(?:चलाना|चलाने).{0,15}(?:सुरक्षित\s+नहीं|लायक\s+नहीं)", r"सुरक्षित\s+नहीं")
ANGRY = compile_any(r"\breview", r"google\s+pe", r"facebook", r"फेसबुक", r"गूगल", r"social\s+media", r"twitter",
                    r"\bchor\b", r"चोर", r"धोखेबाज़?", r"dhokebaaz", r"\bcheat", r"\bfraud\b", r"bakwas", r"बकवास",
                    r"बेकार", r"\bidiot", r"\bloot", r"लूट", r"useless\s+people", r"shame\s+on")
CAR_STUCK = compile_any(r"stuck", r"बीच\s+रोड", r"beech\s+road", r"breakdown", r"break\s+down", r"won'?t\s+start",
                        r"start\s+nahi", r"स्टार्ट\s+नहीं", r"tow")

# ---- Mood ----------------------------------------------------------------------------------------
FRUSTRATED = compile_any(r"disappoint", r"😕", r"🙄", r"😤", r"😠", r"thak\s+gaya", r"thak\s+gayi",
                         r"\d+\s+(?:hafta|hafte|din|days?|weeks?)\s+(?:ho\s+gay|ho\s+gay)", r"दस\s+दिन\s+हो",
                         r"हफ्ते\s+हो\s+गए", r"what\?\?", r"nobody\s+told", r"baar\s+baar", r"not\s+happy",
                         r"annoy", r"irritat", r"fed\s+up", r"wait\s+karaya", r"pareshan", r"परेशान",
                         r"don'?t\s+feel\s+safe")
POSITIVE = compile_any(r"thank\s*you", r"\bthanks\b", r"superb", r"badhiya", r"धन्यवाद", r"shukriya",
                       r"great\s+service", r"happy\s+with", r"awesome", r"excellent")

# ---- Sales leads (customer's own buying interest) -------------------------------------------------
LEAD_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("extended_warranty", compile_any(r"extended\s+warranty", r"एक्सटेंडेड\s+वारंटी", r"warranty\s+extend")),
    ("exchange", compile_any(r"\bexchange\b", r"badal\s+du", r"badalni", r"purani\s+gaadi\s+ka\s+kitna",
                             r"एक्सचेंज", r"trade[-\s]?in", r"resale")),
    ("new_car", compile_any(r"test\s+drive", r"on[-\s]road", r"नई\s+गाड़ी", r"naya\s+\w+\s+lena", r"नया\s+\w+\s+लेना",
                            r"dekh\s+rahe\s+hai", r"sochna\s+pad", r"scheme\s+chal", r"\bnew\s+car\b",
                            r"looking\s+to\s+buy", r"buy\s+a\s+new", r"\bex-?showroom", r"booking\s+amount",
                            r"options\s+hai\s+aapke")),
    ("accessories", compile_any(r"accessor", r"dash\s*cam", r"seat\s+covers?", r"alloy", r"music\s+system",
                                r"म्यूज़िक\s+सिस्टम", r"floor\s+mats?", r"spoiler", r"roof\s+rail", r"reverse\s+camera\s+(?:lagwa|ka\s+rate)",
                                r"रिवर्स\s+कैमरा")),
]
# Accessories mentioned as a broken part ("reverse camera doesn't come on") are repairs, not leads.
ACCESSORY_BUY_CONTEXT = compile_any(r"rate", r"price", r"kitna", r"kitne", r"\bsell", r"lagwana", r"रेट",
                                    r"कितने", r"looking\s+for", r"chahiye", r"accessor", r"bhej\s+dena", r"quote")
LEAD_DECOY = compile_any(r"agli\s+baar", r"अगली\s+बार", r"next\s+time\s+i'?ll", r"bhai\s+ne", r"brother\s+(?:just\s+)?bought",
                         r"liya\s+hai\s+aapke")
