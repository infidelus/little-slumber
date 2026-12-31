"""Footprints. There's a patch of mud by the gate, and everybody goes through it.

Three of them have crossed it since last night, or four when you've got the hang of it. You have to say who they were, and in
what order. The order's there to be seen, because every one of them has trodden on all of the others somewhere: whoever's
on top came later. What the prints look like is in web/footprints.js.
"""
import math
import random

from . import resident, wildlife

DAY = 1440
A_DAY, STAR, GOES, HARDER = 2, 6, 3, 3
WIDE, TALL, EDGE, APART = 744, 600, 64, 118

# What it's called, how far it goes between one print and the next, how to tell, and what it was doing.
KINDS = {
    "fox": ("a fox", 84, "Four toes and four claws, and all of it narrow. It walks in a very straight line.", "The fox was on its way to look at the bins."),
    "badger": ("a badger", 88, "Five toes in a row, and claws that you could rake a lawn with.", "The badger came through like a wardrobe on castors."),
    "cat": ("a cat", 76, "Four round toes, and no claws. It’s put them away.", "The cat didn’t enjoy it, and has told somebody."),
    "rabbit": ("a rabbit", 118, "Two long ones side by side, and two small ones behind, one after the other.", "The rabbit had been to the allotments, and wasn’t sorry."),
    "squirrel": ("a squirrel", 112, "Four little hands, two and two, with the fingers spread out.", "The squirrel was looking for something that it had buried, and it wasn’t here."),
    "deer": ("a roe deer", 92, "Two halves, like a coffee bean, and pointed at the front.", "The deer had remembered an appointment."),
    "sheep": ("a sheep", 84, "Two halves, but round at the front, and wide apart.", "The sheep had got out. The sheep has since gone back in, by itself, and hopes that nobody will mention it."),
    "hedgehog": ("a hedgehog", 66, "Like a very small hand, with five fingers going everywhere.", "The hedgehog was after slugs, and wasn’t in a hurry."),
    "heron": ("a heron", 100, "Three long thin toes in front, and a long one behind.", "The heron stood here for an hour, and then took nine steps."),
    "duck": ("a duck", 66, "Three toes, with the gaps filled in. It turns them inwards.", "The duck thought that it was a pond, and it was very nearly right."),
    "dog": ("a dog", 86, "Four fat toes and four claws, and it goes all over the place.", "The dog went through the middle on purpose."),
    "boots": ("somebody in wellingtons", 104, "A sole, a heel, and somebody’s foot in it.", "{who} went through in wellingtons, saw the mud, and went back for another go."),
}
FOUND = {"fox": "fox", "badger": "badger", "rabbit": "rabbit", "squirrel": "squirrel", "deer": "deer", "hedgehog": "hedgehog", "heron": "heron"}       # the ones that are in the nature notebook


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, met=[]), **(village.footprints or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def about(village):
    """Who might have been through, at this time of the year."""
    return [k for k in KINDS if k not in FOUND or village.today().month in wildlife.CREATURES[FOUND[k]][1]]


def _cross(a, b):
    """Where two lines cross, if they do. A line's a point and an angle."""
    (ax, ay, at), (bx, by, bt) = a, b
    under = math.sin(bt - at)
    if abs(under) < .5:                                                          # it'd be hard to see who was on top
        return None
    along = ((bx - ax) * math.sin(bt) - (by - ay) * math.cos(bt)) / under
    return ax + math.cos(at) * along, ay + math.sin(at) * along


def _lines(dice, many):
    """This many lines, so that each of them crosses all of the others, with room to see it."""
    apart = APART
    for tries in range(20000):
        if tries % 500 == 499:
            apart *= .93
        lines = [(dice.uniform(150, WIDE - 150), dice.uniform(130, TALL - 130), dice.uniform(0, math.tau)) for _ in range(many)]
        spots = [_cross(a, b) for n, a in enumerate(lines) for b in lines[n + 1:]]
        if all(p and EDGE < p[0] < WIDE - EDGE and EDGE < p[1] < TALL - EDGE for p in spots) and all(math.dist(p, q) >= apart for n, p in enumerate(spots) for q in spots[n + 1:]):
            return lines


def _steps(line, others, stride, straight, later=()):
    """
    The prints, as (x, y, which way, which foot). There's always one where two people have crossed, and that's on the line.

    If whoever they crossed came later, it's a little further on, so that some of it sticks out from underneath.
    """
    x, y, t = line
    spots = [(_cross(line, other), 17 if other in later else 0) for other in others]
    marks = sorted((px - x) * math.cos(t) + (py - y) * math.sin(t) + on for (px, py), on in spots)
    places = [(m, 0) for m in marks]
    for a, b in zip(marks, marks[1:]):
        many = max(1, round((b - a) / stride))
        places += [(a + (b - a) * n / many, 1) for n in range(1, many)]
    for start, way in ((marks[0], -1), (marks[-1], 1)):
        places += [(start + way * stride * n, 1) for n in range(1, 14)]
    steps, foot = [], 1
    for along, off in sorted(places):
        foot = -foot
        side = 0 if straight or not off else foot * 13
        px, py = x + math.cos(t) * along - math.sin(t) * side, y + math.sin(t) * along + math.cos(t) * side
        if -40 < px < WIDE + 40 and -40 < py < TALL + 40:
            steps.append([round(px), round(py), round(t, 3), foot])
    return steps


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("you haven’t finished with that patch")
    if _more(village, book) <= 0:
        raise ValueError("it’s all been trodden flat")
    dice = random.Random(f"footprints {village.seed} {book['number']}")
    many = 4 if book["good"] >= HARDER else 3
    order = dice.sample(about(village), many)
    lines = _lines(dice, many)
    walkers = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.you or p.guest or p.visiting or p.left) and p.age(village.today()) > 4]
    who = dice.choice(walkers).id if "boots" in order and walkers else ""
    trails = [dict(kind=k, steps=_steps(line, [other for other in lines if other is not line], KINDS[k][1], k in ("fox", "rabbit", "squirrel", "heron"), lines[n + 1:])) for n, (k, line) in enumerate(zip(order, lines))]
    village.footprints = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                              now=dict(day=day, number=book["number"], trails=trails, who=who, snow=village.sky() == "snow", tries=[], over=False, right=False))


