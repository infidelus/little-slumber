"""A label, tied to a cat.

You write a question on it, and off the cat goes. Whoever gives it a dinner writes an answer, and so does anybody who meets
it out of doors and has got a pencil. People say what they believe: somebody who has given it a name will tell you that it's theirs.
Anybody who has only met it in passing says where it has been, and that's always true.

If two households both say that they own it then you can show everybody the label. Or you can say nothing. It's up to you.
"""
import random

DAY = 1440
FULL = 8                             # answers, and then there's no more room
PASSING = 4                          # the most that are from people who only met it. The rest of the room is for whoever feeds it
CLOSE = 3                            # squares
QUESTIONS = {"owner": "Is this your cat?", "dinner": "This cat has HAD its dinner", "name": "What do you call this cat?"}
# Whoever has just fed it: the ones it really lives with, the ones who think that it does, and anybody else.
FED = {
    "owner": {"home": ["Yes. Why, what has it done?", "Yes, it’s ours. That’s {name}.", "Of course it’s mine. I’ve got the scratches.", "Yes, and you’ve got lovely handwriting."],
              "alias": ["Yes! This is {alias}. We got it from the garden.", "Yes. {alias} has lived here for ages. It’s out a lot.", "Of course. {alias} is one of the family.", "Yes. {alias} has got a cushion, and everything."],
              "none": ["No, but it was very convincing.", "Not yet.", "No. It walked in as if it paid the rent.", "It seems to think so."]},
    "dinner": {"home": ["It told me that it hadn’t.", "Not from me, it hadn’t. It has now.", "Who from?", "That was dinner. This is supper."],
               "alias": ["I know. I gave it to {alias} myself.", "{alias} says that isn’t true.", "This is {alias}, and {alias} only eats here. Ask anybody.", "Then why was {alias} crying?"],
               "none": ["Too late. It was only {dish}.", "You haven’t seen the way that it looks at you.", "I read this after the {plain}. Sorry.", "It hid the label until it had finished."]},
    "name": {"home": ["{name}. It says so on the bowl.", "{name}, but it won’t come if you shout it.", "{name}. My mother chose it."],
             "alias": ["{alias}! It looks like a {alias}, doesn’t it?", "{alias}. It answers to it, if you’ve got a tin.", "{alias}, after an uncle."],
             "none": ["We haven’t been introduced.", "“Shoo”, mostly.", "I call it “Oh, it’s you”."]}}
MET = {"fed": ["I don’t know, but it had {dish} at {place} on {day}.", "It came out of {place} on {day}, licking its lips.", "Ask at {place}. They gave it {dish}."],
       "not": ["I don’t know. It got into my bag, and got out again.", "No idea. It sat on my foot for ten minutes.", "Sorry, no. It’s heavier than it looks.", "I only stopped to tie my shoelace, and it stole the lace."]}
EXTRA = {"grumpy": "And it’s been in my flower bed.", "nosy": "Who wants to know?", "shy": "Sorry about my writing.", "proud": "We had one that was much bigger.", "kind": "It’s a lovely cat, whoever’s it is.", "tidy": "P.S. You’ve spelt nothing wrong. Well done.",
         "daring": "It let me stroke its tummy. Once.", "nightowl": "I see it at two in the morning. We nod.", "chatty": "I’d write more, but I’ve run out of", "honest": "I had some of the dinner myself."}


def _dice(village, cat, who):
    return random.Random(f"label {village.seed} {cat['name']} {cat['label']['t']} {who}")


def _day(village, minute):
    return f"{village.date_of(minute):%A}"


def _pick(cat, lines, dice):
    """Something that isn't on there already, if there is anything."""
    said = [text for _, _, text in cat["label"]["said"]]
    return dice.choice([line for line in lines if not any(text.startswith(line) for text in said)] or lines)


def _write(village, cat, person, line, dice):
    if person.traits and dice.random() < .35:
        line += " " + EXTRA.get(dice.choice(list(person.traits)), "")
    cat["label"]["said"].append([village.minute, person.id, line.strip()])


def _may(cat, person):
    label = cat.get("label")
    return label and len(label["said"]) < FULL and not (person.you or person.guest) and all(who != person.id for _, who, _ in label["said"])


