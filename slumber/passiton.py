"""Pass it on.

A message was whispered along a row of people at the hall, and it came out at the other end as something else. Everybody here does the
same thing to a message every time, and you can tell what that'll be from what they're like. So if you know what went in, and what
came out, you can work out who must've been sitting where. You can try it out, and hear what each of them passes on.

A message is six things: who did it, what they did, how many, how big, what it was, and when. Nobody ever changes more than two.
"""
import itertools
import random

from . import resident

DAY = 1440
A_DAY, STAR, QUICK, YOUNGEST = 3, 5, 3, 7           # rows in a day, how many for the star, in how many goes, and who's old enough
ROWS = [(4, 1), (5, 2), (6, 4)]                      # how many people there are, and how many different orders are allowed to be right
DEEDS = ["rescued", "looked after", "borrowed", "lost", "sat on"]
SIZES = ["tiny", "small", "big", "enormous"]
TIMES = ["last Tuesday", "before breakfast", "in the middle of the night"]
SOUNDS = [("goat", "coat", "boat"), ("pear", "bear", "chair"), ("cake", "snake", "rake"), ("spoon", "balloon", "raccoon"), ("snail", "whale", "pail"), ("parrot", "carrot", "garret"), ("hen", "pen", "wren"), ("kettle", "petal", "medal"), ("bun", "nun", "sum"), ("duck", "truck", "book")]
NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
WHO, DEED, MANY, SIZE, THING, TIME = range(6)
DOES = {
    "chatty": "doubles however many there were", "nosy": "is sure that it was whoever just passed it on", "kind": "makes it sound a bit nicer than it was", "grumpy": "makes it sound a bit worse than it was",
    "shy": "says that it was a size smaller", "proud": "takes all the credit", "dreamy": "says something else that sounds like it", "tidy": "says that there was only one",
    "daring": "says that it was a size bigger", "honest": "checks, and undoes whatever the last person did to it", "early": "says that it was before breakfast", "nightowl": "says that it was in the middle of the night",
}
NEVER = [{"nosy", "proud"}, {"early", "nightowl"}, {"chatty", "tidy"}, {"shy", "daring"}, {"kind", "grumpy"}]      # nobody who'd be arguing with themselves
RIGHT = ["“That’s it!” says {a}, at the far end. “That’s what I heard!”", "Everybody claps, and {a} wants to do it again with a rude one.", "{a} says that it makes even less sense the second time."]
GIVEN_UP = ["They’ve gone back to where they were sitting, and it turns out to be obvious.", "{a} remembered, in the end, and has moved everybody along."]


def _traits(person):
    return sorted(person.traits, key=lambda t: (t != "honest", person.traits.index(t)))


def _pass_on(traits, me, last, heard, before):
    """What somebody says, having been told "heard" by "last". "before" is what "last" was told."""
    out = list(heard)
    for t in traits:
        if t == "honest" and before is not None:
            out = list(before)
        elif t == "chatty":
            out[MANY] *= 2
        elif t == "tidy":
            out[MANY] = 1
        elif t == "nosy" and last:
            out[WHO] = last
        elif t == "proud":
            out[WHO] = me
        elif t in ("kind", "grumpy"):
            out[DEED] = min(len(DEEDS) - 1, max(0, out[DEED] + (1 if t == "grumpy" else -1)))
        elif t in ("shy", "daring"):
            out[SIZE] = min(len(SIZES) - 1, max(0, out[SIZE] + (1 if t == "daring" else -1)))
        elif t == "dreamy":
            out[THING] = (out[THING] + 1) % 3
        elif t in ("early", "nightowl"):
            out[TIME] = TIMES.index("before breakfast") if t == "early" else TIMES.index("in the middle of the night")
    return out


