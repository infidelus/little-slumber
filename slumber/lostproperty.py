"""
Lost property, and yesterday, all over again.

Everybody's comings and goings are written down as they happen (see Person.log). So there's a map
that you can wind back, to see where everybody was yesterday, at any time of the day.

And there's a box under the counter in the shop. Three things get handed in every day. Nobody knows
whose they are, but people do know where they saw them. There's only ever one person who was in all of
those places, and you can find out who by looking.

Whatever is written on the labels is true, and it's worked out from the same list of who was where
that the map is drawn from, so the two can't disagree.
"""
import random

from . import resident

DAY = 1440
ENOUGH, KEEPS = 8, 60                    # how many to give back at the first go for a gold star, and how many are remembered
# What gets handed in, and what they say when it's given back. New ones go at the end.
THINGS = {
    "umbrella": ("an umbrella", "“It’s not mine,” said {first}, “but it’s the one that I’ve got.”"),
    "glove": ("one glove", "{first} has the other one, and has been wearing it, so as not to waste it."),
    "spectacles": ("a pair of spectacles", "{first} had thought that it was misty."),
    "teeth": ("some teeth", "{first} would like it to be known that they’re a spare set."),
    "trombone": ("a trombone", "“You didn’t ask anybody next door, did you?” said {first}."),
    "wellington": ("a left wellington", "{first} had been wondering about the wet sock."),
    "book": ("a library book, nine years late", "{first} went white, and has hidden it again."),
    "flask": ("a flask of soup", "It’s still warm. {first} doesn’t want to talk about how."),
    "casserole": ("a casserole dish", "“That’s my good dish,” said {first}. “It’s been round every house in this village.”"),
    "knitting": ("some knitting", "“Don’t say what it is,” said {first}. “It’s for you.”"),
    "marrow": ("a marrow in a bonnet", "{first} says that there’s a perfectly good reason, and didn’t give it."),
    "clock": ("an alarm clock", "It went off in the shop at six, eight and nine. {first} was late for everything."),
    "duck": ("a wooden duck on wheels", "{first} took it by the string, and they left together."),
    "hat": ("a hat with a pheasant feather in it", "{first} says that it isn’t the hat that matters, it’s the feather."),
    "key": ("a key on a very large cork", "“I haven’t got a boat,” said {first}, “but I’ve got the key.”"),
}
IN = {"green": "on the green", "pond": "by the duck pond", "allotments": "on the allotments", "bridge": "on the bridge", "church": "in the church", "pub": "in the pub", "shop": "in the shop", "bakery": "in the bakery",
      "school": "at the school", "hall": "in the village hall", "surgery": "at the surgery", "churchyard": "in the churchyard"}
PARTS = {"in the morning": (300, 720), "in the afternoon": (720, 1020), "in the evening": (1020, 1440)}


def _where(village, place):
    p = village.map.places[place]
    return IN.get(p["kind"]) or ("in " if p["kind"] in ("field", "wood") else "at ") + p["name"]


