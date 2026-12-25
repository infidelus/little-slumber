"""
The Raft Race, on the last Saturday in July.

A raft is a barn door with eight places underneath it, whatever can be found in people's
sheds to go in them, and two people sitting on top. Whether it floats is not decided by
dice. Everything has a weight, and holds up so much when it is under the water. The raft
goes down until the water is holding up as much as it weighs, and it leans until the two
ends balance. Then it goes down the river for as long as it stays up, and some of the
things that it is made of let the water in.

There are three rafts besides yours, and the same sums are done for all of them. Theirs
were designed by people who had not done any sums at all.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import almanac, resident

DAY = 1440
OPENS = 9 * 60                          # on the Monday before
STARTS, OFF, ENDS = 14 * 60, 14 * 60 + 10, 15 * 60 + 30
WIDE = 8                                # places under the door
DECK = 34                               # what the door weighs, in kilos
COURSE = 100                            # how far it is, in raft lengths, more or less
LONGEST = 60                            # minutes, and then everybody goes home
WET = 1.3                               # how deep the water can be at your place before you are in it. At 1 it is level with the door
MIDDLE = (WIDE - 1) / 2

# What there is to make one out of. Wide, weight, what it holds up, how much of that has gone after half an hour,
# how much water it soaks up by then, and how much it gets in the way.
JUNK = {
    "barrel": (1, 9, 62, 0, 0, 1.0, "a beer barrel", "It’s empty. It was full this morning."),
    "tube": (1, 2, 37, 0, 0, 1.1, "a tractor’s inner tube", "It holds air, and it’s nearly round."),
    "bottles": (1, 1, 27, 0, 0, .8, "a sack of lemonade bottles", "They’re all empty, and somebody has been very sick."),
    "crate": (1, 3, 22, 0, 0, 1.2, "a crate of table tennis balls", "There are four hundred of them, and they all want to go up."),
    "bale": (1, 12, 58, .1, 38, 1.2, "a bale of straw", "It’s light, until it gets wet."),
    "chest": (1, 6, 54, .75, 0, 1.0, "a tea chest", "The water comes in, but it comes in slowly. It’ll be a brew by the end."),
    "bath": (2, 58, 175, 0, 0, 1.3, "a cast iron bath", "It weighs as much as a person. The plug is in, and it’s been tied down."),
    "wardrobe": (2, 34, 140, .5, 0, 1.3, "a wardrobe", "It’s watertight, apart from the doors."),
    "fridge": (2, 40, 132, 0, 0, 1.1, "a fridge", "It doesn’t leak. The light might still come on."),
    "pool": (3, 3, 150, .7, 0, 1.0, "a paddling pool", "It’s blown up nice and hard. There’s a sticking plaster on it."),
    "bass": (3, 12, 118, 0, 0, .6, "a double bass case", "It’s a lovely shape for it. The double bass isn’t happy."),
    "canoe": (3, 15, 128, .25, 0, .45, "half a canoe", "It’s the front half."),
}
NAMES = ["Unsinkable II", "The Damp Squid", "Pier Pressure", "HMS Regret", "The Codfather", "Knot Again", "Sofa So Good", "Seas the Day", "Tub of Worries", "The Floating Voter", "Plan Bee", "Row Your Own", "The Wet Weekend",
         "Mostly Afloat", "Bob", "The Incredible Sink", "A Bridge Too Low", "Moor or Less"]
TEAMS = [("the pub", ("landlord", "barstaff")), ("the church", ("vicar",)), ("the farm", ("farmer", "farmhand"))]


# -- the sums --------------------------------------------------------------------------------
def _parts(layout, minute):
    """What each thing holds up by now, and what it weighs: (first place, how wide, lift, weight, how much it gets in the way)."""
    gone = min(1.0, minute / 30)
    return [(at, w, lift * (1 - leak * gone), heavy + soak * gone, drag) for kind, at in layout for w, heavy, lift, leak, soak, drag, _, _ in (JUNK[kind],)]


def settle(layout, crew, minute=0):
    """
    How deep it sits in the middle, and how much deeper that gets for each place to the right. The
    crew are (place, weight). It gives nothing at all if there is too much raft and not enough air,
    or if it would turn over.

    Two things have to balance: all of the weight, and which end it is at. So this guesses how much
    the raft leans, finds how deep that would make it, and looks at which way it would tip.
    """
    parts = _parts(layout, minute)
    weight = DECK + sum(p[3] for p in parts) + sum(k for _, k in crew)
    turning = sum(p[3] * (p[0] + (p[1] - 1) / 2 - MIDDLE) for p in parts) + sum(k * (at - MIDDLE) for at, k in crew)
    places = [(at + i - MIDDLE, lift / wide) for at, wide, lift, _, _ in parts for i in range(wide)]
    if sum(lift for _, lift in places) <= weight:
        return None

    def under(depth, lean):
        """How much is being held up, and which way that would turn it."""
        up = turn = 0.0
        for x, lift in places:
            held = lift * min(1.0, max(0.0, depth + lean * x))
            up += held
            turn += held * x
        return up, turn

    low, high = -.6, .6
    for _ in range(18):
        lean = (low + high) / 2
        a, b = -3.0, 4.0
        for _ in range(18):
            depth = (a + b) / 2
            if under(depth, lean)[0] < weight:
                a = depth
            else:
                b = depth
        if under(depth, lean)[1] < turning:
            low = lean
        else:
            high = lean
    return (depth, lean) if abs(lean) < .5 else None


def sail(layout, crew):
    """The whole race for one raft: a list with one entry a minute, of how far, how deep, how much of a lean and who is still on it. The crew are (place, weight, how well they paddle)."""
    aboard, far, log, fell = [0, 1], 0.0, [], []
    drag = {place: d for at, w, _, _, d in _parts(layout, 0) for place in range(at, at + w)}
    for minute in range(LONGEST + 1):
        while True:
            sits = settle(layout, [crew[i][:2] for i in aboard], minute)
            if sits is None:
                fell += [(i, minute) for i in aboard]
                log.append([round(far, 2), None, 0, ""])
                return dict(log=log, time=None, far=round(far, 1), fell=fell, sank=True)
            depths = {i: sits[0] + sits[1] * (crew[i][0] - MIDDLE) for i in aboard}
            wettest = max(aboard, key=lambda i: (depths[i], i))
            if depths[wettest] <= WET:
                break
            aboard.remove(wettest)
            fell.append((wettest, minute))
            if not aboard:
                log.append([round(far, 2), None, 0, ""])
                return dict(log=log, time=None, far=round(far, 1), fell=fell, sank=False)
        log.append([round(far, 2), round(sits[0], 3), round(sits[1], 4), "".join(map(str, aboard))])
        if far >= COURSE:
            return dict(log=log, time=minute, far=COURSE, fell=fell, sank=False)
        push = sum(crew[i][2] for i in aboard)
        dragging = sum(min(1.15, max(0.0, sits[0] + sits[1] * (x - MIDDLE))) * drag.get(x, .3) for x in range(WIDE)) / WIDE
        # The river does some of it, whatever you do.
        far += 1.1 + push * 1.9 / (.45 + dragging + 3 * abs(sits[1]))
    return dict(log=log, time=None, far=round(far, 1), fell=fell, sank=False)


def fits(layout):
    """Whether everything in it is in a place of its own."""
    used = [at + i for kind, at in layout for i in range(JUNK[kind][0])]
    return len(used) == len(set(used)) and all(0 <= x < WIDE for x in used)


def _throw_together(dice, kinds, crew, tries):
    """Somebody's idea of a raft. The more often they start again, the better it gets."""
    best = None
    for _ in range(tries):
        pile, layout, at = kinds[:], [], dice.choice([0, 0, 0, 1])
        dice.shuffle(pile)
        for kind in pile:
            if at + JUNK[kind][0] <= WIDE:
                layout.append((kind, at))
                at += JUNK[kind][0]
        seats = sorted(dice.sample(range(1, 7), 2))
        on = [(seats[i], *crew[i][1:]) for i in (0, 1)]
        late = settle(layout, [c[:2] for c in on], 22)
        good = -9 if late is None else -abs(late[1]) * 12 - late[0]
        if best is None or good > best[0]:
            best = (good, layout, seats)
    return best[1], best[2]