def say(village, number, order):
    """Say who they were, with whoever came first at the beginning."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("somebody’s trodden on it")
    truth = [t["kind"] for t in now["trails"]]
    if type(order) is not list or len(order) != len(truth) or not all(type(k) is str and k in KINDS for k in order) or len(set(order)) != len(order):
        raise ValueError("they’ve all got to be different, and there’s got to be the right number of them")
    if any(t["order"] == order for t in now["tries"]):
        raise ValueError("you’ve already said that")
    now = dict(now, tries=[*now["tries"], dict(order=order, been=sum(k in truth for k in order), placed=sum(a == b for a, b in zip(order, truth)))])
    if order == truth or len(now["tries"]) >= GOES:
        now.update(over=True, right=order == truth)
        book["good"] += now["right"]
        book["met"] = sorted(set(book["met"]) | set(truth))
        if now["right"] and book["good"] == STAR:
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'Somebody'} can tell who’s been through the mud, and in what order. Two people have started going round by the road.", "nature", 3, [me] if me else [])
    book["now"] = now
    village.footprints = book


def tally(village):
    good = _book(village)["good"]
    return good, good >= STAR


def _story(village, now):
    """What they were all doing, and who else has seen them."""
    lines = []
    for trail in now["trails"]:
        kind = trail["kind"]
        who = village.people.get(now["who"])
        line = KINDS[kind][3].format(who=who.first if who else "Somebody")
        seen = wildlife.last_seen(village, FOUND[kind]) if kind in FOUND else None
        if seen and village.minute - seen[0] < 7 * DAY:
            line += f" {seen[1].first} has seen it, too."
        lines.append(line)
    return lines


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        shown = dict(number=now["number"], trails=now["trails"], snow=now["snow"], tries=now["tries"], over=now["over"], right=now["right"], many=len(now["trails"]))
        if now["over"]:
            shown.update(truth=[t["kind"] for t in now["trails"]], story=_story(village, now))
    good, star = tally(village)
    return dict(now=shown, more=_more(village, book), good=good, star=star, need=STAR, goes=GOES, kinds={k: dict(name=v[0], how=v[2]) for k, v in KINDS.items()})