def yesterday(village):
    """Where everybody was: {who: [[place, from, until], …]}, in minutes since midnight. Between two of them they were walking."""
    start = (village.minute // DAY - 1) * DAY
    days = {}
    if start < 0:
        return days
    for p in sorted(village.living(), key=lambda p: int(p.id[1:])):
        if p.dog:
            continue
        before = [place for t, place in p.log if t <= start and place in village.map.places]
        stops = [[before[-1], 0]] if before else []
        for t, place in p.log:
            if start < t < start + DAY and place in village.map.places:
                if stops and stops[-1][0] == place:
                    continue
                stops.append([place, t - start])
        spans = []
        for (place, since), after in zip(stops, stops[1:] + [None]):
            until = DAY
            if after:
                a, b = village.map.places[place]["door"], village.map.places[after[0]]["door"]
                until = max(since + (after[1] - since) // 2, after[1] - (abs(a[0] - b[0]) + abs(a[1] - b[1])) // 2 - 1)
            spans.append([place, since, until])
        if spans:
            days[p.id] = spans
    return days


# -- what it says on the label -----------------------------------------------------
def holds(fact, spans):
    """Whether something on a label is true of somebody's day."""
    kind = fact[0]
    if kind == "at":
        return any(place == fact[1] and since <= fact[2] < until for place, since, until in spans)
    if kind == "in":
        first, last = PARTS[fact[2]]
        return any(place == fact[1] and since < last and until > first for place, since, until in spans)
    if kind == "never":
        return all(place != fact[1] for place, _, _ in spans)
    order = [place for place, _, _ in spans]
    return fact[1] in order and fact[2] in order and order.index(fact[1]) < order.index(fact[2])     # went to one before the other


def says(village, fact):
    kind, where = fact[0], _where(village, fact[1])
    if kind == "at":
        return f"It was {where} at {village.clock(fact[2])}."
    if kind == "in":
        return f"It was {where} at some time {fact[2]}."
    if kind == "never":
        return f"It was never {where} at all."
    return f"It had been {where} before it was ever {_where(village, fact[2])}."


def _facts(person, spans, days, hard, dice):
    """Everything that could go on a label about somebody's day. Nothing gives their own cottage away."""
    out = [(place, since, until) for place, since, until in spans if place != person.home]
    been = sorted({place for place, _, _ in out})
    found = []
    if hard < 2:
        for place, since, until in out:
            times = range(max(360, since + 5) // 5 * 5 + 5, min(1380, until - 5), 5)
            if times:
                found.append(["at", place, dice.choice(times)])
    if hard:
        found += [["in", place, part] for place in been for part in PARTS if holds(["in", place, part], spans)]
        busy = sorted({place for one in days.values() for place, _, _ in one if not place.startswith("home")} - set(been))
        found += [["never", place] for place in busy]
        order = [place for i, (place, _, _) in enumerate(out) if place not in [q for q, _, _ in out[:i]]]
        found += [["before", a, b] for a, b in zip(order, order[1:])]
    return found


def _label(village, days, person, hard, dice):
    """Three or four things about it that are only true of one person in the village, or nothing if there aren't any."""
    could, label = list(days), []
    facts = _facts(person, days[person.id], days, hard, dice)
    dice.shuffle(facts)
    while len(could) > 1 and facts and len(label) < 5:
        # Each line should get rid of about two thirds of them, so that no line gives it all away.
        def left(fact):
            return sum(holds(fact, days[who]) for who in could)
        fact = min(facts, key=lambda f: (abs(left(f) - max(1, len(could) // 3)), f[0] in [one[0] for one in label]))
        facts.remove(fact)
        if left(fact) == len(could):
            continue
        label.append(fact)
        could = [who for who in could if holds(fact, days[who])]
    if len(could) > 1:
        return None
    for fact in list(label):                              # leave out anything that turned out not to be needed
        rest = [one for one in label if one is not fact]
        if len(rest) > 1 and sum(all(holds(one, days[who]) for one in rest) for who in days) == 1:
            label = rest
    return sorted(label, key=lambda f: (["at", "in", "before", "never"].index(f[0]), f[2] if f[0] == "at" else 0)) if len(label) > 1 else None


def _handed_in(village, days):
    day = village.minute // DAY
    dice = random.Random(f"lost {village.seed} {day}")
    people = [village.people[who] for who in days if not (village.people[who].you or village.people[who].guest or village.people[who].visiting)]
    dice.shuffle(people)
    had = [one["thing"] for one in _book(village)["shelf"][-9:]]
    things = dice.sample([key for key in THINGS if key not in had], 3)
    box = []
    for hard, thing in enumerate(things):
        for person in people:
            label = person.id not in [one["who"] for one in box] and _label(village, days, person, hard, dice)
            if label:
                box.append(dict(thing=thing, who=person.id, label=label, tried=[], done=False))
                break
    return box


# -- the box ------------------------------------------------------------------------
def _book(village):
    return dict(dict(day=None, box=[], back=0, first=0, shelf=[]), **(village.lostproperty or {}))


def _today(village):
    book = _book(village)
    return book["box"] if book["day"] == village.minute // DAY else []


def look(village):
    """Get the box out."""
    if _today(village):
        return
    days = yesterday(village)
    box = _handed_in(village, days) if len(days) > 5 else []
    if not box:
        raise ValueError("there’s nothing in the box today")
    village.lostproperty = dict(_book(village), day=village.minute // DAY, box=box)


def give(village, day, which, who):
    """Take it round to somebody, and see whether it's theirs. Says whether it was, and what they said."""
    if type(day) is not int or day != village.minute // DAY or not _today(village):
        raise ValueError("that was yesterday’s box, and they’ve all been in for their things")
    book = _book(village)
    if type(which) is not int or not 0 <= which < len(book["box"]):
        raise ValueError("there’s nothing like that in the box")
    if type(who) is not str or who not in yesterday(village):
        raise ValueError("there’s nobody here called that")
    one, person = book["box"][which], village.people[who]
    if one["done"]:
        raise ValueError("they’ve got it back already")
    if who in one["tried"]:
        raise ValueError(f"{person.first} has told you once that it isn’t")
    called = THINGS[one["thing"]][0]
    right = who == one["who"]
    box = list(book["box"])
    box[which] = dict(one, done=right, tried=one["tried"] + ([] if right else [who]))
    book["box"] = box
    if not right:
        village.lostproperty = book
        wrong = next(fact for fact in one["label"] if not holds(fact, yesterday(village)[who]))
        return False, f"It isn’t {person.first}’s. One of the things on the label can’t be right for {person.first}: “{says(village, wrong)}”"
    was = book["first"]
    book["back"] += 1
    book["first"] += not one["tried"]
    book["shelf"] = (book["shelf"] + [dict(thing=one["thing"], who=who, name=person.name, t=village.minute)])[-KEEPS:]
    village.lostproperty = book
    if village.you and not person.you:
        resident.noticed(village, person, 4, "{me} brought back something that they had lost")
    if was < ENOUGH <= book["first"]:
        village.tell("Nothing stays in the lost property box for more than a morning now. Two people have lost things on purpose, to see.", "village", 4, [])
    elif all(item["done"] for item in box):
        village.tell(f"The lost property box is empty. {person.name} has got {called} back, and would rather that nobody had seen it.", "village", 2, [person])
    return True, THINGS[one["thing"]][1].format(first=person.first)


def tally(village):
    book = _book(village)
    return book["back"], book["first"] >= ENOUGH


def page(village):
    book, days = _book(village), yesterday(village)
    keeper = next((p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if p.job == "shopkeeper"), None)
    box = [dict(thing=one["thing"], called=THINGS[one["thing"]][0], label=[says(village, fact) for fact in one["label"]], done=one["done"],
                tried=[dict(id=who, name=village.people[who].name) for who in one["tried"]],
                who=dict(id=one["who"], name=village.people[one["who"]].name) if one["done"] else None) for one in _today(village)]
    places = {key: [_where(village, key), p["name"], p["kind"] == "home", *p["door"]] for key, p in village.map.places.items()}
    return dict(day=village.minute // DAY, on=f"{village.date_of(village.minute - DAY):%A}" if days else "", box=box, places=places, keeper=keeper and dict(id=keeper.id, name=keeper.name),
                people=[dict(id=who, name=village.people[who].name, first=village.people[who].first, home=village.people[who].home, day=spans) for who, spans in days.items()],
                first=book["first"], enough=ENOUGH, back=[dict(id=one["who"], name=one["name"], thing=one["thing"], called=THINGS[one["thing"]][0]) for one in book["shelf"][::-1]])
