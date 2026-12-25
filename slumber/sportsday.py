"""
School sports day, on the green, on the second Thursday afternoon in June.

There are three races, and you are standing by the tape. You have to say who was over it
first, and whether anybody was up to something: a thumb on the egg, a hole in the sack,
or a start that was a little before the whistle. A cheat who wins has not won.

The children run the first two. If there are not enough children, somebody will always
say that they are one. The grown-ups run the last, and take it far too seriously.

The races are drawn in web/sportsday.js, from the times that are settled here. It uses
dice of its own, so that nothing else depends on it.
"""
import random

from . import resident

DAY = 1440
RUNNERS = 5
KINDS = ("egg", "sack", "grown")
NAMES = {"egg": "the egg and spoon race", "sack": "the sack race", "grown": "the grown-ups’ race"}
TRICKS = {"egg": "had a thumb on the egg", "sack": "had cut the bottom out of the sack", "grown": "set off before the whistle"}
EARLY = 0.7                    # seconds
EXCUSES = {"egg": ["“It’s not a thumb. It’s just how I hold it.”", "“It was a very nervous egg.”", "“Nobody said which side of it the thumb had to be.”"],
           "sack": ["“It was like that when I got it.”", "“My feet were cold. No, hot.”", "“It’s a sack. It has a hole in it. That’s how you get in.”"],
           "grown": ["“I thought I heard something.”", "“My foot went. I had to go after it.”", "“Some of us have a wedding at four.”"]}
SERIOUS = ["has brought starting blocks.", "has been stretching since five this morning.", "is only doing it for fun, and has said so eleven times.", "had new laces sent from Kettering.", "has not spoken to anybody since Tuesday.",
           "has been weighed.", "ran it by torchlight last night, to be sure of the ground.", "has a flask of something green."]
SMALL = ["has been practising in the kitchen.", "is wearing the lucky socks.", "would rather be fishing.", "says that nobody can stop them now.", "has asked what the prize is, twice.", "has had a banana.", "did not sleep.", "came last year, and came last."]
NOT_SMALL = "says that they are nine."
PROUD = ["{a} has asked for it to be painted up in the hall.", "{a} is still being carried round the green.", "{a} has thanked a great many people, one at a time.", "{a} is going to lie down until Sunday."]


def _event(village):
    return next((e for e in village.events if e["key"] == "sportsday"), None)


def current(village):
    now = village.races["now"] if village.races else None
    return now if now and now["day"] == village.minute // DAY else None


def is_open(village):
    event = _event(village)
    return bool(event and current(village)) and event["start"] <= village.minute % DAY < event["end"]


def _runners(dice, people, today, grown):
    """Five people, and how long each of them takes. The first two are always close."""
    times = [round(dice.uniform(8.2, 9.2), 2)]
    for least, most in ((0.15, 0.32), (0.25, 0.6), (0.25, 0.7), (0.3, 1)):
        times.append(round(times[-1] + dice.uniform(least, most), 2))
    dice.shuffle(times)
    about = dice.sample(SERIOUS if grown else SMALL, len(people))
    return [dict(id=p.id, time=t, sway=round(dice.uniform(0, 6.2), 2), text=a if grown or p.age(today) < 16 else NOT_SMALL) for p, t, a in zip(people, times, about)]


