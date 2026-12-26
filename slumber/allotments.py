"""
The allotments: eight plots, one vegetable, and no mercy.

There are two contests a year. The summer one is sown on the first of April and
weighed on the second Saturday in September. The winter one is sown on the first
of October and weighed on the last Saturday in February. Everybody grows the same
vegetable, so that nobody can say it was not a fair fight. They say it anyway.

Seven plots belong to villagers. The eighth is yours to look after, whether you
have moved in or not, and you may do one thing on the allotments each village day.

One of the seven growers is a rotter. Who it is stays secret, but the clues they
leave behind are always true.
"""
import random
from datetime import date, timedelta

from . import almanac, visiting, words
from .resident import noticed, tidy_name

DAY = 1440
YOURS = 7                      # the number of your plot, counting from 0
STEADY = 0.7                   # how much of a day's growing your plot does without you
LAST_LAP = 55                  # the rotter only bothers in the last few weeks
WET = ("drizzle", "rain", "storm", "snow")
JOBS_TO_DO = ("water", "feed", "talk", "pests", "watch", "accuse", "name")


# ---------------------------------------------------------------------------
# The calendar
# ---------------------------------------------------------------------------
def contest_on(day):
    """The contest that matters on this day: (its name, when it was sown, when it is weighed)."""
    winter = day.year - (day < date(day.year, 4, 1))
    if day >= date(day.year, 10, 1) or day < date(day.year, 4, 1):
        return f"winter {winter}", date(winter, 10, 1), almanac.vegetable_shows(winter + 1)[0]
    return f"summer {day.year}", date(day.year, 4, 1), almanac.vegetable_shows(day.year)[1]


def _begin(village, honours):
    """Mark out the plots. In an older village that has never had any, they turn out to have been there all along."""
    today = village.today()
    name, sown, weighed = contest_on(today)
    # These dice are separate from the village's own, so that asking to see the plots changes nothing else.
    rng = random.Random(f"{village.seed} {name}")
    veg = rng.choice([v for v in words.GIANTS if words.GIANTS[v]["season"] == name.split()[0]])
    growers = _choose(village, rng, 7)
    plots = [dict(who=p.id, grown=0.0, pests=False, tended=False, skill=round(_skill(p) + rng.uniform(-0.05, 0.05), 3)) for p in growers]
    plots += [dict(who="", grown=0.0, pests=False, tended=False, skill=0.0) for _ in range(YOURS - len(plots) + 1)]
    days = (min(today, weighed) - sown).days
    for plot in plots:
        for _ in range(days):
            plot["grown"] += STEADY if not plot["who"] else max(0, 0.55 + plot["skill"] + rng.gauss(0.08, 0.1))
    shady = [p for p in growers if not set(p.traits) & {"kind", "honest"}] or growers
    likely = [1 + 2 * len(set(p.traits) & {"proud", "grumpy", "daring", "nosy"}) for p in shady]
    rotter = rng.choices(shady, likely)[0].id if shady else ""
    village.plots = dict(contest=name, veg=veg, sown=sown.isoformat(), weighed=weighed.isoformat(), plots=plots, rotter=rotter, clues=[],
                         plan=None, caught=False, accused=[], watching=None, acted=-1, extra=0.0, named="", notes=[], results=[],
                         done=today > weighed, story="", honours=honours)


def _choose(village, rng, number):
    """Whoever likes vegetables, and then whoever likes winning. One to a cottage."""
    chosen, homes, taken = [], set(), {plot["who"] for plot in village.plots["plots"]} if village.plots else set()
    able = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you]
    able.sort(key=lambda p: -(4 * (p.hobby == "vegetables") + ("proud" in p.traits) + ("early" in p.traits) + (p.id in taken) + 1.5 * rng.random()))
    for person in able:
        if person.home not in homes and len(chosen) < number:
            chosen.append(person)
            homes.add(person.home)
    return chosen


def _skill(person):
    return 0.16 * (person.hobby == "vegetables") + 0.05 * ("tidy" in person.traits) + 0.04 * ("early" in person.traits) - 0.06 * ("dreamy" in person.traits)


# ---------------------------------------------------------------------------
# Handy questions
# ---------------------------------------------------------------------------
def current(village):
    if not village.plots:
        _begin(village, dict(champions=[], records={}))
    return village.plots


def length(now):
    return (date.fromisoformat(now["weighed"]) - date.fromisoformat(now["sown"])).days


def ounces(now, plot):
    """Weight goes up with the square of the time spent growing, near enough."""
    part = plot["grown"] / length(now)
    return max(1, round(words.GIANTS[now["veg"]]["heavy"] * 16 * part * part))


