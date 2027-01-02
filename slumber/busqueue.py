"""Who was in front?

There was a perfectly good queue for the number 12. Then it rained, and everybody squeezed into the shelter, and now the rain has stopped
and the bus is coming, and nobody is standing where they were. They've each got something to say about it. All of it is true, except
for what one of them says, because somebody is pushing in. Put them back in order, and the one who was telling fibs goes to the back.

Honest people don't push in. It would be a very short puzzle if they did, because they'd say so.

There's only ever one order that makes exactly one of them a fibber, and that's checked, by trying them all.
"""
import itertools
import random

from . import resident, words

DAY = 1440
BUSES, NEED = 3, 5                # how many buses there are in a day, and how many right first time for the star
SIZES = (4, 5, 6)                 # the queue gets longer as the day goes on
YOUNGEST, TRIES = 8, 300

# What somebody can say. {a} is one of the others, {b} is another, and {n} is a number of people.
SAYS = {
    "first": "I was first.",
    "last": "I was last, as usual.",
    "behind": "I was right behind {a}.",
    "infront": "I was right in front of {a}.",
    "after": "{a} was here before me.",
    "before": "I was here before {a}.",
    "next": "I was next to {a}.",
    "count": "There {n} in front of me.",
    "between": "I was between {a} and {b}, and nobody else was.",
    "others": "{a} was in front of {b}. I noticed that.",
    "ends": "I wasn’t at either end.",
}
FIBS = ("first", "infront", "before", "count", "behind", "next")       # what people say when they want to be nearer the front
# And what each sort of person says next, which is no help at all.
TAILS = {
    "chatty": "We had a lovely talk.", "nosy": "I had a look in everybody’s shopping.", "kind": "I don’t mind, though, if anybody’s in a hurry.", "grumpy": "I’ve been standing here since the old bus.",
    "shy": "It doesn’t matter.", "proud": "Ask anybody.", "dreamy": "There was a cloud like a teapot.", "tidy": "I’d marked the place with my foot.",
    "daring": "I’d have walked, but it’s only four miles.", "honest": "I’d tell you if I wasn’t sure.", "early": "I’ve been up since five.", "nightowl": "I’m not really awake yet.",
}
RIGHT = ["The bus opens its doors, and they get on in exactly the right order. Nobody says anything, which is the highest praise there is.", "They all get on, in order. The driver has never seen anything like it.", "They get on, one behind the other. Somebody very nearly says thank you."]
TO_THE_BACK = ["{a} goes to the back, and says that it was only a joke.", "{a} goes to the back, and looks at the timetable for a long time.", "{a} goes to the back, and says that the back is the best place to sit, as it happens."]
WRONG = {0: "Everybody agrees with that, and they shouldn’t, because one of them is fibbing.", 1: "“Me?” says {a}. “I never tell fibs.” That’s true. Everybody knows it."}
TOO_MANY = "If that’s right, then {n} of them are fibbing, and it was only one. {names} are looking at you."
STARRED = "The queue for the number 12 has been put back in the right order five times running, without anybody raising their voice. Upper Muttering has asked how it’s done."


def _book(village):
    return {**dict(number=0, day=-1, today=0, now=None, good=0), **(village.busqueue or {})}


def holds(said, where):
    """Is it true? `where` is how many people are in front of each of them."""
    who, kind, a, b = said
    me, last = where[who], len(where) - 1
    if kind == "count":
        return me == a
    if kind in ("first", "last", "ends"):
        return dict(first=me == 0, last=me == last, ends=0 < me < last)[kind]
    them = where[a]
    if kind in ("between", "others"):
        return abs(me - them) == abs(me - where[b]) == 1 if kind == "between" else them < where[b]
    return dict(behind=me == them + 1, infront=me == them - 1, after=me > them, before=me < them, next=abs(me - them) == 1)[kind]


def fitting(size, said, honest, seen=()):
    """Every order that would make exactly one of them a fibber, and not one of the honest ones."""
    found = []
    for where in itertools.permutations(range(size)):
        if all(where[a] < where[b] for a, b in seen):
            fibs = [line[0] for line in said if not holds(line, where)]
            if len(fibs) == 1 and fibs[0] not in honest:
                found.append(where)
    return found


def _line(dice, who, size, where, true, used):
    """Something for one of them to say, which is either true or it isn't. Nobody says what somebody else has already said."""
    others = [n for n in range(size) if n != who]
    for _ in range(200):
        kind = dice.choice(FIBS if not true else list(SAYS))
        a, b = dice.sample(others, 2)
        if kind == "count":
            a = where[who] if true else dice.randrange(1, max(2, where[who]))
        line = [who, kind, None if kind in ("first", "last", "ends") else a, b if kind in ("between", "others") else None]
        if holds(line, where) == true and (kind in ("behind", "before", "after", "next", "infront") or kind not in used) and (kind != "count" or 0 < a < size - 1):
            return line
    return [who, "before" if (where[who] < where[others[0]]) == true else "after", others[0], None]


def make(seed, number, size, honest):
    """An order, and what they all say about it. `seen` is what you remember for yourself, and usually it isn't wanted."""
    dice, best = random.Random(f"bus queue {seed} {number}"), None
    could = [n for n in range(size) if n not in honest]
    for _ in range(TRIES):
        where = dice.sample(range(size), size)
        fibber = dice.choice([n for n in could if where[n]] or could)        # there's no need to push in if you're first
        said, used = [], set()
        for who in range(size):
            line = _line(dice, who, size, where, who != fibber, used)
            used.add(line[1])
            said.append(line)
        ways = fitting(size, said, honest)
        if tuple(where) in ways and (best is None or len(ways) < best[0]):
            best = (len(ways), where, said, fibber)
            if len(ways) == 1:
                break
    _, where, said, fibber = best
    seen, pairs = [], [(a, b) for a in range(size) for b in range(size) if where[a] < where[b]]
    dice.shuffle(pairs)
    while len(fitting(size, said, honest, seen)) > 1:
        seen.append(list(pairs.pop()))
    return dict(where=where, said=said, fibber=fibber, seen=seen)