def begin(village):
    """Settles who is running, and returns everybody who has to be there."""
    today = village.today()
    dice = random.Random(f"sports day {village.seed} {today.isoformat()}")
    here = [p for p in village.living() if 4 <= p.age(today) <= 75 and not (p.guest or p.visiting or p.you)]
    small = [p for p in here if p.age(today) < 16]
    big = [p for p in here if p.age(today) >= 18]
    dice.shuffle(small)
    dice.shuffle(big)
    if len(big) < RUNNERS * 2:
        return []
    short = max(0, RUNNERS - len(small))
    small, big = small + big[:short], big[short:]
    races = []
    for n, kind in enumerate(KINDS):
        chosen = big[:RUNNERS] if kind == "grown" else [small[(i + n * RUNNERS) % len(small)] for i in range(RUNNERS)]
        chosen = chosen[:]
        dice.shuffle(chosen)
        runners = _runners(dice, chosen, today, kind == "grown")
        order = [r["id"] for r in sorted(runners, key=lambda r: r["time"])]
        # Most races have somebody in them who is not playing fair, and as often as not it pays.
        cheat = "" if dice.random() < 0.25 else order[0] if dice.random() < 0.4 else dice.choice(order[1:])
        races.append(dict(kind=kind, runners=runners, order=order, cheat=cheat, called=None, excuse=dice.choice(EXCUSES[kind])))
    past = village.races["past"] if village.races else []
    village.races = dict(past=past, now=dict(day=village.minute // DAY, races=races))
    teachers = [p.id for p in here if p.job in ("teacher", "teacher2")]
    return list(dict.fromkeys([p.id for p in here if p.age(today) < 12] + [r["id"] for race in races for r in race["runners"]] + teachers))


def _winner(order, cheat):
    return next(i for i in order if i != cheat)


def call(village, n, first, cheat):
    """What you say happened. There are two marks: one for the tape, and one for the cheat."""
    if not is_open(village):
        raise ValueError("there is nobody running")
    races = current(village)["races"]
    if type(n) is not int or not 0 <= n < len(races) or races[n]["called"]:
        raise ValueError("that race is over, and people have shaken hands")
    if any(not race["called"] for race in races[:n]):
        raise ValueError("they are not ready for that one yet")
    race = races[n]
    if type(first) is not str or first not in race["order"]:
        raise ValueError("somebody has to have been first")
    if type(cheat) is not str or (cheat and cheat not in race["order"]):
        raise ValueError("that person was not even running")
    race["called"] = dict(first=first, cheat=cheat, marks=(first == race["order"][0]) + (cheat == race["cheat"]))
    people, name = village.people, NAMES[race["kind"]]
    given, real = _winner([first] + [i for i in race["order"] if i != first], cheat), _winner(race["order"], race["cheat"])
    race["called"]["won"] = given
    people[given].mood += 8
    if cheat and cheat != race["cheat"]:
        resident.noticed(village, people[cheat], -10, f"{{me}} said that {people[cheat].first} had cheated in {name}")
    elif given != real:
        resident.noticed(village, people[real], -6, f"{{me}} gave {name} to somebody else, when {people[real].first} had won it")
    else:
        resident.noticed(village, people[real], 6, f"{{me}} saw {people[real].first} win {name}")


def _told(village, race):
    """What really happened, once it is too late to matter."""
    people, first, cheat = village.people, race["order"][0], race["cheat"]
    text = f"{people[first].first} was over the line first, and {people[race['order'][1]].first} was second, by about a nose."
    if not cheat:
        return text + " Nobody cheated. It has been known."
    return f"{text} {people[cheat].first} {TRICKS[race['kind']]}. {race['excuse']}"


def result(village):
    """The end of the afternoon: what goes in the paper, and who it is about."""
    now = current(village)
    if not now:
        return None
    dice, people, said, marks, called = random.Random(f"cup {village.seed} {now['day']}"), village.people, [], 0, 0
    table = []
    for race in now["races"]:
        if race["called"]:
            won, marks, called = race["called"]["won"], marks + race["called"]["marks"], called + 1
        else:
            won = race["order"][0]          # whoever has the whistle never looks at anybody's feet
        table.append(dict(kind=race["kind"], id=won, name=people[won].name, truth=_told(village, race)))
    egg, sack, grown = (people[t["id"]] for t in table)
    said = f"{egg.name} won the egg and spoon race at school sports day, and " + ("won the sack race as well." if egg is sack else f"{sack.name} won the sack race.")
    said += f" The grown-ups’ race went to {grown.name}. " + dice.choice(PROUD).format(a=grown.first)
    today = village.today()
    village.races["past"] = (village.races["past"] + [dict(year=today.year, table=table, marks=marks, called=called)])[-12:]
    village.races["now"] = None
    return said, [grown, egg]


def crowd(village, race, dice):
    """One person who saw it, more or less, and one who was only ever looking at one of them."""
    running = race["order"]
    able = [p for p in village.living() if village.is_adult(p) and p.id not in running and not (p.guest or p.visiting or p.you)]
    dice.shuffle(able)
    fond = next(((p, i) for p in able for i in running if p.id in village.people[i].parents), None)
    if not fond and able:
        fond = (able[0], dice.choice(running))
    fair = next((p for p in able if not fond or p is not fond[0]), None)
    if not fair:
        return []
    pair = running[:2]
    dice.shuffle(pair)
    a, b = (village.people[i].first for i in pair)
    hint = "And somebody wasn’t playing fair, but I couldn’t tell you who." if race["cheat"] else "And it was all fair, as far as I could see."
    return [dict(id=fair.id, name=fair.name, text=f"It was {a} or {b}. I blinked. {hint}"),
            dict(id=fond[0].id, name=fond[0].name, text=f"It was {village.people[fond[1]].first}. It is always {village.people[fond[1]].first}. I have it all on my telephone, but it is mostly my thumb.")]


def page(village):
    now, past = current(village), list(reversed(village.races["past"])) if village.races else []
    if not now:
        return dict(on=False, past=past)
    people, races = village.people, []
    for n, race in enumerate(now["races"]):
        dice = random.Random(f"crowd {village.seed} {now['day']} {n}")
        races.append(dict(kind=race["kind"], name=NAMES[race["kind"]], early=EARLY, cheat=race["cheat"], called=race["called"], truth=_told(village, race) if race["called"] else "",
                          runners=[dict(r, name=people[r["id"]].name, first=people[r["id"]].first) for r in race["runners"]], crowd=crowd(village, race, dice)))
    return dict(on=True, open=is_open(village), races=races, past=past)
