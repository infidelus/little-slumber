"""
The old wireless on the shelf. Turn the dial and see what comes out of it.

Everything that is broadcast is about your own village, and nearly all of it is true:
the news really happened, the castaway really lives there, and the Pond Forecast has
seen tomorrow's weather. What nobody says is who is reading out numbers after dark, or
why there are so many ducks.

A programme depends only on the village, the station and the time at which it began, so
it is the same one if you go away and come back. The words are in programmes.py. It uses
dice of its own, so that nothing else depends on it.
"""
import random

from . import almanac, band, chatter, council, diaries, ghosts, gossip, museum, programmes as on, sport, stars, words

DAY = 1440
PIPS = {"tune": "The Pips"}

# Where everything is on the dial. The last four are not marked on it.
STATIONS = [("local", 14), ("light", 37), ("heavy", 61), ("over", 83), ("alarm", 26), ("numbers", 49), ("crossed", 72), ("sea", 94)]
MARKED = ("local", "light", "heavy", "over")

# When it begins, which programme it is, and what the listings call it.
LOCAL = [
    (0, "nobody", "Nothing"), (5 * 60 + 20, "pond", "The Pond Forecast"), (6 * 60, "waking", "Is Anybody Up?"), (7 * 60, "news", "The News"),
    (7 * 60 + 45, "thought", "A Thought for the Morning"), (8 * 60 + 15, "news", "The News, in case you were in the bath"), (9 * 60, "castaway", "Castaway"),
    (10 * 60, "council", "The Week at the Parish Council"), (11 * 60, "garden", "Gardeners' Answers"), (12 * 60 + 1, "pond", "The Pond Forecast"),
    (12 * 60 + 40, "news", "The News"), (13 * 60 + 45, "story", "A story, for the under-fives and anybody who is ironing"), (14 * 60 + 15, "lane", "The Lane, for anybody who was out"),
    (15 * 60, "garden", "Gardeners' Answers, with the same questions"), (16 * 60, "castaway", "Castaway, again"), (17 * 60 + 14, "pond", "The Pond Forecast"),
    (18 * 60, "news", "The News"), (19 * 60 + 2, "lane", "The Lane"), (19 * 60 + 45, "council", "The Week at the Parish Council, unfortunately"),
    (20 * 60 + 30, "thought", "A Thought for the Morning, for people who lie in"), (21 * 60, "news", "The News"), (21 * 60 + 45, "bedtime", "A Book at Bedtime"),
    (22 * 60 + 5, "above", "What Is Up There"),
    (22 * 60 + 30, "castaway", "Castaway, if you are still up"), (23 * 60 + 30, "close", "Good Night"),
]
GAP = 2 * 60                   # how long a talk goes on, or a taxi is lost
FEW = 4                        # items in the news
TINS = 3
ON_THE_BENCH = (10 * 60, 17 * 60)
LONGEST = 40                   # nobody has read out the numbers for longer than this
TUNES = list(on.CASTAWAY_RECORDS) + ["Fr\u00e8re Jacques"]


# -- handy things ----------------------------------------------------------------
def _dice(village, *what):
    return random.Random(f"wireless {village.seed} {' '.join(map(str, what))}")


def _state(village):
    if not village.wireless:
        village.wireless = dict(heard=[], sender="", friend="", years=0, solved=0, written=-1, letters={}, hints=0, rest=-1, tins=0, tin_day=-1, met=None, request=None, asked=-1)
    return village.wireless


def neighbour(village):
    """The next village along, which is always the same one."""
    return village.league["rivals"][0] if village.league else _dice(village, "next door").choice(words.RIVALS)


def call_sign(village):
    """Great Huffing has Radio Huffing. Moping-in-the-Marsh has Radio Moping."""
    name = neighbour(village)
    return name.split("-")[0] if "-" in name else name.split()[0] if "St " in name else name.split()[-1]


def _ordinary(village, person):
    """Somebody who really lives here, and is not you."""
    return person.alive and not (person.guest or person.visiting or person.you)


def _grown_ups(village):
    return [p for p in village.living() if _ordinary(village, p) and village.is_adult(p)]


def _date_at(village, minute):
    return village.date_of(minute)


def _greeting(minute):
    now = minute % DAY
    return "morning" if now < 12 * 60 else "afternoon" if now < 17 * 60 + 30 else "evening"


def _degrees(number):
    return f"{'minus ' if number < 0 else ''}{abs(number)} degree{'' if abs(number) == 1 else 's'}"


def _times(number):
    return {1: "once", 2: "twice"}.get(number) or f"{words.NUMBERS[number]} times"


def _capital(text):
    return text[0].upper() + text[1:]


