#!/usr/bin/env python3
"""Synthetic memory for the canonical-arm recall benchmark.

Nothing in this file comes from a real person or a real memory store. Names,
places, suppliers and values are drawn from small word lists with a seeded
random generator, so the same seed always gives the same bank.

What the bank imitates (the shape of a long-lived assistant memory):

* canonical slots: one summary per topic (some list the labels of every detail
  they track, some do not) plus short persona slots;
* working facts: one-sentence details of a topic;
* conversation fragments: short user messages that mention one detail, plus
  unrelated chat noise.

Each topic has eight details. Details 0 and 1 live only in the canonical
summary, details 2 to 4 only in working facts, details 5 to 7 only in
conversation fragments. A question names one topic and one detail, so exactly
one stored text answers it. The generator checks that before it writes a file.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
COLOURS = ["white", "yellow", "red", "green", "blue", "orange", "pink"]
FIRST = ["Aldous", "Bryony", "Calum", "Dagny", "Emrys", "Freya", "Gideon", "Halima", "Ivo", "Jorun",
         "Kasper", "Linnea", "Mirela", "Nuno", "Oriel", "Petra", "Quill", "Rowan", "Sunniva", "Tobias",
         "Ulla", "Viggo", "Wren", "Xanthe", "Yusuf", "Zora", "Anselm", "Britta", "Cormac", "Delphine",
         "Eilidh", "Fergus", "Greta", "Hadley", "Isolde", "Jory", "Katya", "Lorcan", "Maren", "Niamh",
         "Osric", "Perrin", "Rhiannon", "Soren", "Thea", "Ulric", "Vera", "Willem", "Yvette", "Zeb"]
SYL = ["Mar", "Per", "Hol", "Tam", "Wen", "Bra", "Cor", "Dun", "Ely", "Fen", "Gar", "Hal", "Ior", "Jas",
       "Kel", "Lun", "Mor", "Nor", "Ols", "Pry", "Quen", "Ros", "Sel", "Tor", "Ulm", "Vey", "Wyn", "Yar", "Zel"]
END = ["low", "rin", "ford", "wick", "stead", "vale", "mere", "holm", "by", "ton", "ley", "wood"]
ADJ = ["Salt", "Glass", "Hollow", "Amber", "Winter", "Paper", "Iron", "Silent", "Copper", "Wandering"]
NOUN = ["Orchard", "Cartographer", "Lighthouse", "Harvest", "Atlas", "Garden", "Ferry", "Archive", "Lantern", "Meridian"]
PLACES = ["community hall", "library annexe", "boathouse", "tea room", "chapel hall", "reading room", "sports pavilion"]


class Names:
    """Hands out invented names that are never a substring of one another."""

    def __init__(self, rng):
        self.rng, self.used = rng, []

    def fresh(self):
        while True:
            name = self.rng.choice(SYL) + self.rng.choice(END)
            low = name.lower()
            if not any(low in u or u in low for u in self.used):
                self.used.append(low)
                return name


def num(lo, hi, fmt, step=1):
    return lambda rng, n, nm: [fmt.format(x) for x in rng.sample(range(lo, hi + 1, step), n)]


def pick(*items):
    return lambda rng, n, nm: rng.sample(list(items), n)


def invented(fmt):
    return lambda rng, n, nm: [fmt.format(nm.fresh()) for _ in range(n)]


def firstname(rng, n, nm):
    return rng.sample(FIRST, n)


def weekday(rng, n, nm):
    return rng.sample(WEEKDAYS, n)


def month(rng, n, nm):
    return rng.sample(MONTHS, n)


def clock(lo, hi):
    def make(rng, n, nm):
        slots = [f"{h:02d}:{m:02d}" for h in range(lo, hi + 1) for m in range(0, 60, 5)]
        return rng.sample(slots, n)
    return make


def place(rng, n, nm):
    return [f"the {nm.fresh()} {rng.choice(PLACES)}" for _ in range(n)]


def booktitle(rng, n, nm):
    combos = [(a, b) for a in ADJ for b in NOUN]
    return [f"The {a} {b}" for a, b in rng.sample(combos, n)]


def version(rng, n, nm):
    seen = set()
    while len(seen) < n:
        seen.add(f"v{rng.randint(2, 9)}.{rng.randint(0, 9)}.{rng.randint(0, 19)}")
    return sorted(seen, key=lambda _: rng.random())


# (label, question, fact sentence, chat fragment, value factory). {N} full name, {n} short name, {v} value.
KINDS = [
    dict(key="pottery", full="{n} Kiln Studio", desc="firing schedules, glaze batches and clay orders",
         generic=["is it normal for a kiln to need ten hours to cool after a glaze firing",
                  "what cone number is usual for stoneware glaze",
                  "my pottery class wants a list of safe food-grade glazes"],
         attrs=[
             ("peak firing temperature", "What peak firing temperature does {n} use for glaze?", "{N} fires its glaze kiln to a peak of {v}.", None, num(1040, 1280, "{} C", 10)),
             ("peak hold time", "How long is the soak at top temperature at {n}?", "The firing schedule at {N} holds peak temperature for {v}.", None, num(5, 60, "{} minutes", 5)),
             ("clay supplier", "Which merchant sells {n} its stoneware clay?", "{N} buys its stoneware clay from {v}.", None, invented("{} Clay Works")),
             ("glaze mixing day", "On which weekday does {n} mix its glaze batches?", "{N} mixes glaze batches every {v}.", None, weekday),
             ("class size limit", "What is the student cap for a class at {n}?", "A class at {N} is capped at {v}.", None, num(4, 16, "{} students")),
             ("shelf rental fee", "What does one kiln shelf cost per month at {n}?", None, "the {n} shelf rental is {v} a month now", num(18, 60, "{} euros", 6)),
             ("bisque firing interval", "How often does {n} run a bisque firing?", None, "{n} only runs a bisque firing {v}", num(5, 40, "every {} days", 5)),
             ("kiln model", "Which kiln model does {n} own?", None, "{n} finally replaced its kiln, it is a {v}", invented("Brennex {}-kiln")),
         ]),
    dict(key="apiary", full="{n} Apiary", desc="hive inspections, honey harvests and bee health",
         generic=["how long can a frame of capped honey be stored before it ferments",
                  "is thin sugar syrup safe to give bees in early spring",
                  "what is the usual size of a new beekeeping nucleus"],
         attrs=[
             ("hive count", "How many hives does {n} run?", "{N} runs {v} this season.", None, num(3, 30, "{} hives", 4)),
             ("queen marking colour", "What colour paint marks the queens at {n}?", "{N} marks its queens with {v} this year.", None, lambda rng, n, nm: [f"{c} paint" for c in rng.sample(COLOURS, n)]),
             ("inspection interval", "How often are the {n} hives opened and checked?", "Hives at {N} are inspected {v}.", None, num(5, 21, "every {} days", 2)),
             ("honey harvest month", "In which month does {n} take its honey?", "{N} harvests honey in {v}.", None, month),
             ("mite treatment", "Which mite treatment does {n} apply?", "{N} treats for varroa mites with {v}.", None, pick("oxalic acid vapour", "formic acid strips", "thymol gel", "drone brood removal", "powdered sugar dusting", "oxalic acid dribble", "a brood break with caging")),
             ("apiary site", "Where is the {n} bee yard located?", None, "the {n} hives sit behind {v}", place),
             ("syrup strength", "How strong is the autumn syrup that {n} feeds?", None, "{n} feeds {v} syrup in autumn", num(50, 71, "{} percent sugar", 3)),
             ("swarm contact", "Who takes swarm calls for {n}?", None, "swarm calls for {n} go to {v}", firstname),
         ]),
    dict(key="nas", full="{n} NAS", desc="backups, snapshots and remote access for the home network",
         generic=["how often should a home server be restarted after updates",
                  "what is a sensible snapshot schedule for a small file server",
                  "does a surge protector replace a battery backup"],
         attrs=[
             ("disk capacity", "How much storage does the {n} NAS have?", "The {N} has {v} of disk.", None, num(4, 40, "{} terabytes", 6)),
             ("nightly backup time", "At what time does the {n} NAS start its nightly backup?", "The {N} starts its nightly backup at {v}.", None, clock(1, 4)),
             ("backup target", "Where does the {n} NAS send its backups?", "The {N} sends its backups to {v}.", None, invented("a drive labelled {}")),
             ("VPN port", "Which VPN port does {n} listen on?", "The {N} accepts VPN traffic on {v}.", None, num(40000, 60000, "UDP port {}", 1237)),
             ("snapshot retention", "How long does {n} keep its snapshots?", "The {N} keeps snapshots for {v}.", None, num(7, 90, "{} days", 12)),
             ("firmware version", "Which firmware is the {n} NAS running?", None, "the {n} NAS is on firmware {v} after the last update", version),
             ("UPS model", "Which battery backup protects {n}?", None, "{n} sits behind a {v}", invented("Voltik {} unit")),
             ("admin hostname", "What is the admin address of {n}?", None, "the {n} admin page lives at {v}", invented("{}.home.arpa")),
         ]),
    dict(key="shop", full="{n} Goods", desc="orders, shipping and the monthly newsletter",
         generic=["what is a fair return window for handmade goods",
                  "how do small shops usually handle sales tax on shipping",
                  "is a weekly newsletter too often for a tiny shop"],
         attrs=[
             ("payment provider", "Which provider takes card payments for {n}?", "{N} takes card payments through {v}.", None, invented("{}pay")),
             ("shipping carrier", "Which courier ships {n} orders?", "{N} ships every order with {v}.", None, invented("{}post")),
             ("sales tax rate", "What sales tax rate does {n} charge?", "{N} charges {v} sales tax.", None, num(5, 27, "{} percent", 3)),
             ("newsletter day", "On which day does the {n} newsletter go out?", "The {N} newsletter goes out every {v}.", None, weekday),
             ("return window", "How many days do buyers have to return an {n} order?", "{N} accepts returns within {v}.", None, num(7, 60, "{} days", 8)),
             ("domain registrar", "Where is the {n} domain registered?", None, "the {n} domain is registered with {v}", invented("{}name")),
             ("analytics tool", "Which analytics tool does {n} use?", None, "{n} tracks visits with {v}", invented("{}stats")),
             ("restock cadence", "How often does {n} restock the shelves?", None, "{n} restocks {v}", num(2, 14, "every {} weeks", 2)),
         ]),
    dict(key="trail", full="{n} Trail Walkers", desc="monthly group walks, permits and trip leaders",
         generic=["how much water should I carry for a half-day hike",
                  "what is the usual pace for a mixed ability group walk",
                  "do I need a permit to walk in a nature reserve"],
         attrs=[
             ("route length", "How long is the {n} walk?", "The {N} route is {v} long.", None, num(6, 30, "{} kilometres", 4)),
             ("trailhead", "Where do the {n} walkers meet?", "The {N} meet at {v}.", None, invented("the {} car park")),
             ("permit cost", "What does the {n} walk permit cost?", "A permit for the {N} costs {v}.", None, num(3, 24, "{} euros", 3)),
             ("group size", "What is the largest {n} group allowed?", "The {N} limit a group to {v}.", None, num(6, 24, "{} walkers", 3)),
             ("trip leader", "Who leads the {n} walks?", "The {N} are led by {v}.", None, firstname),
             ("start time", "What time do the {n} walkers set off?", None, "the {n} group sets off at {v} sharp", clock(6, 10)),
             ("water source", "Where do the {n} walkers refill water?", None, "{n} walkers refill at {v}", invented("the {} spring")),
             ("gear rule", "What gear item is compulsory on a {n} walk?", None, "{n} insists everyone carries {v}", pick("trekking poles", "a head torch", "a whistle", "gaiters", "a spare layer", "two litres of water", "a paper map")),
         ]),
    dict(key="books", full="{n} Readers", desc="monthly picks, meeting venues and who hosts",
         generic=["what is a good length for a book club novel",
                  "how do book clubs usually choose the next pick",
                  "is it rude to skip the last chapter before the meeting"],
         attrs=[
             ("current book", "Which book is {n} reading now?", "{N} is reading {v} this month.", None, booktitle),
             ("meeting weekday", "On which weekday do the {n} members meet?", "{N} meets every {v}.", None, weekday),
             ("meeting venue", "Where does {n} meet?", "{N} meets at {v}.", None, place),
             ("host", "Who hosts the {n} meeting?", "The {N} meeting is hosted by {v}.", None, firstname),
             ("member count", "How many people belong to {n}?", "{N} has {v}.", None, num(6, 24, "{} members", 3)),
             ("snack rule", "What is the snack rule at {n}?", None, "{n} has a rule: {v}", pick("bring a savoury snack", "no snacks at all", "fruit only", "each member brings biscuits", "cake rotation by surname", "a shared cheese board", "tea only")),
             ("library branch", "Which library branch supplies {n}?", None, "{n} borrows its copies from {v}", invented("the {} branch library")),
             ("next pick genre", "What genre is the next {n} pick?", None, "{n} voted for {v} next", pick("memoir", "historical fiction", "poetry", "science writing", "translated fiction", "crime", "essays")),
         ]),
    dict(key="van", full="{n} van", desc="servicing, insurance and roof rack limits",
         generic=["how often should tyre pressure be checked on a loaded van",
                  "what does a full service on a small van usually include",
                  "is it worth switching a van to a hybrid engine"],
         attrs=[
             ("service interval", "How often is the {n} van serviced?", "The {N} is serviced every {v}.", None, num(8000, 20000, "{} kilometres", 1500)),
             ("tyre pressure", "What tyre pressure does the {n} van need?", "The {N} runs its tyres at {v}.", None, num(30, 44, "{} psi", 2)),
             ("insurance renewal", "In which month is the {n} van insured again?", "Insurance for the {N} renews in {v}.", None, month),
             ("mechanic", "Which garage looks after the {n} van?", "The {N} goes to {v}.", None, lambda rng, n, nm: [f"{f}'s garage" for f in rng.sample(FIRST, n)]),
             ("fuel type", "What fuel does the {n} van take?", "The {N} takes {v}.", None, pick("diesel", "unleaded petrol", "hybrid petrol", "an LPG conversion", "a biodiesel blend", "ethanol blend", "premium petrol")),
             ("oil grade", "Which oil grade goes in the {n} van?", None, "the {n} van wants {v} oil", pick("5W-30", "0W-20", "10W-40", "5W-40", "15W-40", "0W-30", "5W-20")),
             ("roof rack load", "How much can the {n} van roof rack carry?", None, "the {n} roof rack is rated for {v}", num(40, 100, "{} kilograms", 10)),
             ("parking spot", "Where is the {n} van parked at the depot?", None, "the {n} van lives in {v} at the depot", num(3, 60, "bay {}", 9)),
         ]),
    dict(key="plot", full="{n} allotment", desc="beds, sowing dates and pest control",
         generic=["when is the usual sowing window for runner beans",
                  "how deep should garlic cloves be planted",
                  "what is the quickest way to start a compost heap"],
         attrs=[
             ("main crop", "What is the main crop on the {n} plot?", "The main crop at {N} is {v}.", None, pick("runner beans", "leeks", "beetroot", "garlic", "pumpkins", "kale", "potatoes")),
             ("sowing week", "In which week does {n} sow?", "{N} sows in {v}.", None, num(10, 30, "week {} of the year", 3)),
             ("fertiliser", "Which fertiliser does {n} use?", "{N} feeds its beds with {v}.", None, invented("{} seaweed feed")),
             ("watering day", "On which day does {n} water the beds?", "{N} waters every {v}.", None, weekday),
             ("main pest", "What pest troubles the {n} plot most?", "The worst pest at {N} is {v}.", None, pick("slugs", "carrot fly", "aphids", "pigeons", "cabbage white caterpillars", "leaf miner", "flea beetle")),
             ("bed count", "How many beds does {n} have?", None, "{n} now has {v}", num(4, 22, "{} raised beds", 3)),
             ("compost bin", "Which compost bin does {n} use?", None, "{n} turns the compost in the {v} bin", lambda rng, n, nm: rng.sample(COLOURS, n)),
             ("seed supplier", "Where does {n} buy seed?", None, "{n} orders its seed from {v}", invented("{} Seeds")),
         ]),
    dict(key="lang", full="{n} language study", desc="lessons, vocabulary practice and exam dates",
         generic=["how many new words a day is realistic for a beginner",
                  "is a flashcard app enough to learn a language",
                  "what level do most language exams certify"],
         names=["Portuguese", "Finnish", "Swahili", "Tagalog", "Czech", "Welsh", "Korean"],
         attrs=[
             ("textbook", "Which textbook is used for {n}?", "The {N} uses the textbook {v}.", None, booktitle),
             ("tutor weekday", "On which day is the {n} tutor session?", "The {N} tutor meets every {v}.", None, weekday),
             ("vocabulary app", "Which app holds the {n} vocabulary cards?", "{N} vocabulary lives in {v}.", None, invented("{}cards")),
             ("exam month", "In which month is the {n} exam?", "The {N} exam is in {v}.", None, month),
             ("target level", "What level is the {n} study aiming for?", "The {N} goal is {v}.", None, lambda rng, n, nm: [f"CEFR {x}" for x in rng.sample(["A1", "A2", "B1", "B2", "C1", "C2", "B1 plus"], n)]),
             ("lesson length", "How long is a {n} lesson?", None, "{n} lessons run {v}", num(30, 90, "{} minutes", 10)),
             ("tutor name", "Who tutors {n}?", None, "my {n} tutor is {v}", firstname),
             ("practice partner", "Who is the {n} practice partner?", None, "I practise {n} with {v} on call", firstname),
         ]),
    dict(key="choir", full="{n} Choir", desc="rehearsals, concerts and the music library",
         generic=["how do I warm up my voice before a long rehearsal",
                  "what is a comfortable range for a tenor part",
                  "do choirs usually hold auditions for new members"],
         attrs=[
             ("current piece", "Which piece is {n} rehearsing?", "{N} is rehearsing {v}.", None, lambda rng, n, nm: [f"a setting of '{t}'" for t in booktitle(rng, n, nm)]),
             ("rehearsal weekday", "On which day does {n} rehearse?", "{N} rehearses every {v}.", None, weekday),
             ("rehearsal venue", "Where does {n} rehearse?", "{N} rehearses at {v}.", None, place),
             ("conductor", "Who conducts {n}?", "{N} is conducted by {v}.", None, firstname),
             ("concert month", "In which month is the {n} concert?", "The {N} concert is in {v}.", None, month),
             ("key", "In which key is the {n} piece?", None, "the {n} piece is written in {v}", pick("D major", "F minor", "A flat major", "E minor", "B flat major", "G minor", "C sharp minor")),
             ("member count", "How many singers are in {n}?", None, "{n} counts {v} on the roll", num(12, 48, "{} singers", 6)),
             ("sheet music supplier", "Where does {n} buy its scores?", None, "{n} orders its scores from {v}", invented("{} Music Press")),
         ]),
]

PERSONA = [
    ("communication-style", "Prefers short, direct answers that lead with one recommendation. Lists options only when asked.", "How should answers be structured for this user?", ["one recommendation"]),
    ("timezone", "Works in the Atlantic/Azores time zone. The deep-work block is 06:00 to 09:00 and calls before 09:30 are declined.", "When is the user's deep-work block?", ["06:00 to 09:00"]),
    ("date-format", "Uses metric units, a 24-hour clock and writes dates as day month year.", "Which date format does the user write?", ["day month year"]),
    ("diet", "Vegetarian since 2019, allergic to walnuts, drinks black tea with no sugar.", "What is the user allergic to?", ["walnuts"]),
    ("commute", "Cycles to the workshop on weekdays and takes the 07:12 tram when it rains.", "Which tram does the user catch in wet weather?", ["07:12"]),
    ("laptop", "The main laptop is a 14-inch machine named Kestrel. The phone is an older Android with a cracked corner.", "What is the user's laptop called?", ["Kestrel"]),
    ("editor", "Writes code in a terminal editor with a dark theme and sets a tab to two spaces.", "How wide is a tab for this user?", ["two spaces"]),
    ("reading", "Reads one paper book per week, mostly Nordic crime fiction and field guides.", "What does the user read for pleasure?", ["Nordic crime fiction"]),
    ("sunday", "Keeps Sunday free of work and usually walks the coastal path before noon.", "How does the user spend Sunday mornings?", ["coastal path"]),
    ("budget", "Monthly discretionary budget is capped at 400 euros and any large purchase waits a fortnight.", "How long does the user wait before a big purchase?", ["a fortnight"]),
    ("sleep", "Lights out at 22:30 and the phone stays outside the bedroom overnight.", "Where does the user keep the phone at night?", ["outside the bedroom"]),
    ("pet", "Has an elderly greyhound called Juniper who needs tablets at 08:00 and 20:00.", "What is the dog's name?", ["Juniper"]),
    ("language", "Replies in English but accepts Portuguese terms for food and music.", "Which foreign terms are fine to use with this user?", ["Portuguese terms"]),
    ("meetings", "Prefers 25-minute meetings, camera optional, with the agenda sent the day before.", "How long are the user's favourite meetings?", ["25-minute"]),
    ("notes", "Keeps plain markdown notes in a folder called harbour and syncs it weekly.", "What is the notes folder called?", ["harbour"]),
    ("backup-habit", "Runs a full laptop backup every Friday at 17:00 to an external drive labelled LANTERN-7.", "What label does the backup drive carry?", ["LANTERN-7"]),
    ("fitness", "Swims 1200 metres on Tuesdays and Thursdays at the municipal pool.", "How far does the user swim each session?", ["1200 metres"]),
    ("coffee", "Does not drink coffee after 14:00. The favourite order is a flat white.", "When does the user stop drinking coffee?", ["14:00"]),
    ("travel", "Prefers window seats, and takes trains over flights shorter than four hours.", "Which seat does the user choose when travelling?", ["window seats"]),
    ("music", "Works to instrumental jazz and wants no lyrics while writing.", "What does the user listen to while writing?", ["instrumental jazz"]),
    ("reminders", "Wants reminders as a single morning digest at 08:17, not as separate alerts.", "When should the reminder digest arrive?", ["08:17"]),
    ("photos", "Shoots photos in RAW and keeps only the best ten each month.", "How many photos does the user keep monthly?", ["best ten"]),
    ("invoices", "Pays invoices on the 25th of each month and files receipts the same evening.", "On which date does the user pay invoices?", ["25th"]),
    ("learning", "Is learning to read sheet music and practises the cello for 20 minutes daily.", "Which instrument is the user learning?", ["cello"]),
]

NOISE = [
    "can you remind me to {v} the {t} on {d}", "what is a good way to {w}", "I keep forgetting to {v} the {t}",
    "please draft a short note about {t}", "is it better to {w} in the morning or the evening",
    "thanks, that worked, I will {v} the {t} tomorrow", "can you explain {t} in two sentences",
    "I am thinking about whether to {w} this month", "write a polite reply about the {t}",
]
NV = ["check", "repack", "label", "tidy", "weigh", "photograph", "clean", "sort"]
NT = ["spare keys", "winter coats", "receipts folder", "kitchen shelves", "tool box", "old chargers", "garden hose", "bike lights"]
NW = ["plan a quiet week", "organise a small shelf", "learn a new recipe", "set up a weekly review", "pack for a short trip", "label a box of cables"]


def build(seed: int):
    rng = random.Random(seed)
    nm = Names(rng)
    docs, topics = [], []
    for kind in KINDS:
        k = len(kind.get("names", [])) or 7
        shorts = kind.get("names") or [nm.fresh() for _ in range(k)]
        if kind.get("names"):
            nm.used.extend(s.lower() for s in shorts)
        values = [spec(rng, k, nm) for *_, spec in kind["attrs"]]
        for ti, short in enumerate(shorts):
            full = kind["full"].format(n=short)
            vals = [col[ti] for col in values]
            sent = lambda a, v: (a[2] or "").format(N=full, n=short, v=v)  # noqa: E731
            labels = [a[0] for a in kind["attrs"]]
            diffuse = rng.random() < 0.6
            parts = [f"{full}: standing notes on {kind['desc']}."]
            if diffuse:
                parts.append("Tracked here: " + ", ".join(labels) + ".")
            parts += [sent(kind["attrs"][0], vals[0]), sent(kind["attrs"][1], vals[1])]
            parts.append("Reviewed monthly; entries stay marked draft until confirmed." if diffuse else "Reviewed monthly.")
            slot = f"{kind['key']}/{full.lower().replace(' ', '-')}"
            docs.append(dict(id=f"can:{slot}", kind="canonical", slot=slot, text=" ".join(parts), topic=full))
            for ai in (2, 3, 4):
                docs.append(dict(id=f"fact:{full}:{ai}", kind="working_fact", slot=None, topic=full,
                                 text=sent(kind["attrs"][ai], vals[ai])))
            for ai in (5, 6, 7):
                docs.append(dict(id=f"chat:{full}:{ai}", kind="conversation", slot=None, topic=full,
                                 text=kind["attrs"][ai][3].format(n=short, v=vals[ai])))
            topics.append(dict(kind=kind["key"], short=short, full=full, vals=vals, diffuse=diffuse, attrs=kind["attrs"]))
    for name, body, _q, _m in PERSONA:
        docs.append(dict(id=f"can:persona/{name}", kind="canonical", slot=f"persona/{name}", text=body, topic=None))
    for kind in KINDS:
        for g in kind["generic"]:
            docs.append(dict(id=f"chat:generic:{len(docs)}", kind="conversation", slot=None, topic=None, text=g))
    seen = {d["text"] for d in docs}
    n = 0
    while n < 160:
        t = rng.choice(NOISE).format(v=rng.choice(NV), t=rng.choice(NT), w=rng.choice(NW), d=rng.choice(WEEKDAYS))
        if t in seen:  # the store keeps one copy of identical text, so draw again
            continue
        seen.add(t)
        docs.append(dict(id=f"chat:noise:{n}", kind="conversation", slot=None, topic=None, text=t))
        n += 1
    rng.shuffle(docs)
    return docs, topics, rng


def questions(topics, rng):
    """Two disjoint sets (dev, heldout) of 46 questions each, plus a unanswerable control."""
    order = list(range(len(topics)))
    rng.shuffle(order)
    halves = [order[: len(order) // 2], order[len(order) // 2:]]
    persona_idx = list(range(len(PERSONA)))
    rng.shuffle(persona_idx)
    personas = [persona_idx[:8], persona_idx[8:16]]
    out = []
    for s, name in enumerate(("dev", "heldout")):
        pool = [topics[i] for i in halves[s]]
        rng.shuffle(pool)
        qs = []

        def add(cls, text, must):
            qs.append(dict(id=f"{name}-{len(qs) + 1:02d}", set=name, cls=cls, q=text, must=must))

        want = [("canonical", (0, 1), 8), ("fact", (2, 3, 4), 14), ("chat", (5, 6, 7), 12)]
        cursor = 0
        for cls, attrs, count in want:
            for _ in range(count):
                t = pool[cursor % len(pool)]
                cursor += 1
                ai = rng.choice(attrs)
                add(cls, t["attrs"][ai][1].format(n=t["short"]), [t["short"], t["vals"][ai]])
        for pi in personas[s]:
            _n, _b, q, must = PERSONA[pi]
            add("persona", q, list(must))
        for _ in range(4):
            t = pool[cursor % len(pool)]
            cursor += 1
            ai = rng.choice(range(8))
            ghost = Names(rng).fresh() + "q"
            add("unanswerable", t["attrs"][ai][1].format(n=ghost), [])
        out.append(qs)
    return out


def check(docs, qsets):
    """Every answerable question must match exactly one stored text."""
    problems = []
    texts = [d["text"] for d in docs]
    if len(set(texts)) != len(texts):
        problems.append(("duplicate texts", len(texts) - len(set(texts))))
    for qs in qsets:
        for q in qs:
            if not q["must"]:
                continue
            hits = [d["id"] for d in docs if all(m.lower() in d["text"].lower() for m in q["must"])]
            if len(hits) != 1:
                problems.append((q["id"], q["cls"], q["q"], q["must"], hits))
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    docs, topics, rng = build(args.seed)
    dev, held = questions(topics, rng)
    problems = check(docs, [dev, held])
    if problems:
        for p in problems[:10]:
            print("AMBIGUOUS", p)
        raise SystemExit(f"{len(problems)} question(s) do not match exactly one text")
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "docs.jsonl").write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in docs))
    (out / "questions_dev.json").write_text(json.dumps(dev, indent=1, ensure_ascii=False))
    (out / "questions_heldout.json").write_text(json.dumps(held, indent=1, ensure_ascii=False))
    kinds = {}
    for d in docs:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    print(f"seed {args.seed}: {len(docs)} texts {kinds}; questions dev={len(dev)} heldout={len(held)}; "
          f"diffuse canonical summaries={sum(t['diffuse'] for t in topics)}/{len(topics)}")


if __name__ == "__main__":
    main()
