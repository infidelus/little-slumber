"""
The Easter egg hunt.

Twelve painted eggs are hidden about the village before anybody is up on Easter
Sunday, each with a clue. The children start at two o'clock and are quick, but
they only find the easy ones. The rest stay where they are for the week.

The eggs use dice of their own, so that nothing else depends on them.
"""
import random

from . import words
from .mapmaker import HEIGHT, WIDTH

DAY = 1440
HIDDEN, STARTS, ENDS = 7 * 60, 14 * 60, 15 * 60 + 30
MANY, LEFT, STYLES = 12, 4, 12        # how many eggs, how many the children never find, and how many designs
LASTS = 7                             # days before somebody treads on the last of them
HARD = ("wood", "scarecrow", "shed", "bridge", "farm", "home")


def _dice(village, *what):
    return random.Random(f"eggs {village.seed} {what}")


def _spots(village, dice, hider):
    """Everywhere that an egg might be, in squares of the map: [(what sort of place, x, y, whose cottage)]."""
    places = village.map.places
    found = []
    for key, p in places.items():
        if p["kind"] in ("church", "pub", "shop", "bakery", "school", "hall", "surgery", "farm"):
            found.append((key, p["x"] + p["w"] + 0.25, p["y"] + p["h"] - 0.15, ""))
    green, yard, pond, bridge = places["green"], places["churchyard"], places["pond"], places["bridge"]
    found += [("bench", green["x"] + 1.0, green["y"] + 1.15, ""), ("churchyard", yard["x"] + 0.35, yard["y"] + 1.9, ""),
              ("pond", pond["x"] + 0.4, pond["y"] + 0.75, ""), ("bridge", bridge["x"] - 2.7, bridge["y"] + 1.4, ""),
              ("shed", 44.7, 33.1, ""), ("scarecrow", 70.1, 36.2, "")]
    trees = [(x, y) for y in range(2, HEIGHT - 3) for x in range(2, WIDTH - 2)
             if [village.map.get(x, y + n) for n in range(3)] == ["T", ".", "."]]
    if trees:
        x, y = dice.choice(trees)
        found.append(("wood", x + 0.85, y + 1.2, ""))
    homes = sorted({p.home for p in village.living() if p.home in places and p.home != hider.home})
    for key in dice.sample(homes, min(3, len(homes))):
        p = places[key]
        owner = next(q for q in village.living() if q.home == key)
        found.append(("home", p["x"] + p["w"] + 0.25, p["y"] + p["h"] - 0.15, owner.id))
    return found


def _hide(village, day):
    dice = _dice(village, "hidden", day)
    people = [p for p in village.living() if p.age(village.today()) >= 4 and not p.guest and not p.you]
    hider = next((p for p in people if p.job == "vicar"), people[0])
    spots = _spots(village, dice, hider)
    homes = [s for s in spots if s[0] == "home"]
    others = [s for s in spots if s[0] != "home"]
    chosen = homes + dice.sample(others, min(len(others), MANY - len(homes)))
    dice.shuffle(chosen)
    painters = dice.sample(people, min(len(people), len(chosen)))
    painters += [dice.choice(people) for _ in range(len(chosen) - len(painters))]
    styles, notes = dice.sample(range(STYLES), len(chosen)), dice.sample(words.EGG_NOTES, len(chosen))
    return dict(day=day, by=hider.id, done=False,
                eggs=[dict(spot=spot, x=round(x, 2), y=round(y, 2), whose=whose, style=style, painter=painter.id, note=note, found="")
                      for (spot, x, y, whose), style, painter, note in zip(chosen, styles, painters, notes)])


def is_today(village):
    return any(e["key"] == "eggs" for e in village.events)


def current(village):
    """This Easter's eggs, from the moment that they are hidden until a week later."""
    day, hunt = village.minute // DAY, village.eggs
    if is_today(village) and village.minute % DAY >= HIDDEN and not (hunt and hunt["day"] == day):
        hunt = village.eggs = _hide(village, day)
    return hunt if hunt and 0 <= day - hunt["day"] < LASTS else None


def left(hunt):
    return [egg for egg in hunt["eggs"] if not egg["found"]]


