"""
The wedding breakfast, which is in the afternoon, and is not breakfast.

Whenever there is a wedding coming, there are three things to see to: who sits where, what
the cake is like, and what the speech says. The seating works in the same way as the supper
in the hall (see supper.py), except that the couple have their own two chairs, and stay in
them. Every line in the speech is about something true. When there is no wedding, the bakery
would like a cake for the window.

There are not many weddings in a village this size, so this also sees to it that people get
round to asking one another. All of it uses dice of its own.
"""
import random
from datetime import date, timedelta

from . import supper

DAY = 1440
SEATED = (2, 3)                # the couple, in the middle, by the radiator
START, LONG = 15 * 60 + 15, 135
GUESTS = 8
MOST_PAST = 12
MOST_LINES = 4
QUIET = 150                    # how many days without a wedding before two people are given a push

FLAVOURS = {"fruit": "fruit cake", "lemon": "lemon", "chocolate": "chocolate", "coffee": "coffee and walnut", "ginger": "ginger", "carrot": "carrot", "sponge": "plain sponge", "seed": "seed cake"}
ICINGS = {"white": "white", "pink": "pink", "blue": "pale blue", "green": "pale green", "yellow": "yellow"}
TRIMS = {"none": "nothing else", "flowers": "sugar flowers", "ribbon": "a ribbon", "piping": "a great deal of piping", "bees": "bees"}
TOPPERS = {"couple": "the couple", "ducks": "two ducks", "bell": "a bell", "cat": "a cat", "none": "nothing"}
PLAIN = dict(tiers=["sponge"], icing="white", trim="none", topper="none")
MOST_TIERS = 4

# How the lines go down. The first lot laugh, the second lot cry, and the third lot look at their watches.
LAUGHS, WEEPS, STERN = ("chatty", "daring", "nosy", "nightowl"), ("kind", "shy", "dreamy", "honest"), ("grumpy", "proud", "tidy", "early")

ABOUT_TRAIT = {
    "chatty": "“{a} has a great deal to say, and I have been asked to leave some time for it.”", "nosy": "“Nobody told {a} what was in this speech. {a} told me what was in this speech.”",
    "kind": "“If you have ever been in trouble in this village, it was {a} who came round.”", "grumpy": "“I have seen {a} smile. It was today, and I have witnesses.”",
    "shy": "“{a} would like me to stop talking about {a}, so I will only say how glad we all are.”", "proud": "“{a} has checked this speech, and has added the word magnificent.”",
    "dreamy": "“{a} went to the wrong church this morning. We only have the one, so I can’t tell you how.”", "tidy": "“{a} has straightened every fork in this room.”",
    "daring": "“{a} has never once looked before leaping. Today, I am told, there was a glance.”", "honest": "“{a} has never told a lie, and so has asked nobody how they like the hats.”",
    "early": "“{a} was at the church by six. The vicar was not.”", "nightowl": "“{a} has seen the morning today, and asks whether it is always like that.”",
}
WARM_TRAITS = ("kind", "shy")
ABOUT_HOBBY = {
    "vegetables": "“{a} grew the carrots. You will be hearing more about the carrots.”", "fishing": "“{a} once caught one this big. We have only ever had {a}’s word for it.”", "birdwatching": "“{a} has been looking through the wrong end of the binoculars all week.”",
    "bell-ringing": "“If {a} seems not to be listening, it is because of the bells. It has been years.”", "darts": "“{a} has promised to aim for something this time.”", "painting": "“{a} has painted the happy day already. It’s the one with the cow in it.”",
    "knitting": "“{a} has knitted something for the honeymoon. I am not allowed to say what for.”", "baking": "“{a} has been told not to look at the cake. {a} is looking at the cake.”", "model trains": "“{a} would like you to know that everything is running to time.”",
    "metal detecting": "“There is no danger of {a} losing the ring. {a} would be delighted.”", "poetry": "“{a} has written forty verses for today, and I have been given a good deal of money not to read them.”", "cribbage": "“{a} has gone once round the board, and is home.”",
}
TOASTS = ["“They are better together than they ever were apart, and they were all right apart.”", "“I have never seen two people so pleased to be in a draughty hall.”", "“May your roof keep out the rain, and your kettle never be cold.”"]
STOCK = ["“My thanks to everybody who made the sandwiches, and to everybody who ate them.”", "“I looked up marriage in the dictionary. It is after marmalade.”"]