# -- the week before -------------------------------------------------------------------------
def race_day(year):
    return next(almanac.date(year, 7, d) for d in range(31, 24, -1) if almanac.is_raft_day(almanac.date(year, 7, d)))


def current(village):
    return village.raft["now"] if village.raft else None


def is_open(village):
    now = current(village)
    return bool(now) and not now["result"] and village.minute < now["day"] * DAY + OFF


def _load(person, dice, today):
    """What somebody weighs, in kilos, and how well they paddle. Nobody has been asked."""
    weight = {"short": 58, "middling": 69, "tall": 81}[person.height] + dice.randint(-4, 5)
    strong = 1 + .12 * ("daring" in person.traits) + .1 * (person.hobby == "fishing") - .15 * (person.age(today) > 60) + dice.randint(-4, 4) / 100
    return weight, round(strong, 2)


def _begin(village, day):
    today = village.today()
    dice = random.Random(f"raft {village.seed} {day.year}")
    free = sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting) and p.age(today) < 76), key=lambda p: p.id)
    dice.shuffle(free)
    if len(free) < 10:
        return
    loads = {p.id: _load(p, dice, today) for p in free}
    names, rafts = dice.sample(range(len(NAMES)), 6), []
    for n, ((team, jobs), tries) in enumerate(zip(TEAMS, dice.sample([1, 3, 7], 3))):
        free.sort(key=lambda p: p.job not in jobs)          # whoever works there first, and then anybody
        pair = [free.pop(0), free.pop(0)]
        crew = [(0, *loads[p.id]) for p in pair]
        layout, seats = _throw_together(dice, dice.sample(list(JUNK), 9), crew, tries)
        rafts.append(dict(name=names[n], team=team, crew=[[p.id, seats[i], *loads[p.id]] for i, p in enumerate(pair)], layout=[list(one) for one in layout]))
    hands = [[p.id, *loads[p.id]] for p in free[:4]]
    while True:
        pile = [kind for kind in dice.sample(list(JUNK), 8)]
        crew = [(0, *hands[i][1:]) for i in (0, 1)]
        layout, seats = _throw_together(dice, pile, crew, 14)
        if sail(layout, [(seats[i], *hands[i][1:]) for i in (0, 1)])["time"]:
            break                                            # it can be done, then
    village.raft = village.raft or dict(now=None, past=[])
    village.raft["now"] = dict(year=day.year, day=village.minute // DAY + (day - today).days, rafts=rafts, hands=hands, pile=pile, names=names[3:], mine=None, result=None, told=False)


def watch(village):
    """Every ten minutes."""
    now, today, time = current(village), village.today(), village.minute % DAY
    if now and village.minute // DAY >= now["day"] + 3:
        village.raft["now"] = now = None
    if now and not now["result"] and village.minute >= now["day"] * DAY + OFF:
        _race(village, now)
    if not now and today.month == 7 and time >= OPENS:
        day = race_day(today.year)
        ahead = (day - today).days
        if 0 <= ahead <= 5 and (ahead or time < 12 * 60) and not any(p["year"] == today.year for p in (village.raft or {"past": []})["past"]):
            _begin(village, day)


def begin(village):
    """Whoever is on a raft has to be there."""
    now = current(village)
    if not now or now["day"] != village.minute // DAY:
        return []
    everybody = [c[0] for r in _all(now) for c in r["crew"]] + [h[0] for h in now["hands"]]
    return [i for i in dict.fromkeys(everybody) if village.people[i].alive]


def _all(now):
    return now["rafts"] + ([now["mine"]] if now["mine"] else [])


# -- yours -----------------------------------------------------------------------------------
def _checked(village, layout, crew):
    now = current(village)
    if not is_open(village):
        raise ValueError("the rafts are already on the river")
    if type(layout) is not list or type(crew) is not list or not all(type(one) is list and len(one) == 2 and type(one[0]) is str and type(one[1]) is int for one in layout + crew):
        raise ValueError("that isn’t a raft")
    kinds, who, seats = [k for k, _ in layout], [i for i, _ in crew], [at for _, at in crew]
    if len(set(kinds)) != len(kinds) or not set(kinds) <= set(now["pile"]):
        raise ValueError("there is only one of each thing in the heap")
    if not fits([(k, at) for k, at in layout]):
        raise ValueError("two things can’t go in the same place, and nothing can stick out at the end")
    if len(set(who)) != 2 or len(who) != 2 or not set(who) <= {h[0] for h in now["hands"]}:
        raise ValueError("it needs two people on it")
    if len(set(seats)) != 2 or not all(0 <= at < WIDE for at in seats):
        raise ValueError("they can’t both sit in the same place, and they do have to be on the raft")
    loads = {h[0]: h[1:] for h in now["hands"]}
    return [[k, at] for k, at in layout], [[i, at, *loads[i]] for i, at in crew]


def try_out(village, layout, crew):
    """Half an hour in the duck pond. It doesn't go anywhere, but you can see what happens to it."""
    layout, crew = _checked(village, layout, crew)
    went = sail(layout, [c[1:] for c in crew])
    log = [one[1:] for one in went["log"]]
    if len(log) < 31 and log[-1][0] is not None:             # it would have got there by now, but the pond doesn't go anywhere
        for minute in range(len(log), 31):
            sits = settle(layout, [crew[int(i)][1:3] for i in log[-1][2]], minute)
            log.append([round(sits[0], 3), round(sits[1], 4), log[-1][2]] if sits else [None, 0, ""])
            if not sits:
                break
    def turns_over(minute):
        """Whether there is enough to hold it up, so that the trouble is where everything is."""
        parts = _parts(layout, minute)
        return sum(p[2] for p in parts) > DECK + sum(p[3] for p in parts) + sum(crew[int(i)][2] for i in (log[minute - 1][2] if minute else "01"))

    log, names = log[:31], [village.people[c[0]].first for c in crew]
    lost = [(names[i], m) for i, m in went["fell"] if m < len(log)]
    first, last = log[0], log[-1]
    if last[0] is None and turns_over(len(log) - 1):
        said = f"It {'turns over straight away' if len(log) == 1 else f'turns over after {len(log) - 1} minutes'}. There is enough to hold it up, but too much of it is at the wrong end."
    elif first[0] is None:
        said = "It goes straight to the bottom of the pond, which is two feet down. It needs more air in it, or less of everything else."
    elif last[0] is None:
        said = f"It stays up for {len(log) - 1} minutes, and then it doesn’t. Something is letting the water in."
    elif lost:
        said = f"{lost[0][0]} slides off {'straight away' if lost[0][1] == 0 else f'after {lost[0][1]} minutes'}. The water was over that end of the door."
    elif abs(last[1]) > .05:
        said = f"It stays up, but it leans to the {'right' if last[1] > 0 else 'left'}, and it will go round in circles."
    elif last[0] > .85:
        said = "It stays up, and it’s level, but only just out of the water. It will be like paddling a table."
    else:
        said = "It stays up, and it’s level. Several ducks come over to have a look."
    return dict(log=log, said=said)


def enter(village, layout, crew, name):
    """This is the one. You can change your mind until they are off."""
    layout, crew = _checked(village, layout, crew)
    now = current(village)
    if type(name) is not int or name not in now["names"]:
        raise ValueError("it has to be called something")
    now["mine"] = dict(name=name, team="you", crew=crew, layout=layout)
    return f"{NAMES[name]} is in the race. You can still change it, right up until they’re off."


# -- the race --------------------------------------------------------------------------------
def _race(village, now):
    found = []
    for raft in _all(now):
        crew = raft["crew"]
        for one in crew:                                     # somebody may have left the village since Monday
            if not village.people[one[0]].alive:
                spare = next(p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not p.guest and not any(p.id == c[0] for r in _all(now) for c in r["crew"]))
                one[0] = spare.id
        found.append(dict(sail([tuple(one) for one in raft["layout"]], [c[1:] for c in crew]), raft=len(found)))
    order = sorted(range(len(found)), key=lambda n: (found[n]["time"] is None, found[n]["time"] or 0, -found[n]["log"][-1][0], n))
    now["result"] = dict(went=found, order=order)


def _pair(village, raft):
    return [village.people[c[0]] for c in raft["crew"]]


def result(village):
    """What gets said about it afterwards."""
    now = current(village)
    if not now or not now["result"] or now["told"]:
        return None
    now["told"] = True
    rafts, went, order = _all(now), now["result"]["went"], now["result"]["order"]
    first, a_b = order[0], _pair(village, rafts[order[0]])
    a, b = a_b
    if went[first]["time"] is None:
        text = f"Nobody finished the raft race. {NAMES[rafts[first]['name']]} got the furthest."
    else:
        text = f"{a.name} and {b.name} won the raft race on {NAMES[rafts[first]['name']]}, in {went[first]['time']} minutes."
        for one, other in ((a, b), (b, a)):
            one.mood += 12
            village.recall(one, other, 12, f"{a.first} and {b.first} won the raft race")
    for n in order[1:]:
        pair, name = _pair(village, rafts[n]), NAMES[rafts[n]["name"]]
        if went[n]["sank"]:
            for one, other in (pair, pair[::-1]):
                one.mood -= 4
                village.recall(one, other, -6 if set(one.traits) & {"grumpy", "proud"} else 6, f"{name} went down with {pair[0].first} and {pair[1].first} on it")
    if now["mine"]:
        crew, name, sank = _pair(village, now["mine"]), NAMES[now["mine"]["name"]], went[-1]["sank"]
        won = order[0] == len(rafts) - 1 and went[-1]["time"] is not None
        for one in crew:
            what = f"put {crew[0].first} and {crew[1].first} on {name}, and it sank" if sank else f"built {name}, and it won the raft race" if won else f"built {name}, and it floated"
            resident.noticed(village, one, (-6 if set(one.traits) & {"grumpy", "proud"} else 5) if sank else 11 if won else 5, f"{{me}} {what}")
    worst = next((n for n in order[::-1] if went[n]["fell"]), None)
    if worst is not None:
        name, fell = NAMES[rafts[worst]["name"]], went[worst]["fell"]
        if went[worst]["sank"]:
            text += f" {name} went down with all hands, who stood up. The river is two feet deep there."
        else:
            who = _pair(village, rafts[worst])[fell[0][0]]
            text += f" {who.first} fell off {name} {'before it had gone anywhere' if fell[0][1] == 0 else f'after {fell[0][1]} minute' + ('s' if fell[0][1] != 1 else '')}, and walked the rest of the way."
    mine = order.index(len(rafts) - 1) + 1 if now["mine"] else 0
    village.raft["past"].append(dict(year=now["year"], name=NAMES[rafts[first]["name"]], team=rafts[first]["team"], crew=[a.name, b.name], time=went[first]["time"], mine=mine, called=NAMES[now["mine"]["name"]] if mine else "", got=went[-1]["time"] if mine else None))
    del village.raft["past"][:-20]
    return text, a_b


# -- for the browser -------------------------------------------------------------------------
def on_the_map(village):
    """Where they have all got to, while they are on the river."""
    now = current(village)
    if not now or not now["result"] or not now["day"] * DAY + OFF <= village.minute < now["day"] * DAY + ENDS:
        return None
    minute = village.minute - now["day"] * DAY - OFF
    found = []
    for raft, went in zip(_all(now), now["result"]["went"]):
        far, depth, _, aboard = went["log"][min(minute, len(went["log"]) - 1)]
        found.append(dict(crew=[raft["crew"][int(i)][0] for i in aboard], far=round(far / COURSE, 3), sunk=depth is None))
    return found


def page(village):
    now, book = current(village), village.raft or {}
    found = dict(on=bool(now), river=village.names["river"], past=book.get("past", [])[::-1])
    if not now:
        return found

    def person(i):
        p = village.people[i]
        return dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()))

    def shown(raft):
        return dict(name=NAMES[raft["name"]], title=raft["name"], team=raft["team"], layout=raft["layout"], crew=[dict(person(c[0]), at=c[1]) for c in raft["crew"]])

    ahead = now["day"] - village.minute // DAY
    done = now["result"]
    found.update(open=is_open(village), when={0: "this afternoon, at ten past two", 1: "tomorrow, at ten past two"}.get(ahead, "on Saturday, at ten past two"), mine=shown(now["mine"]) if now["mine"] else None, rivals=[shown(r) for r in now["rafts"]],
                 kinds={k: dict(wide=j[0], weight=j[1], lift=j[2], name=j[6], note=j[7]) for k, j in JUNK.items()}, pile=now["pile"], names=[[n, NAMES[n]] for n in now["names"]],
                 hands=[dict(person(i), weight=w, strong="paddles well" if s > 1.05 else "paddles a bit" if s < .92 else "can paddle") for i, w, s in now["hands"]],
                 race=dict(rafts=[dict(shown(r), log=w["log"], time=w["time"], far=round(w["far"]), sank=w["sank"], fell=w["fell"]) for r, w in zip(_all(now), done["went"])], order=done["order"]) if done else None)
    return found