# ---------------------------------------------------------------------------
# The Local Service
# ---------------------------------------------------------------------------
def _pond(village, start, dice):
    """The weather for the next day or so. The village has already decided it, so this cannot be wrong."""
    early, late = start % DAY < 12 * 60, start % DAY > 17 * 60
    today, tomorrow = village.weather, village.tomorrow
    now, later = (today["am"], today["pm"]) if early else (today["pm"], tomorrow["am"])
    signs = {now, later}
    warnings = [on.POND_WARNINGS[k] for k in ("storm", "snow", "fog", "wind", "rain") if k in signs][:1]
    if today["frozen"]:
        warnings.append(on.POND_WARNINGS["ice"])
    if today["temp"] >= 25:
        warnings.append(on.POND_WARNINGS["heat"])
    pub, veg = village.names["pub"], words.GIANTS[village.plots["veg"]]["many"]
    lines = [dice.choice(on.POND_START).format(at=village.clock(start)), " ".join(warnings) or dice.choice(on.POND_NO_WARNINGS), dice.choice(on.POND_SYNOPSIS).format(pub="the" + pub[3:])]
    said = on.POND_SAID[now]
    winds, seen = dice.sample(on.POND_WINDS[now], len(on.POND_WINDS[now])), dice.sample(on.POND_SEEN[now], len(on.POND_SEEN[now]))
    chosen = dice.sample(list(on.POND_AREAS), 5)
    for i, area in enumerate(a for a in on.POND_AREAS if a in chosen):
        own = on.POND_ICE if area == "Duck Pond" and today["frozen"] else dice.choice(on.POND_AREAS[area]).format(Vegs=_capital(veg))
        lines.append(f"{area}. {winds[i % len(winds)]} {_change(now, later) if i in (0, 3) else said[i % len(said)]} {own} {seen[i % len(seen)]}")
    lines.append(on.POND_REPORTS.format(at=village.clock(start - 20), n=words.NUMBERS[dice.randint(3, 11)], bench=on.POND_SKIES[now], temp=_degrees(today["temp"]), gate=dice.choice(on.POND_GATE)))
    if late:
        lines.append(on.POND_OUTLOOK.format(weather=_change(tomorrow["am"], tomorrow["pm"]), temp=_capital(_degrees(tomorrow["temp"]))))
    return lines + [dice.choice(on.POND_END)]


def _change(first, then):
    """Fair, or: Fog. Rain later."""
    return on.POND_WEATHER[first] + ("" if first == then else f" {on.POND_WEATHER[then][:-1]} later.")


def _news(village, start, dice):
    """What has happened since yesterday, with the worst of it first."""
    day = [c for c in village.chronicle if start - DAY < c["t"] <= start and c["kind"] != "paper"]
    day.sort(key=lambda c: (-c["weight"], -c["t"]))
    if not day:
        return [PIPS] + [line.format(time=_greeting(start)) for line in on.NEWS_NONE] + [{"tune": dice.choice(TUNES)}]
    lines, remarks = [PIPS, dice.choice(on.NEWS_START)], dice.sample(on.NEWS_COMMENT, 2)
    links = dice.sample(on.NEWS_THEN, len(on.NEWS_THEN))
    for i, entry in enumerate(day[:FEW]):
        lines.append((links[i] if i else "") + entry["text"])
        if i % 2 == 0 and remarks:
            lines.append(remarks.pop())
    sky = village.weather["am" if start % DAY < 13 * 60 else "pm"]
    return lines + [on.NEWS_WEATHER.format(sky=on.POND_WEATHER[sky][:-1], temp=_degrees(village.weather["temp"])), dice.choice(on.NEWS_END)]


def _thought(village, start, dice):
    vicar = next((p for p in _grown_ups(village) if p.job == "vicar"), None)
    turn = (_date_at(village, start).toordinal() + village.seed) % len(on.THOUGHTS)
    return [on.THOUGHT_START.format(vicar=f"the vicar, {vicar.name}" if vicar else "whoever was nearest the microphone"), *on.THOUGHTS[turn], on.THOUGHT_END]


def _week(village, start):
    return (_date_at(village, start).toordinal() - 1) // 7


def castaway(village, start):
    """A different villager every week, until everybody has been."""
    able = sorted(_grown_ups(village), key=lambda p: _dice(village, "castaway", p.id).random())
    return able[_week(village, start) % len(able)] if able else None


def _castaway(village, start, dice):
    p = castaway(village, start)
    if not p:
        return on.NOBODY[:1]
    dice = _dice(village, "castaway", p.id, _week(village, start))        # it is the same recording all week
    home, tune = village.place_name(p.home), dice.choice(list(on.CASTAWAY_RECORDS))
    lines = [on.CASTAWAY_START.format(home=home, known=words.HOBBIES[p.hobby][1], name=p.name), on.CASTAWAY_KNOWN.format(first=p.first), on.CASTAWAY_ASK, *on.CASTAWAY_ALONE[p.traits[0]],
             on.CASTAWAY_RECORD, on.CASTAWAY_RECORDS[tune], {"tune": tune}]
    others = [q for q in _grown_ups(village) if q is not p and q.home != p.home]
    if others:
        worst, best = min(others, key=lambda q: p.relations.get(q.id, 0)), max(others, key=lambda q: p.relations.get(q.id, 0))
        if p.relations.get(worst.id, 0) < -20:
            lines += [line.format(foe=worst.name) for line in on.CASTAWAY_FOE]
        else:
            lines += [line.format(friend=best.name) for line in on.CASTAWAY_FRIEND]
    return lines + [on.CASTAWAY_ASK_LUXURY, on.CASTAWAY_LUXURY[p.traits[1]]] + [line.format(first=p.first) for line in on.CASTAWAY_END]