def along(start, row, traits):
    """Everything that's said, from the message that went in to the one that came out."""
    said, last = [list(start)], ""
    for who in row:
        said.append(_pass_on(traits[who], who, last, said[-1], said[-2] if len(said) > 1 else None))
        last = who
    return said


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, quick=0), **(village.passiton or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(village.people.get(i) and village.people[i].alive and not village.people[i].left for i in now["row"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("there’s a row that you haven’t finished with")
    if _more(village, book) <= 0:
        raise ValueError("nobody’s got any breath left to whisper with")
    dice = random.Random(f"pass it on {village.seed} {book['number']}")
    able = [p.id for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.left or p.you or p.guest or p.visiting) and p.age(village.today()) >= YOUNGEST and set(p.traits) not in NEVER]
    many, enough = ROWS[min(len(ROWS) - 1, book["good"] // 2)]
    if len(able) < many:
        raise ValueError("there aren’t enough people to make a row")
    traits = {i: _traits(village.people[i]) for i in able}
    for go in range(400):                                                       # the later ones aren't as fussy, in case it's an awkward village
        row = dice.sample(able, many)
        message = ["", dice.randrange(1, 4), dice.randint(1, 3), dice.randrange(1, 3), 0, 0]
        target = along(message, row, traits)[-1]
        if sum(a != b for a, b in zip(message, target)) < 3:
            continue
        works = 0
        for order in itertools.permutations(row):
            works += along(message, order, traits)[-1] == target
            if works > enough + go // 60:
                break
        else:
            break
    begin = list(row)
    while along(message, begin, traits)[-1] == target:
        dice.shuffle(begin)
    village.passiton = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                            now=dict(day=day, number=book["number"], row=begin, right=row, traits={i: traits[i] for i in row}, sounds=dice.randrange(len(SOUNDS)), message=message, target=target, goes=0, over=False, won=False))


def _playing(village, number):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("that row’s gone home")
    return book, dict(now)


def whisper(village, number, row):
    """Sit them in this order, and try it."""
    book, now = _playing(village, number)
    if type(row) is not list or any(type(i) is not str for i in row) or sorted(row) != sorted(now["right"]):
        raise ValueError("somebody’s sitting on somebody")
    now.update(row=row, goes=now["goes"] + 1)
    if along(now["message"], row, now["traits"])[-1] == now["target"]:
        now.update(over=True, won=True)
        book["good"] += 1
        if now["goes"] <= QUICK:
            book["quick"] += 1
            if book["quick"] == STAR:
                me = resident.you(village) if village.you else None
                village.tell(f"{me.name if me else 'Somebody'} can tell where everybody was sitting from what came out at the end. People have started sitting somewhere else.", "village", 3, [me] if me else [])
    village.passiton = dict(book, now=now)


def give_up(village, number):
    book, now = _playing(village, number)
    now.update(row=now["right"], over=True)
    village.passiton = dict(book, now=now)


def tally(village):
    book = _book(village)
    return book["good"], book["quick"] >= STAR



def _pieces(village, message, sounds):
    who, deed, many, size, thing, time = message
    word = SOUNDS[sounds][thing]
    if many == 1:
        count = "an" if SIZES[size][0] in "aeiou" else "a"
    else:
        count = NUMBERS[many] if many < len(NUMBERS) else f"{many:,}"
    return [village.people[who].first if who else "Somebody", DEEDS[deed], count, SIZES[size], word if many == 1 else word + "s", TIMES[time]]


def page(village):
    book, shown, people = _book(village), None, village.people
    now = _now(village, book)
    if now:
        dice = random.Random(f"what they said {village.seed} {now['number']}")
        say = lambda message: _pieces(village, message, now["sounds"])
        row = [dict(id=i, name=people[i].name, first=people[i].first, traits=now["traits"][i], does=[DOES[t] for t in now["traits"][i]]) for i in now["row"]]
        said = [say(m) for m in along(now["message"], now["row"], now["traits"])] if now["goes"] or now["over"] else None
        shown = dict(number=now["number"], row=row, message=say(now["message"]), target=say(now["target"]), said=said, goes=now["goes"], over=now["over"], won=now["won"],
                     end=dice.choice(RIGHT if now["won"] else GIVEN_UP).format(a=people[now["row"][-1]].first) if now["over"] else "")
    good, star = tally(village)
    return dict(now=shown, more=_more(village, book), good=good, fast=book["quick"], star=star, need=STAR, quick=QUICK)