def watch(village):
    """Called every ten minutes. Between two o'clock and half past three the children are at it."""
    now = village.minute % DAY
    if not is_today(village) or not STARTS < now <= ENDS - 10:
        return
    still = left(current(village))
    hunters = [p for p in village.living() if p.place == "green" and p.activity != "in town, on the bus" and not p.you and p.age(village.today()) >= 3]
    if len(still) <= LEFT or not hunters:
        return
    dice = _dice(village, "found", village.minute)
    still.sort(key=lambda egg: egg["spot"] in HARD)
    young = [p for p in hunters if p.age(village.today()) < 16]
    finder = dice.choice(young if young and dice.random() < 0.8 else hunters)
    still[0]["found"] = finder.id
    finder.mood = min(100, finder.mood + 4)


def result(village):
    """What the news says when the time is up."""
    hunt = current(village)
    if not hunt:
        return "The egg hunt was called off, as nobody could remember hiding any eggs."
    tally = {}
    for egg in hunt["eggs"]:
        if egg["found"]:
            tally[egg["found"]] = tally.get(egg["found"], 0) + 1
    missing = len(left(hunt))
    rest = f" {words.NUMBERS[missing].capitalize()} {'egg is' if missing == 1 else 'eggs are'} still unaccounted for." if missing else ""
    if not tally:
        return "Nobody found a single egg at the egg hunt, and the vicar cannot remember where they are." + rest
    best = max(tally, key=lambda who: (tally[who], who == "you"))
    if best == "you":
        name = village.people[village.you["id"]].name if village.you else "A grown visitor"
        return f"{name} won the egg hunt, with {words.NUMBERS[tally[best]]}, against children." + rest
    winner = village.people[best]
    if winner.age(village.today()) >= 16:
        return f"{winner.name}, who is rather old for it, won the egg hunt with {words.NUMBERS[tally[best]]}." + rest
    return f"{winner.name} won the egg hunt with {words.NUMBERS[tally[best]]}." + rest


def find(village, number):
    hunt = current(village)
    if not hunt or type(number) is not int or not 0 <= number < len(hunt["eggs"]):
        raise ValueError("there is no egg there")
    egg = hunt["eggs"][number]
    if egg["found"]:
        raise ValueError("somebody has already had that one")
    egg["found"] = "you"
    missing = len(left(hunt))
    if not missing and not hunt["done"]:
        hunt["done"] = True
        mine = sum(e["found"] == "you" for e in hunt["eggs"])
        name = village.people[village.you["id"]].name if village.you else "A visitor"
        village.tell(f"{name} has found the last of the Easter eggs. " + ("Every one of them, in fact. The children have been given biscuits." if mine == len(hunt["eggs"])
                     else "It is the first year that nobody has had to tread on one."), "eggs", 6)
    return dict(note=_note(village, egg), left=missing)


def _note(village, egg):
    painter = village.people[egg["painter"]]
    return egg["note"].format(first=painter.first, name=painter.name)


def on_the_map(village):
    hunt = current(village)
    return [[i, egg["x"], egg["y"], egg["style"]] for i, egg in enumerate(hunt["eggs"]) if not egg["found"]] if hunt else []


def page(village):
    hunt = current(village)
    if not hunt:
        return dict(on=False, soon=is_today(village))
    people = village.people
    named = lambda who: dict(id=who, name=people[who].name) if who in people else None
    eggs, cottages = [], [egg["whose"] for egg in hunt["eggs"] if egg["whose"]]
    for i, egg in enumerate(hunt["eggs"]):
        if egg["found"]:
            eggs.append(dict(n=i, style=egg["style"], note=_note(village, egg), found="you" if egg["found"] == "you" else named(egg["found"])))
        else:
            eggs.append(dict(n=i, clue=words.EGG_HOMES[cottages.index(egg["whose"])].format(name=people[egg["whose"]].name) if egg["whose"] else words.EGG_CLUES[egg["spot"]]))
    return dict(on=True, by=named(hunt["by"]), today=is_today(village), eggs=eggs, left=len(left(hunt)),
                before=is_today(village) and village.minute % DAY < STARTS)