def _able(village):
    today = village.today()
    return [p for p in sorted(village.living(), key=lambda p: p.id) if not (p.you or p.guest or p.visiting) and p.home != "pub" and p.age(today) >= YOUNGEST]


def begin(village):
    book, day = _book(village), village.minute // DAY
    step = book["today"] if book["day"] == day else 0
    if book["now"] and not book["now"]["over"]:
        raise ValueError("there’s still a queue here, and the bus is coming")
    if step >= BUSES:
        raise ValueError("that was the last bus. There’ll be some more tomorrow")
    dice, people = random.Random(f"bus stop {village.seed} {book['number']}"), []
    able = _able(village)
    dice.shuffle(able)
    for p in able:
        if len(people) < SIZES[step] and p.first not in [q.first for q in people] and sum("honest" in q.traits for q in [*people, p]) <= 2:
            people.append(p)
    if len(people) < SIZES[step]:
        raise ValueError("there aren’t enough people here for a queue")
    honest = [n for n, p in enumerate(people) if "honest" in p.traits]
    puzzle = make(village.seed, book["number"], len(people), honest)
    tails = []
    for p in people:
        mine = [TAILS[t] for t in p.traits]
        tails.append(dice.choice([t for t in mine if t not in tails] or [""]))           # nobody likes an echo
    village.busqueue = dict(book, number=book["number"] + 1, day=day, today=step + 1, now=dict(
        puzzle, number=book["number"], people=[p.id for p in people], names=[[p.first, p.name] for p in people], honest=honest, tails=tails, tries=0, over=False, answer=[], doubt=[]))


def _going(village, number):
    book = _book(village)
    now = book["now"]
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("that bus has gone")
    return book, now


def board(village, number, order):
    """Let them on in this order, from the front."""
    book, now = _going(village, number)
    size = len(now["people"])
    if type(order) is not list or any(type(n) is not int for n in order) or sorted(order) != list(range(size)):
        raise ValueError("everybody has to be in the queue, and only once")
    where, first = [order.index(n) for n in range(size)], [name[0] for name in now["names"]]
    dice = random.Random(f"getting on {village.seed} {number}")
    if where == now["where"]:
        good = book["good"] + (now["tries"] == 0)
        village.busqueue = dict(book, good=good, now=dict(now, over=True, doubt=[], answer=[dice.choice(RIGHT), dice.choice(TO_THE_BACK).format(a=first[now["fibber"]])]))
        front = village.people.get(now["people"][order[0]])
        if front and front.alive:
            resident.noticed(village, front, 1, "{me} let me get on the bus first, because I was first")
        if good == NEED and not now["tries"]:
            village.tell(STARRED, "village", 3, [])
        return
    wrong = [line[0] for line in now["said"] if not holds(line, where)]
    if not wrong:
        says = WRONG[0]
    elif len(wrong) == 1 and wrong[0] in now["honest"]:
        says = WRONG[1].format(a=first[wrong[0]])
    elif len(wrong) == 1:
        a, b = next(pair for pair in now["seen"] if where[pair[0]] > where[pair[1]])
        says = f"You did see {first[a]} in front of {first[b]}, though."
    else:
        says = TOO_MANY.format(n=words.NUMBERS[len(wrong)], names=", ".join(first[n] for n in wrong[:-1]) + " and " + first[wrong[-1]])
    village.busqueue = dict(book, now=dict(now, tries=now["tries"] + 1, doubt=wrong, answer=[says]))


def give_up(village, number):
    book, now = _going(village, number)
    if not now["tries"]:
        raise ValueError("have one go at it first. The bus is only at the corner")
    village.busqueue = dict(book, now=dict(now, over=True, doubt=[], tries=now["tries"] + 1, answer=["The driver gets out and does it. It takes about nine seconds.", TO_THE_BACK[1].format(a=now["names"][now["fibber"]][0])]))


def tally(village):
    good = _book(village)["good"]
    return good, good >= NEED


def _sentence(line, names, tail):
    _, kind, a, b = line
    n = ("was one person" if a == 1 else f"were {words.NUMBERS[a]} people") if kind == "count" else ""
    return SAYS[kind].format(a="" if a is None or n else names[a][0], b="" if b is None else names[b][0], n=n) + (" " + tail if tail else "")


def page(village):
    book = _book(village)
    now = book["now"]
    good, star = tally(village)
    if now:
        size, names = len(now["people"]), now["names"]
        shown = dict(number=now["number"], over=now["over"], tries=now["tries"], answer=now["answer"], doubt=now["doubt"],
                     people=[dict(id=i, first=first, name=name, honest=n in now["honest"], says=_sentence(now["said"][n], names, now["tails"][n])) for n, (i, (first, name)) in enumerate(zip(now["people"], names))],
                     seen=[f"{names[a][0]} was in front of {names[b][0]}." for a, b in now["seen"]])
        if now["over"]:
            shown.update(order=sorted(range(size), key=now["where"].__getitem__), fibber=now["fibber"])
        now = shown
    return dict(now=now, left=BUSES - (book["today"] if book["day"] == village.minute // DAY else 0), good=good, star=star, need=NEED)