SPEECHLESS = "{who} stood up, said “Well,” and sat down again. There was applause."
BOUGHT = "Nobody had ordered a cake, so there was a plain sponge with a doily under it."


# -- who is getting married ----------------------------------------------------------------
def _record(village):
    if village.breakfast is None:
        village.breakfast = dict(plan=None, past=[], looked=-1, last=village.minute // DAY, window=None)
    return village.breakfast


def coming(village):
    """The next wedding with two people still in it."""
    people = village.people
    due = [w for w in village.weddings if all(i in people and people[i].alive for i in w["pair"])]
    return min(due, key=lambda w: w["date"]) if due else None


def current(village):
    """What has been arranged so far, if there is anything to arrange. Looking does not change it."""
    plan = (village.breakfast or {}).get("plan")
    if not plan or plan["done"] or plan["day"] < village.today().isoformat() or any(i not in village.people or not village.people[i].alive for i in plan["pair"]):
        return None
    return plan


def _event(village):
    return next((e for e in village.events if e["key"] == "breakfast"), None)


def begun(village):
    event = _event(village)
    return bool(event) and village.minute % DAY >= event["start"]


def watch(village):
    """Called every ten minutes."""
    record = _record(village)
    if record["looked"] != village.minute // DAY:
        record["looked"] = village.minute // DAY
        _romance(village, record)
    _arrange(village)


def _arrange(village):
    plan, wedding = current(village), coming(village)
    if plan and all(g in village.people and village.people[g].alive for g in plan["guests"] + [plan["speaker"]]):
        return plan
    if plan and begun(village):
        return plan
    if not plan and not wedding:
        return None
    day, pair = (plan["day"], plan["pair"]) if plan else (wedding["date"], wedding["pair"])
    fresh = _invite(village, day, pair)
    if plan:                                     # somebody can't come after all, but the cake is still the cake
        fresh.update(cake=plan["cake"], speech=[n for n in plan["speech"] if n < len(plan["lines"])], lines=plan["lines"])
    village.breakfast["plan"] = fresh
    return fresh


def _invite(village, day, pair):
    """The people they are fondest of, and one that they had to ask."""
    people = village.people
    a, b = (people[i] for i in pair)
    dice = random.Random(f"breakfast {village.seed} {day} {pair}")
    able = sorted((p for p in village.living() if supper._may_come(village, p) and p is not a and p is not b), key=lambda p: p.id)
    fond = {p.id: sum(p.relations.get(x.id, 0) + x.relations.get(p.id, 0) + 200 * bool(village.related(p, x)) for x in (a, b)) for p in able}
    chosen = sorted(able, key=lambda p: -fond[p.id])[:GUESTS - 1]
    left = [p for p in able if p not in chosen]
    if left:
        chosen.append(min(left, key=lambda p: min(q.relations.get(p.id, 0) for q in chosen) if chosen else 0))
    guests, wishes = [], []
    if len(chosen) == GUESTS:
        guests, fixed, best = pair + [p.id for p in chosen], dict(zip(pair, SEATED)), None
        for _ in range(supper.TRIES):
            wishes = supper._ask(village, guests, dice, fixed, 2)
            many = supper._answers(guests, wishes, best[0] if best else 400, fixed)
            if many and (not best or many < best[0]):
                best = (many, wishes)
            if best and best[0] <= 40:            # it is a wedding, and not an examination
                break
        wishes = best[1] if best else []
        supper._words(village, wishes, dice)
    seats = [None] * supper.SEATS
    if guests:
        seats[SEATED[0]], seats[SEATED[1]] = pair
    speaker = chosen[0] if chosen else a
    likes = dice.sample([f for f in FLAVOURS if f != "sponge"], 3)
    hates = dice.choice(chosen).id if chosen else ""
    return dict(day=day, pair=list(pair), guests=guests, wishes=wishes, seats=seats, speaker=speaker.id, lines=_lines(village, a, b, speaker, dice), speech=[],
                likes=likes[:2], hates=[hates, likes[2]], cake=None, done=False)


def _lines(village, a, b, speaker, dice):
    """Eight things that could be said, all of them true. Each is [what is said, what sort of thing it is, who it is about]."""
    def fit(m):
        return len(m[3]) < 100 and not m[3].endswith((".", "?", "!")) and m[3].startswith("the time ")
    lines, used = [], set()
    for x, y in ((a, b), (b, a)):
        for m in reversed(x.memories):
            if m[1] == y.id and m[2] > 0 and fit(m) and m[3] not in used:
                used.add(m[3])
                lines.append([f"“{x.first} still talks about {m[3]}.”", "sweet", ""])
                break
    told = [(p, x, m) for p in village.living() if p is not speaker for x in (a, b) for m in p.memories if p is not x and m[1] == x.id and m[2] < 0 and fit(m)]
    dice.shuffle(told)
    for p, x, m in told:
        if m[3] not in used and sum(line[1] == "risky" for line in lines) < 2:
            used.add(m[3])
            lines.append([f"“Nobody has mentioned {m[3]}. {p.first} asked me not to.”", "risky", x.id])
    for x in (a, b):
        trait = dice.choice(x.traits) if x.traits else ""
        if trait in ABOUT_TRAIT:
            lines.append([ABOUT_TRAIT[trait].format(a=x.first), "sweet" if trait in WARM_TRAITS else "funny", x.id])
        if x.hobby in ABOUT_HOBBY and (x is a or a.hobby != b.hobby):
            lines.append([ABOUT_HOBBY[x.hobby].format(a=x.first), "funny", x.id])
    lines.append([dice.choice(TOASTS), "sweet", ""])
    lines += [[s, "dull" if "sandwiches" in s else "funny", ""] for s in STOCK]
    lines = lines[:9]
    dice.shuffle(lines)
    return lines


# -- what you can do about it --------------------------------------------------------------
def _open(village):
    plan = current(village)
    if not plan:
        raise ValueError("there is no wedding to get ready for")
    if begun(village):
        raise ValueError("they have all sat down. It is too late to change anything now")
    return plan


def sit(village, who, seat):
    plan = _open(village)
    if who not in plan["guests"]:
        raise ValueError("they are not coming")
    if seat is not None and (type(seat) is not int or not 0 <= seat < supper.SEATS):
        raise ValueError("there is not a chair there")
    if who in plan["pair"] or seat in SEATED:
        raise ValueError("the happy couple are staying where they are")
    seats, was = plan["seats"], supper._at(plan).get(who)
    there = seats[seat] if seat is not None else None
    if was is not None:
        seats[was] = there
    if seat is not None:
        seats[seat] = who


def clear(village):
    plan = _open(village)
    if plan["guests"]:
        plan["seats"] = [None] * supper.SEATS
        plan["seats"][SEATED[0]], plan["seats"][SEATED[1]] = plan["pair"]


def bake(village, cake):
    """For the wedding, or if there isn't one, for the window of the bakery."""
    if type(cake) is not dict or set(cake) != set(PLAIN) or type(cake["tiers"]) is not list or not 1 <= len(cake["tiers"]) <= MOST_TIERS:
        raise ValueError("the bakery can’t make that")
    if any(type(c) is not str for c in cake["tiers"] + [cake["icing"], cake["trim"], cake["topper"]]) or any(t not in FLAVOURS for t in cake["tiers"]) or cake["icing"] not in ICINGS or cake["trim"] not in TRIMS or cake["topper"] not in TOPPERS:
        raise ValueError("the bakery can’t make that")
    if current(village):
        _open(village)["cake"] = dict(cake)
    else:
        _record(village)["window"] = dict(cake)


def write(village, lines):
    """What to say, in order. Each one is the number of a line."""
    plan = _open(village)
    if type(lines) is not list or len(lines) > MOST_LINES or any(type(n) is not int or not 0 <= n < len(plan["lines"]) for n in lines) or len(set(lines)) != len(lines):
        raise ValueError(f"that is not a speech. It can have up to {['', 'one', 'two', 'three', 'four'][MOST_LINES]} things in it")
    plan["speech"] = list(lines)


# -- the afternoon itself ------------------------------------------------------------------
def begin(village, pair, day):
    """Called first thing on the day, before the wedding comes out of the diary. Returns the event."""
    _record(village)
    _arrange(village)
    plan = current(village)
    if not plan or plan["pair"] != list(pair) or plan["day"] != day:
        return None
    start = START
    for event in village.events:
        if event["place"] == "hall" and event["start"] < start + LONG and event["end"] > start:
            start = int(event["end"]) + 15
    a, b = (village.people[i] for i in pair)
    going = plan["guests"] or [i for i in dict.fromkeys(pair + [plan["speaker"]])]
    return dict(key="breakfast", name=f"{a.first} and {b.first}'s wedding breakfast", place="hall", start=start, end=start + LONG, keen=0, grand=False, pair=list(pair), going=going)


def falls(cake):
    """Four is too many, unless there is a fruit cake underneath."""
    return len(cake["tiers"]) >= 4 and cake["tiers"][0] != "fruit"


def taste(village, plan):
    """How the cake went down: what was said about it, and a mark out of one."""
    people, cake = village.people, plan["cake"]
    a, b = (people[i].first for i in plan["pair"])
    if not cake:
        return [BOUGHT], .3
    said, mark = [], .4
    if falls(cake):
        said.append(f"The cake had {_many(len(cake['tiers']))} tiers, and then it had one. The {FLAVOURS[cake['tiers'][0]]} could not hold the rest of it up.")
        mark -= .3
    pleased = [x for x, f in zip((a, b), plan["likes"]) if f in cake["tiers"]]
    mark += .3 * len(pleased)
    said.append(f"{a} and {b} both found their own favourite in it." if len(pleased) == 2 else f"{pleased[0]} was delighted with the cake, and {b if pleased[0] == a else a} was polite about it." if pleased else f"{a} and {b} each had a very small slice.")
    who, what = plan["hates"]
    if who and set(cake["tiers"]) == {what}:
        said.append(f"{people[who].first} can’t abide {FLAVOURS[what]}, and there was nothing else.")
        mark -= .15
    return said, max(0, min(1, mark))


def _many(n):
    return ["none", "one", "two", "three", "four"][n]


def _hears(person, kind, about, again):
    """What somebody makes of one line: 2 for tears of either sort, 1 for a smile, and less than nothing for a wince."""
    traits = person.traits
    laughs, weeps, stern = (sum(t in some for t in traits) for some in (LAUGHS, WEEPS, STERN))
    if kind == "dull":
        return 0
    if kind == "risky":
        return -3 if about == person.id else 2 if laughs > stern else -1 if stern else 0
    if again:                                    # the same sort of thing twice running
        return 0 if stern else 1
    if kind == "funny":
        return 2 if laughs else 0 if stern == 2 else 1
    return 2 if weeps else 1


def perform(village, plan):
    """The speech, line by line, and a mark out of one."""
    people = village.people
    room = [people[g] for g in (plan["guests"] or plan["pair"]) if g != plan["speaker"] and g in people]
    chosen = [plan["lines"][n] for n in plan["speech"]]
    if not chosen:
        return [], .25
    heard, total, before = [], 0, ""
    for text, kind, about in chosen:
        made = {p.first: _hears(p, kind, about, kind == before) for p in room}
        total += sum(made.values()) / max(1, len(room))
        heard.append(dict(text=text, kind=kind, moved=[n for n, m in made.items() if m == 2], winced=[n for n, m in made.items() if m < 0]))
        before = kind
    mark = total / 7 + .1 * (chosen[0][1] == "funny") + .15 * (chosen[-1][1] == "sweet")
    return heard, max(0, min(1, mark))


VERDICTS = [
    (.88, "People will be measuring other weddings against it for years, and the other weddings will not enjoy it."),
    (.7, "It was a lovely afternoon, and only one person had to be driven home in a wheelbarrow."),
    (.5, "It was a perfectly nice afternoon, and it stopped at the right time."),
    (.3, "Everybody agreed that the weather had been good."),
    (0, "The happy couple left early, by the kitchen."),
]


def result(village):
    """As the chairs are put away. Returns what to say about it, and who it was about."""
    plan = current(village)
    if not plan or plan["day"] != village.today().isoformat():
        return None
    people, record = village.people, village.breakfast
    a, b = (people[i] for i in plan["pair"])
    planned, notes, happy = None not in plan["seats"], [], []
    if plan["guests"]:
        if not planned:
            left = sorted((g for g in plan["guests"] if g not in plan["seats"]), key=lambda g: (people[g].first, g))
            plan["seats"] = [s or left.pop(0) for s in plan["seats"]]
        at = supper._at(plan)
        name = f"{a.first} and {b.first}’s wedding"
        for wish in plan["wishes"]:
            p, others, pleased = people[wish["who"]], [people[o] for o in wish["others"]], supper.kept(wish, at)
            happy.append(pleased)
            p.mood += 8 if pleased else -6
            if not pleased:
                notes.append(supper.BROKEN[wish["kind"]].replace("all evening", "all afternoon").replace("at half past eight", "in the middle of the toast").format(a=p.first, **dict(zip("bc", (o.first for o in others)))))
                if wish["kind"] in ("apart", "because", "far"):
                    village.recall(p, others[0], -8, f"{p.first} had to sit near {others[0].first} at {name}")
            elif wish["kind"] in ("beside", "between", "facing"):
                for other in others:
                    village.recall(p, other, 9, f"{p.first} sat with {other.first} at {name}")
    seating = sum(happy) / len(happy) if happy else .7
    cake, good = taste(village, plan)
    heard, moved = perform(village, plan)
    speaker = people[plan["speaker"]]
    for line in heard:
        if line["kind"] == "risky" and line["winced"]:
            for x in (a, b):
                if x.first in line["winced"] and x is not speaker:
                    village.recall(x, speaker, -7, f"{speaker.first} made that speech")
    mark = .4 * seating + .25 * good + .35 * moved
    for x in (a, b):
        x.mood += round(20 * mark)
    said = next(text for least, text in VERDICTS if mark >= least)
    record["past"] = (record["past"] + [dict(day=plan["day"], who=f"{a.first} and {b.first}", pair=plan["pair"], cake=plan["cake"] or dict(PLAIN), fell=bool(plan["cake"]) and falls(plan["cake"]), about=cake, kept=sum(happy), of=len(happy), planned=planned, notes=notes,
                                            speaker=speaker.first, heard=heard, verdict=said)])[-MOST_PAST:]
    record["last"], plan["done"], record["plan"] = village.minute // DAY, True, None
    extra = SPEECHLESS.format(who=speaker.first) if not heard else cake[0]
    return f"The wedding breakfast for {a.first} and {b.first} was in the hall. {extra} {said}", [a, b]


# -- getting round to it -------------------------------------------------------------------
def _best_pair(village):
    """The two people who ought to have noticed by now."""
    taken = {i for key, bond in village.bonds.items() if bond["kind"] in ("courting", "engaged") for i in key.split("|")}
    free = sorted((p for p in village.living() if not p.partner and not p.visiting and p.id not in taken), key=lambda p: p.id)
    pairs = [(min(p.relations.get(q.id, 0), q.relations.get(p.id, 0)), p.id, q.id) for n, p in enumerate(free) for q in free[n + 1:] if village._might_court(p, q)]
    return max(pairs) if pairs else None


def _engage(village, pair, day):
    a, b = (village.people[i] for i in pair)
    village.bonds["|".join(sorted(pair))] = dict(kind="engaged", since=village.minute)
    village.weddings.append(dict(date=day.isoformat(), pair=list(pair)))
    village.tell(f"{a.name} and {b.name} are engaged! The wedding is on {day.day} {day:%B}.", "romance", 8, [a, b])


def _romance(village, record):
    """Once a day. Nobody is made to do anything that they were not going to do in the end."""
    if village.weddings:
        return
    today, dice = village.minute // DAY, random.Random(f"romance {village.seed} {village.minute // DAY}")
    for key, bond in sorted(village.bonds.items()):
        pair = key.split("|")
        if bond["kind"] == "courting" and village.minute - bond["since"] > 25 * DAY and all(i in village.people and village.people[i].alive for i in pair) and village._might_court(*(village.people[i] for i in pair)):
            if dice.random() < .08:
                day = village.today() + timedelta(days=dice.randint(14, 28))
                _engage(village, pair, day + timedelta(days=(5 - day.weekday()) % 7))
            return
    if today - record["last"] > QUIET and dice.random() < .05:
        best = _best_pair(village)
        if best and best[0] > 25:
            a, b = (village.people[i] for i in best[1:])
            village.bonds["|".join(sorted(best[1:]))] = dict(kind="courting", since=village.minute)
            village.tell(f"{a.name} and {b.name} have been for the same walk, at the same time, for a week.", "romance", 6, [a, b])


def promise(village):
    """For a village that begins with a wedding: it is on a Saturday, and at least two days away.
    Says whether there is going to be one."""
    best = _best_pair(village)
    if not coming(village) and best:
        a, b = (village.people[i] for i in best[1:])
        for one, other in ((a, b), (b, a)):
            one.relations[other.id] = max(80, one.relations.get(other.id, 0))
        day = village.today() + timedelta(days=2)
        _engage(village, list(best[1:]), day + timedelta(days=(5 - day.weekday()) % 7))
    watch(village)
    return bool(coming(village))


# -- what you can see ----------------------------------------------------------------------
def in_brief(village):
    """For the noticeboard, the hall, and the window of the bakery."""
    plan = current(village)
    return dict(name=" and ".join(village.people[i].first for i in plan["pair"]) if plan else "", pair=plan["pair"] if plan else [], seats=plan["seats"] if plan and begun(village) else [], cake=plan["cake"] or PLAIN if plan and begun(village) else None, window=(village.breakfast or {}).get("window"))


def finished(plan):
    return None not in plan["seats"][:len(plan["guests"])] and bool(plan["cake"]) and bool(plan["speech"])


def page(village):
    record, plan, today, people = village.breakfast or {}, current(village), village.today(), village.people
    named = {key: [[k, v] for k, v in some.items()] for key, some in (("tiers", FLAVOURS), ("icing", ICINGS), ("trim", TRIMS), ("topper", TOPPERS))}
    found = dict(choices=named, most=MOST_TIERS, longest=MOST_LINES, plan=None, window=record.get("window"), plain=PLAIN,
                 courting=[[dict(id=i, name=people[i].name) for i in key.split("|")] for key, bond in sorted(village.bonds.items()) if bond["kind"] == "courting" and all(i in people and people[i].alive for i in key.split("|"))],
                 past=[dict(p, day="{0.day} {0:%B} {0.year}".format(date.fromisoformat(p["day"]))) for p in reversed(record.get("past", []))])
    if plan:
        day, at = date.fromisoformat(plan["day"]), supper._at(plan)
        a, b = (people[i] for i in plan["pair"])
        who, what = plan["hates"]
        found["plan"] = dict(pair=[dict(id=x.id, name=x.name, first=x.first) for x in (a, b)], day=f"{day:%A} {day.day} {day:%B}", ahead=(day - today).days, begun=begun(village), seats=plan["seats"], cake=plan["cake"], speech=plan["speech"],
                             lines=[line[0] for line in plan["lines"]], speaker=people[plan["speaker"]].first,
                             order=[f"{x.first} would like {FLAVOURS[f]}." for x, f in zip((a, b), plan["likes"])] + ([f"{people[who].first} can’t abide {FLAVOURS[what]}." ] if who in people else []),
                             guests=[dict(id=g, name=people[g].name, first=people[g].first, coat=people[g].coat, hat=people[g].hat, height=people[g].height, age=people[g].age(today), traits=people[g].traits) for g in plan["guests"] if g in people],
                             wishes=[dict(who=w["who"], others=w["others"], text=w["text"], kept=supper.kept(w, at)) for w in plan["wishes"]])
    return found