def _garden(village, start, dice):
    dice = _dice(village, "garden", start // DAY)                          # the afternoon one is a repeat
    veg = village.plots["veg"]
    names = [village.people[plot["who"]].name for plot in village.plots["plots"] if plot["who"] and _ordinary(village, village.people[plot["who"]])]
    names += [p.name for p in _grown_ups(village) if p.name not in names]
    lines = [on.GARDEN_START.format(over=neighbour(village))]
    day = _date_at(village, start).toordinal() * 2
    for i, name in enumerate(dice.sample(names[:4], min(2, len(names)))):
        lines.append(on.GARDEN_ASKS[i].format(name=name, village=village.names["village"]))
        lines += [line.format(veg=veg, vegs=words.GIANTS[veg]["many"]) for line in on.GARDEN[(day + i) % len(on.GARDEN)]]
    return lines + [on.GARDEN_END]


def _lane(village, start, dice):
    """An episode every weekday, and the whole week's on Saturday and Sunday. After lunch, it is yesterday's."""
    day = _date_at(village, start)
    if start % DAY < 17 * 60 and day.weekday() not in (0, 5, 6):
        day = _date_at(village, start - DAY)
    story = on.LANE_STORIES[(day.toordinal() - 1) // 7 % len(on.LANE_STORIES)]
    if day.weekday() > 4 or start % DAY < 17 * 60 and day.weekday() == 0:
        if day.weekday() == 0:                                            # on Monday that is last week's
            story = on.LANE_STORIES[((day.toordinal() - 1) // 7 - 1) % len(on.LANE_STORIES)]
        return [on.LANE_OMNIBUS] + [line for episode in story for line in episode] + [on.LANE_END]
    return [on.LANE_START, *story[day.weekday()], on.LANE_END]


def _story(village, start, dice):
    return [on.STORY_START, *on.STORIES[(_date_at(village, start).toordinal() + village.seed) % len(on.STORIES)], on.STORY_END]


def _council(village, start, dice):
    now, lines = council.current(village), [on.COUNCIL_START]
    if now["minutes"]:
        last = now["minutes"][-1]
        lines.append(on.COUNCIL_MOVED.format(text=last["text"]))
        lines += [on.COUNCIL_SAID.format(name=r["name"], said=r["text"]) for r in last["remarks"]]
        lines.append(on.COUNCIL_VERDICT.format(verdict=last["verdict"][0].lower() + last["verdict"][1:], other=last["other"]))
    else:
        lines += on.COUNCIL_NONE
    day = council.next_meeting(village)
    if now["motion"]:
        lines.append(on.COUNCIL_NEXT.format(day=f"{day:%A}", question=council.question(village, now["motion"])))
    else:
        lines.append(on.COUNCIL_NOTHING_NEXT.format(day=f"{day:%A}"))
    return lines


def _bedtime(village, start, dice):
    """One page out of somebody's diary. It does not say whose."""
    pages = [text for pid, book in sorted(village.diaries.items()) for t, text in book["pages"] if t < start and village.people[pid].alive]
    page = dice.choice(pages) if pages else on.BEDTIME_BLANK
    return [on.BEDTIME_START, *_sentences(page, quoted=bool(pages)), on.BEDTIME_END]


def _sentences(text, quoted):
    """Two or three sentences at a time, so that there is time to read them."""
    parts, line = [], ""
    for piece in text.replace("! ", "!|").replace("? ", "?|").replace(". ", ".|").split("|"):
        if line and len(line) + len(piece) > 90:
            parts.append(line)
            line = piece
        else:
            line = f"{line} {piece}".strip()
    return [f"\u201c{p}\u201d".replace("\u201c\u201c", "\u201c").replace("\u201d\u201d", "\u201d") if quoted else p for p in parts + [line]]


def _waking(village, start, dice):
    tune = dice.choice(TUNES)
    return [line if isinstance(line, dict) and line["tune"] else {"tune": tune} if isinstance(line, dict) else line.format(at=village.clock(start), tune=tune) for line in on.WAKING]


def _nobody(village, start, dice):
    return on.NOBODY


def _close(village, start, dice):
    day = _date_at(village, start)
    return on.CLOSE_OLD_YEAR if (day.month, day.day) == (12, 31) else on.CLOSE


def _above(village, start, dice):
    return stars.up_there(village, start, dice)


SHOWS = dict(pond=_pond, news=_news, thought=_thought, castaway=_castaway, garden=_garden, lane=_lane, story=_story, council=_council, bedtime=_bedtime, waking=_waking, nobody=_nobody, close=_close, above=_above)


def _slot(now):
    """Which programme is on at this time of day: when it began, when it ends, and which it is."""
    index = max(i for i, slot in enumerate(LOCAL) if slot[0] <= now)
    return (*LOCAL[index], LOCAL[index + 1][0] if index + 1 < len(LOCAL) else DAY)


def _local(village, minute):
    begins, key, title, ends = _slot(minute % DAY)
    start = minute - minute % DAY + begins
    lines, tune = SHOWS[key](village, start, _dice(village, "local", start)), band.air(village)
    if key == "lane" and tune:
        lines = [on.LANE_TUNE.format(tune=tune["tune"]), tune] + lines           # every serial needs a signature tune
    return dict(start=start, until=start - begins + ends, title=title, lines=lines)


# ---------------------------------------------------------------------------
# The other three that are marked on the dial
# ---------------------------------------------------------------------------
def _light(village, minute):
    now, midnight = minute % DAY, minute - minute % DAY
    if now < 7 * 60 or now >= 23 * 60:
        start = midnight + 23 * 60 - (DAY if now < 7 * 60 else 0)
        return dict(start=start, until=start + 8 * 60, title="Light Music, for nobody", lines=on.LIGHT_NIGHT)
    start = minute - now % 60
    dice, day = _dice(village, "light", start), _date_at(village, start)
    tunes = dice.sample([*on.LIGHT_AFTER], 3)
    lines = [dice.choice(on.LIGHT_START).format(band=dice.choice(on.LIGHT_BANDS).format(over=neighbour(village)), until=village.clock(start + 60))]
    ours = band.air(village)
    if ours:
        lines += [on.BAND_FIRST, ours, on.BAND_AFTER.format(tune=ours["tune"])]
    asked = (village.wireless or {}).get("request")
    if asked and asked["at"] == start and asked["who"] in village.people:
        lines += [on.REQUEST_READ.format(name=village.people[asked["who"]].name, message=on.REQUESTS[asked["say"]]), {"tune": asked["tune"]}, on.LIGHT_AFTER[asked["tune"]]]
        tunes = [t for t in tunes if t != asked["tune"]][:2]
    messages = _dedications(village, day, dice)
    if day.month == 12 and day.day <= 26:
        tunes[0] = dice.choice(on.LIGHT_CAROLS)
    for i, tune in enumerate(tunes):
        lines += ([messages[i % len(messages)]] if i or messages[0] != messages[-1] and len(lines) == 1 else []) + [{"tune": tune}, on.LIGHT_AFTER.get(tune) or f"That was {tune}. It is that time of year."]
    return dict(start=start, until=start + 60, title="Light Music", lines=lines)


def _dedications(village, day, dice):
    """Who the records are for. Birthdays come first, and then everybody else's business."""
    people, found = village.people, []
    for p in village.living():
        if p.born[5:] == day.isoformat()[5:] and not p.guest and not p.visiting:
            found.append(on.LIGHT_BIRTHDAY.format(name=p.name, age=p.age(day)))
    others = []
    for key, bond in village.bonds.items():
        a, b = (people[i] for i in key.split("|"))
        if a.alive and b.alive and bond["kind"] in ("feud", "courting", "engaged"):
            words_for = on.LIGHT_FEUD if bond["kind"] == "feud" else on.LIGHT_COURTING
            others.append(words_for.format(a=a.name, b=b.name))
    for p in _grown_ups(village):
        fond = not p.partner and diaries._sweet_on(village, p)
        if fond and not fond.you:
            others.append(on.LIGHT_SECRET.format(name=fond.name, coat=fond.coat))
    dice.shuffle(others)
    strangers = dice.sample(on.LIGHT_FOR, len(on.LIGHT_FOR))
    return found + (others[:1] if dice.random() < 0.6 else []) + strangers


def _heavy(village, minute):
    start = minute - minute % GAP
    one, many = on.HEAVY_THINGS[(_week(village, start) + village.seed) % len(on.HEAVY_THINGS)]
    part = start // GAP + 1 + village.seed % 90
    dice = _dice(village, "heavy", start)
    said = dice.sample(on.HEAVY[2:], 7)
    names = dict(thing=one, things=many, Things=_capital(many))
    lines = [on.HEAVY_START.format(part=part, **names), dice.choice(on.HEAVY[:2])] + said + [on.HEAVY_END.format(next=part + 1)]
    return dict(start=start, until=start + GAP, title=f"{_capital(many)}: A Reappraisal, part {part}", lines=[line.format(**names) for line in lines])


def _over(village, minute):
    over, word, now = neighbour(village), call_sign(village), minute % DAY
    start = minute - now % 60
    if now < 6 * 60:
        start = minute - now
        return dict(start=start, until=start + 6 * 60, title=f"Radio {word}", lines=[line.format(word=word, over=over) for line in on.OVER_NIGHT])
    dice, home = _dice(village, "over", start), village.names["village"]
    news, adverts = dice.sample(on.OVER_NEWS, 3), dice.sample(on.OVER_ADVERTS, 2)
    lines = [dice.choice(on.OVER_START), news[0], news[1], adverts[0]]
    if village.league and village.league["round"]:
        order = [name for name, _ in sport.table(village.league)]
        theirs, ours = order.index(over), order.index(home)
        lines.append(on.OVER_LEAGUE[theirs < ours].format(sport=village.league["sport"], over=over, village=home, theirs=on.OVER_PLACES[theirs], ours=on.OVER_PLACES[ours]))
    lines.append(news[2])
    fresh = [s for s in village.stories if start - 5 * DAY < s["t"] <= start]
    if fresh:
        story = dice.choice(fresh)
        lines += [adverts[1], on.OVER_GOSSIP.replace("{w}", gossip.wording(village.people, story["versions"][gossip.wildest(story)]).replace("{", "").replace("}", ""))]
    lines.append(on.OVER_END)
    return dict(start=start, until=start + 60, title=f"Radio {word}", lines=[line.format(word=word, over=over, village=home) for line in lines])


# ---------------------------------------------------------------------------
# The four that are not
# ---------------------------------------------------------------------------
def _alarm(village, minute):
    """A baby alarm in the evening, if there is anybody small enough. Otherwise it is a taxi."""
    now, start = minute % DAY, minute - minute % GAP
    small = sorted((p for p in village.living() if p.age(village.today()) in (2, 3, 4, 5) and not p.visiting), key=lambda p: (p.born, p.id))
    if small and 18 * 60 <= now < 22 * 60:
        child = small[(start // GAP) % len(small)]
        lines = [line.format(c=child.first) for line in on.ALARM[(start // GAP) % len(on.ALARM)]]
        return dict(start=start, until=start + GAP, title="A baby alarm", lines=lines)
    return dict(start=start, until=start + GAP, title="A taxi firm, some way off", lines=on.TAXI[(start // GAP) % len(on.TAXI)])


def _crossed(village, minute):
    """Two people on the telephone, who think that nobody is listening."""
    now, start = minute % DAY, minute - minute % 60
    clock = dict(start=minute, until=minute + 1, title="The speaking clock", lines=[line.format(at=village.clock(minute)) for line in on.CLOCK])
    if not 8 * 60 <= now < 22 * 60:
        return clock
    dice, people = _dice(village, "crossed", start), _grown_ups(village)
    pairs = [(a, b) for a in people for b in people if a is not b and a.home != b.home and a.relations.get(b.id, 0) + b.relations.get(a.id, 0) > 30]
    if not pairs:
        return clock
    # Whoever has something to tell is likelier to have picked up the telephone.
    news = [(a, b, s) for a, b in pairs for s in village.stories if a.id in s["heard"] and s["who"] not in (a.id, b.id) and start - 3 * DAY < s["t"] <= start]
    lines = []
    if news:
        a, b, story = dice.choice(news)
        lines = [f"\u201c{dice.choice(chatter.TELLING)}\u201d".replace("{w}", gossip.wording(village.people, story["versions"][story["heard"][a.id]])), f"\u201c{chatter.HEARING[dice.choice(b.traits)]}\u201d"]
    else:
        a, b = dice.choice(pairs)
    chat = dice.sample(on.CROSSED, 2)
    lines = [on.CROSSED_START.format(village=village.names["village"], a=a.first, b=b.first), *chat[0], *lines, *chat[1], dice.choice(on.CROSSED_END)]
    return dict(start=start, until=start + 60, title="A crossed line", lines=lines)


def _thin(village):
    """The few nights on which you can hear further than usual."""
    day, now = (village.today().month, village.today().day), village.minute % DAY
    return bool(ghosts.tonight(village)) or day in ((12, 24), (12, 31)) and now >= 22 * 60 or day in ((12, 25), (1, 1)) and now < 60


def _sea(village, minute):
    start = minute - minute % DAY
    if not _thin(village):
        return dict(start=start, until=minute - minute % 60 + 60, title="The sea", lines=on.SEA)
    night = (minute - 12 * 60) // DAY
    stones = _dice(village, "old", night).sample(ghosts.headstones(village), 3)
    lines = [line.format(village=village.names["village"]) for line in on.OLD]
    lines += [on.OLD_FOR.format(name=s["name"], years=s["years"], epitaph=s["epitaph"]) for s in stones] + on.OLD_END
    return dict(start=night * DAY + 1, until=minute - minute % 60 + 60, title="Somebody, a long time ago", lines=lines)


# ---------------------------------------------------------------------------
# The numbers
# ---------------------------------------------------------------------------
def _night(minute):
    """Nights are counted from noon, so that one does not turn into another at midnight."""
    return (minute - 12 * 60) // DAY


def sender(village):
    """Whoever it is. They have fewer friends than anybody, and a good deal of patience."""
    state = _state(village)
    now = village.people.get(state["sender"])
    if now and now.alive:
        return now
    able = [p for p in _grown_ups(village) if not p.job] or _grown_ups(village)
    if not able:
        return None
    crowd = _grown_ups(village)
    able.sort(key=lambda p: (sum(q.relations.get(p.id, 0) for q in crowd if q is not p) / max(1, len(crowd)), p.id))
    chosen = able[0]
    age = chosen.age(village.today())
    state.update(sender=chosen.id, years=max(2, min(LONGEST, (age - 18) // 2, age - 16)))
    return chosen


def _message(village):
    """The next message that wants working out, and how many ducks there are in front of it."""
    solved = (village.wireless or {}).get("solved", 0)
    dice = _dice(village, "message", solved)
    if solved < TINS:
        return f"{on.LOOKS[solved]} {_tins(village)[solved]}", (3, dice.randint(5, 7), dice.randint(8, 11))[solved]
    order = _dice(village, "signals", (solved - TINS) // len(on.SIGNALS)).sample(on.SIGNALS, len(on.SIGNALS))
    return order[(solved - TINS) % len(on.SIGNALS)], dice.randint(2, 9)


def _tins(village):
    return _dice(village, "tins").sample(on.PLACES, TINS)


def encode(text, ducks):
    """Two figures for each letter, moved along the alphabet by one for every duck."""
    return [[(ord(letter) - 65 + ducks) % 26 + 1 for letter in word] for word in text.split()]


def _numbers(village, minute):
    # The sun does not keep to the same time from one day to the next, so ask about the right days.
    evening = _night(minute) * DAY
    rose, set_ = almanac.sun_times(_date_at(village, evening))
    rises, sets = almanac.sun_times(_date_at(village, evening + DAY))
    start, until = evening + set_ + 1, evening + DAY + rises
    if minute < start:
        return dict(start=evening + rose, until=start, title="A hum", lines=on.HUM)
    if minute >= until:
        return dict(start=until, until=evening + DAY + sets + 1, title="A hum", lines=on.HUM)
    state = village.wireless or {}
    if state.get("rest") == _night(minute):
        said = [on.NUMBERS_THANKS] if state["solved"] <= TINS else []
        return dict(start=start + 1, until=until, title="A hum", lines=said + on.STILL)
    text, ducks = _message(village)
    lines, quacks = list(on.NUMBERS_START), " ".join(["Duck."] * ducks)
    if state.get("met") is not None:
        me, one, friend = village.people[village.you["id"]].first if village.you else "whoever you are", village.people[state["sender"]], village.people.get(state["friend"])
        greeting = on.NUMBERS_FRIEND if one.alive else on.NUMBERS_HEIR if friend and friend.alive else on.NUMBERS_NEW
        lines.append(greeting.format(you=me, sender=one.first, friend=friend.first if friend else ""))
    lines.append(f"\u201c{quacks}\u201d")
    for i, word in enumerate(encode(text, ducks)):
        lines.append({"code": i, "text": "\u201c" + " ".join(f"{n:02d}." for n in word) + "\u201d"})
    lines.append(on.NUMBERS_END.format(ducks=quacks))
    return dict(start=start, until=until, title="Somebody reading out numbers", lines=lines)


def _written(village):
    """The back of the envelope, once you have heard enough to write anything on it."""
    state = village.wireless
    if not state or state["written"] != state["solved"] or state["rest"] == _night(village.minute):
        return None
    text, ducks = _message(village)
    hints = [h.format(n=_times(ducks), word=text.split()[0]) for h in on.HINTS[:state["hints"]]]
    return dict(number=state["solved"], words=encode(text, ducks), letters=state["letters"], hints=hints, more=state["hints"] < len(on.HINTS))


def write_down(village):
    """You have heard a whole message, and there happened to be an envelope. It may have got light since."""
    state = _state(village)
    if state["rest"] == _night(village.minute):
        raise ValueError("there is nobody there")
    if state["written"] != state["solved"]:
        state.update(written=state["solved"], letters={}, hints=0)
    return page(village)


def _envelope(village):
    if not _written(village):
        raise ValueError("there is nothing on the envelope. You have to hear it first")
    return _state(village)


def fill(village, letters):
    """Keep whatever has been written on the envelope so far. Nobody looks at it."""
    state = _envelope(village)
    if type(letters) is not dict or len(letters) > 26:
        raise ValueError("that will not fit on an envelope")
    kept = {}
    for number, letter in letters.items():
        if not (type(number) is str and number.isascii() and number.isdigit() and len(number) < 3 and 1 <= int(number) <= 26 and type(letter) is str and len(letter) == 1 and letter.isascii() and letter.isalpha()):
            raise ValueError("those are not letters")
        kept[str(int(number))] = letter.upper()
    state["letters"] = kept
    return state


def check(village, letters):
    """See whether that is what it says. You are told how many are wrong, but not which."""
    state = fill(village, letters)
    text, ducks = _message(village)
    answer = {str(n): letter for word, code in zip(text.split(), encode(text, ducks)) for letter, n in zip(word, code)}
    missing = sum(n not in state["letters"] for n in answer)
    wrong = sum(state["letters"].get(n, a) != a for n, a in answer.items())
    if missing or wrong:
        said = _how_far(wrong, missing) if state["letters"] else on.ENVELOPE_BLANK
        return dict(page(village), solved=False, said=said)
    found = state["solved"]
    state.update(solved=found + 1, rest=_night(village.minute), letters={}, hints=0)
    if found < TINS:
        sender(village)                    # who has been at it for all these years, although it does not say
        state.update(tins=found + 1, tin_day=village.minute // DAY)
        where = " ".join(text.split()[len(on.LOOKS[found].split()):]).lower()
        story = [on.TIN_FOUND.format(place=where)] + [line.format(years=_count(state["years"])) for line in on.TINS[found]]
        return dict(page(village), solved=True, message=text, story=story + ([on.TIN_NEXT] if found < TINS - 1 else []))
    return dict(page(village), solved=True, message=text, story=[on.SOLVED[found % len(on.SOLVED)]])


def _how_far(wrong, missing):
    if not wrong:
        return f"So far, so good. There {'is one letter' if missing == 1 else f'are {_count(missing)} letters'} still to find."
    first = "One of those is wrong" if wrong == 1 else f"{_capital(_count(wrong))} of those are wrong"
    return first + (f", and there {'is' if missing == 1 else 'are'} {_count(missing)} still to find." if missing else ".")


def _count(number):
    return words.NUMBERS[number] if number < len(words.NUMBERS) else str(number)


def ask_for_a_hint(village):
    state = _envelope(village)
    if state["hints"] >= len(on.HINTS):
        raise ValueError("that is all the help there is")
    state["hints"] += 1
    return page(village)


# ---------------------------------------------------------------------------
# And who it was
# ---------------------------------------------------------------------------
def expected(village):
    """Whether somebody is sitting on the bench, trying to look as if they are not waiting."""
    state = village.wireless
    return bool(state and state["tins"] >= TINS and state["met"] is None and village.minute // DAY > state["tin_day"] and ON_THE_BENCH[0] <= village.minute % DAY < ON_THE_BENCH[1])


def sit_down(village):
    """Go and see who it is. They will need somebody to talk to afterwards, so you see to that as well."""
    state = _state(village)
    if state["tins"] < TINS or state["met"] is not None:
        raise ValueError("nobody is expecting you")
    if village.minute // DAY <= state["tin_day"]:
        raise ValueError(on.BENCH_WAIT)
    one = sender(village)
    if not expected(village) or not one:
        raise ValueError(on.BENCH_NOBODY)
    others = [p for p in _grown_ups(village) if p is not one and p.home != one.home]
    friend = max(others, key=lambda p: (len({"kind", "chatty", "nosy"} & set(p.traits)), one.relations.get(p.id, 0), p.id), default=None)
    names = dict(name=one.name, first=one.first, years=_count(state["years"]), friend=friend.name if friend else "Nobody")
    state.update(met=village.minute, friend=friend.id if friend else "")
    one.mood += 40
    if friend:
        for a, b in ((one, friend), (friend, one)):
            village.adjust(a, b, max(45, 45 - a.relations.get(b.id, 0)))
        village.recall(one, friend, 20, f"{friend.first} sat down as well")
    if village.you:
        me = village.people[village.you["id"]]
        village.adjust(one, me, 50)
        village.adjust(me, one, 30)
        village.recall(one, me, 25, f"{me.first} had been listening all along")
    if village.museum:
        drawing, name, label = on.BENCH_TIN
        first, second, third = (place.lower() for place in _tins(village))
        museum._put_out(village, drawing, name, label.format(places=f"{first}, then {second}, and then {third}"))
    village.tell(on.BENCH_NEWS.format(**names), "village", 7, [p for p in (one, friend) if p])
    return dict(page(village), story=[line.format(**names) for line in on.BENCH])


# ---------------------------------------------------------------------------
# Asking for a record
# ---------------------------------------------------------------------------
def ask(village, who, say, tune):
    """One a day. They will read out anything."""
    state = _state(village)
    person = village.people.get(who) if type(who) is str else None
    if not person or person not in _grown_ups(village):
        raise ValueError("there is nobody of that name")
    if type(say) is not str or say not in on.REQUESTS or type(tune) is not str or tune not in TUNES:
        raise ValueError("they have not got that one")
    if state["request"] and not state["request"]["played"]:
        raise ValueError("they have not played the last one yet")
    if state["asked"] == village.minute // DAY:
        raise ValueError("you have asked for one today. There are other people")
    hour = village.minute // 60 + 1
    while not 7 <= hour % 24 < 23:
        hour += 1
    state.update(asked=village.minute // DAY, request=dict(who=who, say=say, tune=tune, at=hour * 60, played=False))
    return page(village)


def watch(village):
    """Called every ten minutes."""
    asked = village.wireless and village.wireless["request"]
    if asked and not asked["played"] and village.minute >= asked["at"]:
        asked["played"] = True
        person = village.people[asked["who"]]
        if _ordinary(village, person):
            text, others = _reaction(village, person, asked["say"])
            village.tell(text, "village", 5, [person, *others])


def _reaction(village, person, say):
    """What somebody does about a message with no name on it, and who else comes into it."""
    others = [p for p in _grown_ups(village) if p is not person and p.home != person.home]
    dice, names = _dice(village, "asked", village.minute), dict(name=person.name, first=person.first, message=on.REQUESTS[say].rstrip(".?"))
    if say == "know":
        grudges = [(amount, p.id, what) for p in others for _, who, amount, what in p.memories if who == person.id and amount < 0]
        if not grudges:
            person.mood -= 6
            return dice.choice(on.REQUEST_INNOCENT).format(**names), []
        _, pid, what = min(grudges)
        other = village.people[pid]
        village.adjust(person, other, 12)
        village.adjust(other, person, 20)
        village.recall(other, person, 14, f"{person.first} came round to say sorry")
        return on.REQUEST_KNOW.format(other=other.first, what=what, **names), [other]
    if say == "coat":
        fond = diaries._sweet_on(village, person) if not person.partner else None
        other = village.people.get(person.partner) or fond or max(others, key=lambda p: person.relations.get(p.id, 0), default=None)
        person.mood += 12
        if not other:
            return on.REQUEST_NOBODY.format(**names), []
        village.adjust(person, other, 10)
        village.adjust(other, person, 4)
        wording = on.REQUEST_PARTNER if other.id == person.partner else on.REQUEST_FOND if other is fond else on.REQUEST_FRIEND
        return wording.format(other=other.first, **names), [other]
    if say == "ladder" and len(others) > 2:
        three = dice.sample(others, 3)
        for other in three:
            village.adjust(other, person, 7)
        names.update(zip("abc", (p.first for p in three)), **dict(zip("xyz", dice.sample(on.REQUEST_THINGS, 3))))
        return dice.choice(on.REQUEST_LADDER).format(**names), three
    if diaries.today_is(village, person):
        person.mood += 25
        return on.REQUEST_BIRTHDAY.format(**names), []
    person.mood += 12
    many = _count(dice.randint(3, 9))
    return dice.choice(on.REQUEST_HAPPY).format(n=many, N=_capital(many), **names), []


# ---------------------------------------------------------------------------
# What the browser is told
# ---------------------------------------------------------------------------
MAKERS = dict(local=_local, light=_light, heavy=_heavy, over=_over, alarm=_alarm, numbers=_numbers, crossed=_crossed, sea=_sea)


def broadcast(village, key, minute=None):
    """Whatever is on one station at this moment."""
    show = MAKERS[key](village, village.minute if minute is None else minute)
    return dict(show, key=key, id=f"{key}-{show['start']}")


def tape(village, begins):
    """Something that was on earlier today. Somebody has been taping it all, in case."""
    slot = next((s for s in LOCAL if s[0] == begins), None) if type(begins) is int else None
    if not slot:
        raise ValueError("there is no such programme")
    if begins > village.minute % DAY:
        raise ValueError("that has not been on yet")
    return dict(broadcast(village, "local", village.minute - village.minute % DAY + begins), key="tape", id=f"tape-{village.minute // DAY}-{begins}")


def found(village, key):
    """You have heard one of them clearly for the first time."""
    if type(key) is not str or key not in MAKERS:
        raise ValueError("there is nothing there but a sort of frying noise")
    state = _state(village)
    if key not in state["heard"]:
        state["heard"].append(key)
    return page(village)


def page(village):
    state, now = village.wireless or {}, village.minute % DAY
    heard = state.get("heard", [])
    names = dict(local="The Local Service", light="Light Music", heavy="The Heavy Programme", over=f"Radio {call_sign(village)}", alarm="Somebody else's baby", numbers="The numbers", crossed="A crossed line", sea="The sea")
    playing = _slot(now)[0]
    asked, met = state.get("request"), state.get("met") is not None
    cats = sorted(village.cats, key=lambda c: c["name"])
    cat = cats[village.minute // DAY % len(cats)] if cats else None
    return dict(
        minute=village.minute, day=village.minute // DAY, village=village.names["village"],
        stations=[dict(broadcast(village, key), at=at, name=names[key], marked=key in MARKED) for key, at in STATIONS],
        heard=[k for k, _ in STATIONS if k in heard], dark=village.is_dark(), rough=village.sky() == "storm",
        cat=dict(name=cat["name"], colour=cat["colour"]) if cat else None,
        guide=[dict(at=village.clock(begins), begins=begins, title=title, been=begins < playing, on=begins == playing) for begins, key, title in LOCAL if key != "nobody"],
        envelope=_written(village), tins=state.get("tins", 0), solved_so_far=state.get("solved", 0), met=village.people[state["sender"]].name if met else "",
        bench=state.get("tins", 0) >= TINS and not met, waiting=expected(village),
        ask=dict(people=[dict(id=p.id, name=p.name) for p in sorted(_grown_ups(village), key=lambda p: p.name)], messages=on.REQUESTS, tunes=TUNES, done=state.get("asked", -1) == village.minute // DAY,
                 coming=dict(name=village.people[asked["who"]].name, at=village.clock(asked["at"])) if asked and not asked["played"] else None))