def fed(village, cat, place, cook, dish):
    """Somebody has given it something to eat, and has seen the label. There's only one answer from each house."""
    if not _may(cat, cook) or any(village.people[who].home == place for _, who, _ in cat["label"]["said"] if who in village.people):
        return
    dice, how = _dice(village, cat, cook.id), "home" if place == cat["home"] else "alias" if place in cat["aliases"] else "none"
    alias = cat["aliases"].get(place, "")
    plain = dish.split(",")[0].split(" ", 1)[-1] if dish.split(" ")[0] in ("a", "the", "some", "half") else "dinner"
    lines = [line.format(name=cat["name"], alias=alias, dish=dish, plain=plain if "what" not in plain else "dinner") for line in FED[cat["label"]["asks"]][how]]
    _write(village, cat, cook, _pick(cat, lines, dice), dice)


def met(village):
    """Every twenty minutes. Anybody who's near enough to it, out of doors, might have a pencil."""
    for cat in village.cats:
        if not cat.get("label") or cat["label"].get("met", 0) >= PASSING or village.is_dark():
            continue
        near = [p for p in village.living() if _may(cat, p) and p.activity != "asleep" and p.age(village.today()) >= 8 and p.place != p.home and abs(p.x - cat["x"]) + abs(p.y - cat["y"]) <= CLOSE
                and (not p.place or village.map.places[p.place]["outdoors"])]
        if not near:
            continue
        person = min(near, key=lambda p: (abs(p.x - cat["x"]) + abs(p.y - cat["y"]), p.id))
        dice = random.Random(f"pencil {village.seed} {cat['name']} {village.minute}")
        if dice.random() > .25:
            continue
        seen = [r for r in cat["round"] if village.minute - r[0] < 6 * DAY and r[1] != person.home and r[0] not in cat["label"].get("told", [])]
        if seen:
            when, place, _, dish = dice.choice(seen)
            line = dice.choice(MET["fed"]).format(dish=dish, place=village.place_name(place), day=_day(village, when))
            cat["label"]["told"] = [*cat["label"].get("told", []), when]
        else:
            line = _pick(cat, MET["not"], dice)
        cat["label"]["met"] = cat["label"].get("met", 0) + 1
        _write(village, cat, person, line, dice)


def _cat(village, number):
    if type(number) is not int or not 0 <= number < len(village.cats):
        raise ValueError("there’s no such cat")
    return village.cats[number]


def tie(village, number, asks):
    cat = _cat(village, number)
    if type(asks) is not str or asks not in QUESTIONS:
        raise ValueError("choose what it’s going to say")
    cat["label"] = dict(t=village.minute, asks=asks, said=[], read=0)
    return f"{cat['name']} looks at the label, and then at you, and goes off with it."


def take_off(village, number):
    cat = _cat(village, number)
    if not cat.get("label"):
        raise ValueError("it hasn’t got a label on")
    cat["label"] = None
    return "You’ve taken it off. There’s a bit of fur stuck to it."


def read(village, number):
    """You've had a look at it, so there isn't anything new."""
    cat = _cat(village, number)
    if cat.get("label"):
        cat["label"]["read"] = len(cat["label"]["said"])


def _claims(village, cat):
    """The houses that have said on the label that it's theirs."""
    homes = {village.people[who].home for _, who, _ in (cat.get("label") or {}).get("said", []) if who in village.people}
    return [home for home in [cat["home"], *cat.get("aliases", {})] if home in homes]


def can_show(village, cat):
    return not cat.get("known") and len(_claims(village, cat)) >= 2


def show(village, number):
    from . import cats
    cat = _cat(village, number)
    if not can_show(village, cat):
        raise ValueError("there’s nothing on it that would surprise anybody")
    dice, people = _dice(village, cat, "shown"), []
    for home in [cat["home"], *cat["aliases"]]:
        there = [p for p in village.living() if p.home == home and village.is_adult(p) and not p.guest]
        if not there:
            raise ValueError("one of them has gone away. Try again tomorrow")
        people.append(dice.choice(there))
    cats.found_out(village, cat, people)
    return "You pinned it up in the shop, and it took about four minutes."


def news(village):
    """The first cat with something on its label that you haven't read."""
    return next((cat for cat in village.cats if cat.get("label") and len(cat["label"]["said"]) > cat["label"]["read"]), None)


def page(village, cat):
    label = cat.get("label")
    if not label:
        return None
    return dict(asks=QUESTIONS[label["asks"]], full=len(label["said"]) >= FULL, show=can_show(village, cat), new=len(label["said"]) - label["read"],
                said=[dict(who=dict(id=who, name=village.people[who].name), when=f"{_day(village, t)}, {village.clock(t)}", text=text) for t, who, text in label["said"] if who in village.people])
