"""
A kaleidoscope, made out of a cardboard tube, three bits of mirror, and whatever was in your pocket.

You choose what goes in it, and turn it round. The tumbling and the mirrors are all in
web/kaleidoscope.js. This knows what there is to put in, and who has had a look, and what they
thought they saw. No two people ever see the same thing.
"""
import random

from . import words

FEWEST, MOST, ENOUGH = 2, 6, 8
THINGS = {                                       # what it is, and what somebody says when it turns out to be theirs
    "red": ("Red glass, from the church window", "That’s out of the church window. I’ll say nothing, but the vicar can count."), "blue": ("Blue glass, from a poison bottle", "Is that the poison bottle? I wondered where the cork had gone."), "green": ("Green glass, off the beach", "That’s off the beach at Little Yawning. I trod on the other half."),
    "marble": ("A marble", "That’s my best marble. I had it in 1971."), "button": ("Buttons, off a cardigan", "I’ve been holding this cardigan shut since Tuesday, and there are the buttons."), "wrapper": ("A toffee paper", "Somebody’s had the last purple one, then."),
    "petal": ("Rose petals", "Those are off my roses. They look better in there."), "leaf": ("A leaf", "It’s a leaf. No, don’t tell me. It’s two leaves."), "feather": ("A feather", "There’s a pigeon going about with a draught."),
    "bead": ("Beads, off a broken necklace", "I told everybody that necklace was pearls."), "star": ("Stars, off a Christmas card", "Those are off my card. I spent two hours on that."), "clip": ("Paper clips", "That’s what was holding the parish accounts together."),
    "lemon": ("A sherbet lemon", "You do know that’ll melt?"), "stamp": ("A stamp, from somewhere hot", "That stamp’s worth fourpence. Fivepence, if you hadn’t put it in there."),
}
SEES = ["a cathedral, from underneath", "nine ducks having a meeting", "the carpet at the dentist’s", "a very symmetrical accident", "their own eyelashes", "Belgium", "the inside of an orange that’s been to university", "a snowflake, in fancy dress", "twelve of the same nun",
        "what the cat sees, probably", "a doily, with ambitions", "their grandmother’s curtains", "a spider who’s won the pools", "the wheel of a much better bicycle", "a flower that isn’t in the book", "a firework that nobody has to stand in a field for", "six people in big hats, passing a plate", "the ceiling of the pub, after a wedding"]
SAYS = ["{v} says that it’s {sees}.", "{v} could see {sees}, and wouldn’t give it back.", "{v} looked for a long time, and then said “{sees}”, very quietly.", "{v} turned it once, and saw {sees}. {v} turned it again, and was sorry that it had gone."]
WRONG = "{v} looked down the wrong end, and could see you."


def _book(village):
    return dict(dict(things=[], looked=[], said=[], made=0), **(village.kaleidoscope or {}))


def fill(village, things):
    if type(things) is not list or not all(type(t) is str and t in THINGS for t in things) or len(set(things)) != len(things):
        raise ValueError("that won’t go in")
    if not FEWEST <= len(things) <= MOST:
        raise ValueError(f"it wants at least {words.NUMBERS[FEWEST]} things in it, and there’s only room for {words.NUMBERS[MOST]}")
    book = _book(village)
    village.kaleidoscope = dict(book, things=[t for t in THINGS if t in things], made=book["made"] + 1)
    return ""


def show(village):
    """Let somebody else have a look. It's somebody who hasn't, if there's anybody left."""
    book = _book(village)
    if not book["things"]:
        raise ValueError("there isn’t anything in it")
    people = [p for p in village.living() if not p.you and not p.guest and not p.visiting and p.age(village.today()) >= 4]
    if not people:
        raise ValueError("there’s nobody about")
    number = book.get("shown", 0)
    dice = random.Random(f"kaleidoscope {village.seed} {number}")
    person = dice.choice([p for p in people if p.id not in book["looked"]] or people)
    new = person.id not in book["looked"]
    if number % 9 == 8:
        said = WRONG.format(v=person.first)
    elif number % 3 == 1:
        said = f"{person.first}: “{THINGS[dice.choice(book['things'])][1]}”"
    else:
        # They go round in an order, so that it's a long time before anybody says the same as somebody else.
        order = random.Random(f"kaleidoscope sees {village.seed} {number // len(SEES)}").sample(SEES, len(SEES))
        said = SAYS[number % len(SAYS)].format(v=person.first, sees=order[number % len(SEES)])
    if new:
        person.mood += 2
    book.update(shown=number + 1, looked=book["looked"] + [person.id] * new, said=([dict(id=person.id, said=said)] + book["said"])[:5])
    village.kaleidoscope = book
    if new and len(book["looked"]) == ENOUGH:
        village.tell("Somebody has made a kaleidoscope, and it’s been round half the village. The other half can’t work out why everybody has a ring round one eye.", "village", 3, [person])
    return said


def tally(village):
    book = _book(village)
    return book["made"], len(book["looked"]) >= ENOUGH


def page(village):
    book = _book(village)
    return dict(things=[[key, text] for key, (text, _) in THINGS.items()], inside=book["things"], fewest=FEWEST, most=MOST, enough=ENOUGH, looked=len(book["looked"]), said=[one["said"] for one in book["said"]], made=book["made"])
