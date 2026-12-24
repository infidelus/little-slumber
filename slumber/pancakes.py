"""
The Pancake Race, on Shrove Tuesday: once across the green, with a frying pan.

Five villagers run, and so may you. How fast each of them goes depends on their
age, on what they are like, and on how often they have to stop and pick it up.

The race uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
WARM = 9 * 60                  # you may practise from nine o'clock
RUNNERS = 5
SPILL = 1.6                    # seconds, to pick up a pancake and get the worst of the grass off


def _event(village):
    return next((e for e in village.events if e["key"] == "pancake"), None)


def is_today(village):
    return _event(village) is not None


def is_open(village):
    event = _event(village)
    return bool(event) and WARM <= village.minute % DAY < event["end"]


def current(village):
    """Today's race, with the runners chosen from those who have said that they are coming."""
    event, day = _event(village), village.minute // DAY
    if not event:
        return None
    if not village.pancakes or village.pancakes["day"] != day:
        village.pancakes = dict(day=day, runners=_runners(village, event), you=None, goes=0, told=False, record=(village.pancakes or {}).get("record"))
    return village.pancakes


def _runners(village, event):
    dice, today = random.Random(f"pancakes {village.seed} {village.minute // DAY}"), village.today()
    able = [p for p in village.living() if 8 <= p.age(today) <= 78 and not p.guest and not p.you]
    coming = [p for p in able if p.id in event.get("going", [])]
    chosen = dice.sample(coming, min(RUNNERS, len(coming)))
    rest = [p for p in able if p not in chosen]
    chosen += dice.sample(rest, min(RUNNERS - len(chosen), len(rest)))
    found = []
    for p in chosen:
        age = p.age(today)
        clean = 23.4 + dice.gauss(0, 1) + sum(words.PANCAKE_PACE[t] for t in p.traits if t in words.PANCAKE_PACE) + max(0, age - 55) * 0.13 + max(0, 13 - age) * 0.6
        drops = sum(dice.random() < (0.45 if {"daring", "dreamy"} & set(p.traits) else 0.2) for _ in range(2))
        found.append(dict(id=p.id, time=round(max(19.5, clean) + SPILL * drops, 1), drops=sorted(round(dice.uniform(0.15, 0.9), 2) for _ in range(drops))))
    return found


def _standing(village, race):
    """Everybody, fastest first: [(seconds, who)]. A tie goes to whoever lives here."""
    finished = [(r["time"], 0, r["id"]) for r in race["runners"] if village.people[r["id"]].alive]
    if race["you"] is not None:
        finished.append((race["you"], 1, "you"))
    return [(time, who) for time, _, who in sorted(finished)]


def _name(village, who):
    if who != "you":
        return village.people[who].name
    return village.people[village.you["id"]].name if village.you else "A visitor"


def run(village, seconds):
    if not is_open(village):
        raise ValueError("the pans have been put away")
    if type(seconds) not in (int, float) or not 12 <= seconds <= 600:      # this also turns away 'not a number'
        raise ValueError("nobody was holding the stopwatch")
    race = current(village)
    race["goes"] += 1
    seconds = round(seconds, 1)
    race["you"] = seconds if race["you"] is None else min(race["you"], seconds)
    beaten = sum(r["time"] <= seconds for r in race["runners"])
    return dict(place=beaten, time=seconds, best=race["you"], said=words.PANCAKE_PLACES[min(beaten, len(words.PANCAKE_PLACES) - 1)])


def result(village):
    """How it finished: (what the news says, the winner, whoever was second). The people are None if they were you."""
    race = current(village)
    order = _standing(village, race) if race else []
    if len(order) < 2:
        return "The Pancake Race was called off, as there was only one pancake.", None, None
    (time, first), (after, second) = order[:2]
    gap = round(after - time, 1)
    by = "a nose, and by a pancake" if gap < 0.5 else "the length of a cow" if gap < 1.5 else "so much that they had time to eat it"
    text = f"{_name(village, first)} won the Pancake Race in {time:.1f} seconds, by {by}. {_name(village, second)} has asked for a recount."
    old = race["record"]
    if old and time < old["time"]:
        text += f" It is the fastest since records began, in {village.names['village']}, on the back of an envelope."
    if not old or time < old["time"]:
        race["record"] = dict(time=time, name=_name(village, first), year=village.today().year)
    dropped = [r for r in race["runners"] if len(r["drops"]) == 2]
    if dropped:
        text += f" {_name(village, dropped[0]['id'])} dropped theirs twice, and ate it anyway."
    people = [None if who == "you" else village.people[who] for who in (first, second)]
    return text, people[0], people[1]


def page(village):
    race = current(village)
    if not race:
        return dict(on=False, record=(village.pancakes or {}).get("record"))
    event, people = _event(village), village.people
    said = {}
    for r in race["runners"]:      # nobody says what somebody else has just said, if it can be helped
        talk = [words.PANCAKE_TALK[t] for t in people[r["id"]].traits if t in words.PANCAKE_TALK]
        said[r["id"]] = next((t for t in talk if t not in said.values()), "")
    return dict(on=True, open=is_open(village), over=village.minute % DAY >= event["end"], record=race["record"], you=race["you"], spill=SPILL,
                runners=[dict(id=r["id"], name=people[r["id"]].name, time=r["time"], drops=r["drops"], text=said[r["id"]]) for r in race["runners"]],
                order=[dict(id=who, name="You" if who == "you" else people[who].name, time=time) for time, who in _standing(village, race)])