def in_words(weight):
    pounds, over = divmod(weight, 16)
    return " ".join(([f"{pounds} lb"] if pounds else []) + ([f"{over} oz"] if over or not pounds else []))


def grows_here(village, person):
    """The vegetable this person is seeing to, or nothing."""
    now = village.plots
    if now and not now["done"] and any(plot["who"] == person.id for plot in now["plots"]):
        return now["veg"]
    return ""


def _yours(now):
    return now["plots"][YOURS]


def _grower(village, plot):
    """What to call whoever has this plot."""
    if plot["who"]:
        return village.people[plot["who"]].name
    return village.people[village.you["id"]].name if village.you else "Somebody nobody recognised"


def _note(village, text):
    now = village.plots
    now["notes"].append([village.minute, text[0].upper() + text[1:]])
    del now["notes"][:-12]


# ---------------------------------------------------------------------------
# Day by day
# ---------------------------------------------------------------------------
def watch(village):
    """Every ten minutes: is anybody down there seeing to things?"""
    for plot in village.plots["plots"]:
        if plot["who"] and not plot["tended"] and village.people[plot["who"]].place == "allotments":
            plot["tended"] = True


def new_day(village):
    now, today, rng = current(village), village.today(), village.rng
    if contest_on(today)[0] != now["contest"]:
        _begin(village, now["honours"])
        village.tell(f"The allotments have been dug over, and everybody has sown {words.GIANTS[village.plots['veg']]['many']}. "
                     f"There is one plot spare, for anybody passing.", "veg", 5)
        return
    if now["done"]:
        return
    _somebody_takes_over(village)
    _night(village)
    sky, pest = village.almanac_log[-1] if village.almanac_log else village.weather, _pest(now)
    wet, cold = sky["am"] in WET or sky["pm"] in WET, sky["temp"] < 0
    for number, plot in enumerate(now["plots"]):
        growth = 0.1 * wet - 0.1 * cold - 0.4 * plot["pests"]
        if plot["who"]:
            growth += 0.48 + plot["skill"] + 0.25 * plot["tended"] + rng.gauss(0, 0.08)
        else:
            growth += STEADY
        plot["grown"] += max(0, growth)
        if plot["pests"]:
            plot["pests"] = rng.random() > (0.5 if plot["tended"] else 0.12)
        elif rng.random() < 0.03:
            plot["pests"] = True
            if number == YOURS:
                _note(village, f"There are {pest} on your plot. It would be as well to do something about them.")
        plot["tended"] = False
    left = (date.fromisoformat(now["weighed"]) - today).days
    if left == 14:
        first = max((p for p in now["plots"]), key=lambda p: p["grown"])
        whose = "the spare plot" if not first["who"] else f"{_grower(village, first)}\u2019s plot"
        village.tell(f"It is two weeks until the {now['veg']}s are weighed, and all eyes are on {whose}. Some of the eyes have brought a tape measure.", "veg", 6)
    _plan(village, left)


def _pest(now):
    return "slugs" if now["contest"].startswith("summer") else "pigeons"


def _somebody_takes_over(village):
    now, away = village.plots, visiting.away(village)
    for plot in now["plots"]:
        if plot["who"] and not village.people[plot["who"]].alive and plot["who"] not in away:
            old, taken = village.people[plot["who"]], {p["who"] for p in now["plots"]}
            spare = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and p.id not in taken]
            if now["rotter"] == old.id:
                now["rotter"], now["plan"] = "", None
            if not spare:
                continue
            heir = max(spare, key=lambda p: (p.hobby == "vegetables", old.relations.get(p.id, 0), p.id))
            plot["who"], plot["skill"] = heir.id, _skill(heir)
            _note(village, f"{heir.name} has taken over {old.name}\u2019s plot, and is reading up on it.")


# ---------------------------------------------------------------------------
# The rotter
# ---------------------------------------------------------------------------
def _plan(village, left):
    """Decide, a day ahead, whether anything is going to happen tomorrow night. It is only fair to give a hint."""
    now, rng = village.plots, village.rng
    now["plan"] = None
    if now["caught"] or not now["rotter"] or not 2 < left < LAST_LAP or not village.people[now["rotter"]].alive or rng.random() > 0.11:
        return
    others = [n for n, plot in enumerate(now["plots"]) if plot["who"] != now["rotter"]]
    others.sort(key=lambda n: -now["plots"][n]["grown"])
    target = others[0] if rng.random() < 0.7 else rng.choice(others[1:4])
    now["plan"] = dict(night=village.minute // DAY, plot=target)
    if rng.random() < 0.8:
        whose = "your plot" if target == YOURS else f"{_grower(village, now['plots'][target])}\u2019s plot"
        _note(village, rng.choice(words.PLOT_WARNINGS).format(whose=whose))


def _clues(person):
    size = {"short": "a small", "middling": "an ordinary", "tall": "an enormous"}[person.height]
    return [f"a thread of {person.coat} wool, caught on the wire", f"{size} footprint, going away in a hurry", words.HOBBIES[person.hobby][2]]


def _night(village):
    """What happened down there while everybody was asleep."""
    now, last_night = village.plots, village.minute // DAY - 1
    plan, watching = now["plan"], now["watching"]
    now["plan"], now["watching"] = None, None
    watched = watching["plot"] if watching and watching["night"] == last_night else None
    if not plan or plan["night"] != last_night or not village.people[now["rotter"]].alive:
        if watched is not None:
            _note(village, village.rng.choice(words.QUIET_NIGHTS))
        return
    if watched == plan["plot"]:
        _caught(village, plan["plot"], "was caught in the act")
        return
    plot = now["plots"][plan["plot"]]
    plot["grown"] *= 0.95
    left = [c for c in _clues(village.people[now["rotter"]]) if c not in now["clues"]]
    whose = "the spare plot" if not plot["who"] else f"{_grower(village, plot)}\u2019s plot"
    ways = ["There was trouble on {whose} in the night: {deed}.", "Somebody has been on {whose} in the dark. To be exact, {deed}.", "The sun came up on {whose}, and on a scandal: {deed}.", "All was not well on {whose} this morning. It seems that {deed}."]
    text = ways[village.minute // 1440 % len(ways)].format(whose=whose, deed=village.rng.choice(words.DIRTY_DEEDS).format(veg=now["veg"]))
    if left:
        clue = village.rng.choice(left)
        now["clues"].append(clue)
        text += f" Left behind: {clue}."
    if watched is not None:
        text += " Whoever was sitting up was sitting by the wrong plot."
    _note(village, text)
    village.tell(text, "veg", 6, [village.people[plot["who"]]] if plot["who"] else [])


def _caught(village, number, how):
    now = village.plots
    rotter, plot = village.people[now["rotter"]], now["plots"][number] if number is not None else None
    now["caught"], now["plan"] = True, None
    whose = "" if plot is None else " by the spare plot" if not plot["who"] else f" by {_grower(village, plot)}\u2019s plot"
    excuse = village.rng.choice(words.ROTTEN_EXCUSES).format(veg=now["veg"])
    text = f"{rotter.name} {how}{whose}, and said: \u201c{excuse}\u201d {rotter.first} is out of the {now['veg']} contest."
    _note(village, text)
    rotter.mood -= 15
    village.tell(text, "veg", 8, [rotter])
    for other in now["plots"]:
        if other["who"] and other["who"] != rotter.id:
            village.recall(village.people[other["who"]], rotter, -12, f"{rotter.first} was caught at the allotments with a fork")


# ---------------------------------------------------------------------------
# What you can do
# ---------------------------------------------------------------------------
def may_act(village):
    now = current(village)
    return not now["done"] and now["acted"] != village.minute // DAY


def act(village, job, body):
    """One thing a day. Returns what came of it."""
    now, mine, today = current(village), _yours(current(village)), village.minute // DAY
    if job not in JOBS_TO_DO:
        raise ValueError("that is not something one does on an allotment")
    if now["done"]:
        raise ValueError("there is nothing left to do until the next sowing")
    if job == "name":
        now["named"] = tidy_name(body["name"])
        return f"The {now['veg']} is now called {now['named']}, and has taken it well."
    if not may_act(village):
        raise ValueError("you have done your bit for today")
    pest = _pest(now)
    if job == "watch":
        number = body["plot"]
        if isinstance(number, bool) or not isinstance(number, int) or not 0 <= number <= YOURS:
            raise ValueError("there is no such plot")
        now["watching"] = dict(night=today, plot=number)
        said = "You have a deckchair, a flask and a torch. You will know in the morning."
    elif job == "accuse":
        said = _accuse(village, body["id"])
    elif job == "pests":
        said = f"You have dealt with the {pest}. They have been taken to the far side of the river, and spoken to." if mine["pests"] else \
               f"There were no {pest}. You looked under everything, twice, and feel better for it."
        _help(now, 1.2 if mine["pests"] else 0.2)
        mine["pests"] = False
    elif job == "water":
        wet = village.sky() in WET
        said = f"You watered the {now['veg']} in the rain. It looked at you." if wet else f"The {now['veg']} has had a good drink."
        _help(now, 0.2 if wet else 1.6)
    elif job == "feed":
        fed = now.get("fed", -9)
        said = f"It has not finished the last lot. The {now['veg']} looks bilious." if today - fed < 4 else words.FEEDS[today % len(words.FEEDS)]
        _help(now, -0.8 if today - fed < 4 else 2.6)
        now["fed"] = today
    else:
        said = words.PLOT_TALK[today % len(words.PLOT_TALK)].format(name=now["named"] or f"the {now['veg']}")
        _help(now, 1.1)
    now["acted"] = today
    return said


def lend_a_hand(village, first):
    """Somebody who owed you one has been down there all morning. It doesn't use up your own turn."""
    now, mine = current(village), _yours(current(village))
    pests, mine["pests"] = mine["pests"], False
    _help(now, 5)
    said = f"{first} has spent the morning with your {now['veg']}. " + (f"The {_pest(now)} have gone, and won’t say what happened." if pests else "It has been watered, fed, dusted and told that it is doing well.")
    _note(village, said)
    return said


def _help(now, amount):
    """Every little helps, but each little helps less than the one before."""
    if amount > 0:
        amount *= max(0.05, 1 - now["extra"] / 45)
        now["extra"] += amount
    _yours(now)["grown"] = max(0, _yours(now)["grown"] + amount)


def _accuse(village, who):
    now = village.plots
    if now["caught"] or not now["clues"]:
        raise ValueError("there is nothing to accuse anybody of")
    if who not in {plot["who"] for plot in now["plots"] if plot["who"]} or who in now["accused"] or not village.people[who].alive:
        raise ValueError("you cannot accuse them")
    now["accused"].append(who)
    person = village.people[who]
    if who == now["rotter"]:
        _caught(village, None, "was accused to their face at the allotments, went the colour of a beetroot")
        return f"{person.first} went the colour of a beetroot. It was {person.first} all along."
    person.mood -= 8
    noticed(village, person, -10, f"{{me}} accused {person.first} of interfering with the {now['veg']}s")
    said = f"{person.name} was accused of interfering with other people\u2019s {now['veg']}s, and had been at home all night with a cold."
    _note(village, said)
    village.tell(said, "veg", 4, [person])
    return f"It was not {person.first}. {person.first} has asked for that to be written down."


# ---------------------------------------------------------------------------
# The weighing
# ---------------------------------------------------------------------------
def weigh(village, event):
    now, rng, veg = village.plots, village.rng, village.plots["veg"]
    if now["done"]:
        return
    now["done"], now["plan"], away = True, None, visiting.away(village)
    entries = []
    for number, plot in enumerate(now["plots"]):
        if not plot["who"] and number != YOURS or plot["who"] in away:
            continue
        entries.append(dict(plot=number, who=plot["who"], name=_grower(village, plot), weight=ounces(now, plot), out=""))
    for entry in entries:
        if now["caught"] and entry["who"] == now["rotter"]:
            entry["out"] = "Not allowed in the building."
    # Now and then somebody has been to the shop.
    tempted = [e for e in entries if e["who"] and not e["out"] and set(village.people[e["who"]].traits) & {"proud", "daring"}]
    if tempted and rng.random() < 0.3:
        cheat = min(tempted, key=lambda e: e["weight"])
        cheat["weight"] = round(cheat["weight"] * 1.6)
        cheat["out"] = rng.choice(words.SHOP_BOUGHT)
    entries.sort(key=lambda e: (bool(e["out"]), -e["weight"], e["plot"]))
    fair, places = [e for e in entries if not e["out"]], ["First", "Second", "Third"]
    remarks = rng.sample(words.ALSO_RAN, len(words.ALSO_RAN))
    for place, entry in enumerate(fair):
        entry["say"] = places[place] if place < 3 else remarks.pop()
    for entry in entries:
        entry["say"] = entry["out"] or entry["say"]
    now["results"] = [dict(who=e["who"], name=e["name"], yours=e["plot"] == YOURS, weight=in_words(e["weight"]), say=e["say"], out=bool(e["out"]))
                      for e in entries]
    if len(fair) < 2:
        now["story"] = "There were not enough vegetables to hold a contest, so everybody had soup."
        village.tell(now["story"], "veg", 6)
        return
    first, runner_up = fair[0], fair[1]
    called = f", a {veg} called {now['named']}," if first["plot"] == YOURS and now["named"] else ""
    margin = first["weight"] - runner_up["weight"]
    text = (f"{first['name']} won the {event['name'].removeprefix('the ')} with {in_words(first['weight'])} of {veg}{called} beating {runner_up['name']} by "
            f"{in_words(margin) if margin else 'nothing at all, on the toss of a coin'}.").replace(f"{veg} beating", f"{veg}, beating")
    record = now["honours"]["records"].get(veg)
    if not record or first["weight"] > record[0]:
        if record:
            text += f" It is a village record. The old one was {in_words(record[0])}, and belonged to {record[1]}."
        now["honours"]["records"][veg] = [first["weight"], first["name"], village.today().year]
    rotter = village.people.get(now["rotter"])
    if now["clues"] and not now["caught"] and rotter:
        if first["who"] == rotter.id:
            text += f" Afterwards {rotter.first} was found to have a fork, a torch and no explanation, but nobody has liked to ask for the cup back."
        else:
            text += f" Afterwards {rotter.name} was found to have a fork, a torch and no explanation. {words.ROTTER_REVEALED}"
    now["story"] = text
    now["honours"]["champions"].append(dict(contest=now["contest"], veg=veg, name=first["name"], weight=in_words(first["weight"]), yours=first["plot"] == YOURS))
    del now["honours"]["champions"][:-20]
    winner = village.people[first["who"]] if first["who"] else village.people[village.you["id"]] if village.you else None
    village.tell(text, "veg", 9, [winner] if winner else [])
    village.annals.append(dict(t=village.minute, kind="veg", text=f"{first['name']} grew the heaviest {veg}: {in_words(first['weight'])}."))
    if winner:
        winner.mood += 18
        for entry in fair[1:4]:
            loser = village.people.get(entry["who"])
            if loser and loser is not winner and set(loser.traits) & {"proud", "grumpy"}:
                village.recall(loser, winner, -9, f"{winner.first}\u2019s {veg} was heavier")
            elif loser and loser is not winner:
                village.recall(winner, loser, 6, f"{loser.first} shook hands over the {veg}s")


# ---------------------------------------------------------------------------
# For the browser
# ---------------------------------------------------------------------------
def on_the_map(village):
    """Enough to draw them with: which vegetable, and how big each is out of ten."""
    now = current(village)
    return [now["veg"], [0 if now["done"] else 1 + min(9, int(9 * plot["grown"] / length(now))) for plot in now["plots"]]]


def board(village):
    """Everything there is to see. Who the rotter is, and what they have planned, are not."""
    now, today = current(village), village.today()
    weighed, rows = date.fromisoformat(now["weighed"]), []
    away = visiting.away(village)
    for number, plot in enumerate(now["plots"]):
        person = village.people.get(plot["who"])
        if not person and number != YOURS:
            continue
        rows.append(dict(plot=number, who=plot["who"], yours=number == YOURS, name=person.name if person else now["named"] or "Your plot",
                         weight=in_words(ounces(now, plot)), size=ounces(now, plot), pests=plot["pests"], away=plot["who"] in away,
                         looks=f"{person.height}, {person.coat} coat, keen on {person.hobby}" if person else "",
                         accused=plot["who"] in now["accused"]))
    rows.sort(key=lambda r: -r["size"])
    champions = [dict(c, when=c["contest"].capitalize()) for c in now["honours"]["champions"][::-1]]
    records = [dict(veg=v, weight=in_words(r[0]), name=r[1], year=r[2]) for v, r in sorted(now["honours"]["records"].items())]
    following = contest_on(weighed + timedelta(days=1))
    next_sowing = date(weighed.year, 10, 1) if following[0].startswith("summer") else date(weighed.year, 4, 1)
    watching = now["watching"]["plot"] if now["watching"] and now["watching"]["night"] == village.minute // DAY else None
    return dict(veg=now["veg"], many=words.GIANTS[now["veg"]]["many"], show=almanac.show_name(weighed), when=f"{weighed:%A} {weighed.day} {weighed:%B}",
                days=(weighed - today).days, done=now["done"], may=may_act(village), rows=rows, clues=now["clues"], caught=now["caught"],
                watching=watching, named=now["named"], pest=_pest(now), results=now["results"], story=now["story"], champions=champions, records=records,
                next=f"{next_sowing.day} {next_sowing:%B}",
                notes=[dict(when=f"{(d := village.date_of(t)).day} {d:%B}", text=text) for t, text in now["notes"][::-1]])
