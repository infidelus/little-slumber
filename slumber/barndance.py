"""
The barn dance. Eight people stand in a square, and somebody calls out what to do next.

The caller has lost the second page. So everybody has been danced off to somewhere, and you
have to call the rest of it, so that each of them finishes on the spot where they began. There
are six figures, and all that any of them does is to move people from one spot to another, so
the whole thing can be worked out.

The spots go round the square from 0 to 7. Two next to each other, starting with an even one,
are a couple's: 0 and 1 are at the bottom, 2 and 3 at the right, 4 and 5 at the top, and 6 and
7 at the left. The odd ones have a star painted on them.
"""
import random
from collections import deque

from . import resident

DAY = 1440
HOME = tuple(range(8))
MOST_CALLS = 40
OWN, LONGEST = 10, 16                       # the one you make up yourself, and how long it can be


def _pairs(*swaps):
    spots = list(HOME)
    for a, b in swaps:
        spots[a], spots[b] = b, a
    return tuple(spots)


# What each of them is called, what happens, and where somebody on each spot ends up.
FIGURES = {
    "circle": ("All circle left", "Everybody goes a quarter of the way round.", tuple((i + 2) % 8 for i in HOME)),
    "star": ("Stars go round", "Only the people on the four stars move. They go a quarter of the way round.", tuple((i + 2) % 8 if i % 2 else i for i in HOME)),
    "swing": ("Top and bottom, swing", "The two at the top change places with each other, and so do the two at the bottom.", _pairs((0, 1), (4, 5))),
    "corner": ("Swing round the corner", "Everybody changes places with the person round the corner.", _pairs((1, 2), (3, 4), (5, 6), (7, 0))),
    "cross": ("Top and bottom, cross", "The two at the top change places with the two at the bottom, straight across.", _pairs((0, 5), (1, 4))),
    "sides": ("Sides, cross", "The two on the left change places with the two on the right, straight across.", _pairs((2, 7), (3, 6))),
}
# The first page of each, which nobody has to be shown, and the fewest calls that will put it right.
DANCES = [
    ("The Gardener’s Knees", ("star", "sides", "cross", "star", "swing", "circle"), 1),
    ("Mind the Bucket", ("cross", "corner", "sides", "swing", "sides", "swing"), 2),
    ("The Vicar’s Other Shoe", ("corner", "swing", "corner", "swing", "cross", "circle"), 2),
    ("Up the Wrong Lane", ("swing", "star", "circle", "corner", "star", "sides"), 3),
    ("The Lost Ferret", ("cross", "star", "circle", "corner", "star", "corner"), 3),
    ("Four Pints and a Lemonade", ("sides", "circle", "cross", "swing", "circle", "star"), 4),
    ("Seven Hands Round", ("circle", "swing", "corner", "star", "corner", "cross"), 4),
    ("The Hen in the Harmonium", ("sides", "circle", "star", "cross", "star", "circle"), 5),
    ("Nobody’s Left Foot", ("cross", "circle", "star", "sides", "star", "sides"), 5),
    ("The Long Way to Bed", ("star", "cross", "star", "swing", "star", "circle"), 6),
]
DONE = ["Everybody’s back where they began, and they’re as surprised as you are.", "They’re all home, and with the right partner. The band has stopped for a drink.", "That’s everybody. There’s clapping, and somebody has sat down on the raffle."]
NEWS = ["{me} called the barn dance last night, and nobody was hurt.", "{me} did the calling at the barn dance. Everybody finished with the person that they’d started with, which hasn’t happened for years.", "There was a barn dance last night, and {me} called it. You could hear the feet from the bridge."]
ALL = "{me} can now call all ten of the dances without the second page. The second page has turned up, and nobody’s said anything."
SMALL = ["no", "one", "two", "three", "four", "five", "six", "seven"]
_FAR = {}


def after(spots, figure):
    """Where everybody is once they've done it. spots says which spot each of the eight people is on."""
    to = FIGURES[figure][2]
    return tuple(to[at] for at in spots)


def how_far():
    """For every way that they could be standing: how many calls it is from home. It's worked out once."""
    if not _FAR:
        back = {name: tuple(to.index(i) for i in HOME) for name, (_, _, to) in FIGURES.items()}
        _FAR[HOME], waiting = 0, deque([HOME])
        while waiting:
            now = waiting.popleft()
            for undo in back.values():
                before = tuple(undo[at] for at in now)
                if before not in _FAR:
                    _FAR[before] = _FAR[now] + 1
                    waiting.append(before)
    return _FAR


def _book(village):
    return dict(dict(at=None, calls=[], best={}, told=-99, who=[], after=None), **(village.barndance or {}))


def tally(village):
    done = _book(village)["best"]
    good = sum(done.get(str(n)) == least for n, (_, _, least) in enumerate(DANCES))
    return good, good == len(DANCES)


def _able(village):
    return [p for p in village.living() if village.is_adult(p) and not p.you and not p.guest and not p.visiting]


def dancers(village, number):
    """Eight of them, and they stay the same unless somebody goes away. If there aren't enough, there are brooms."""
    people = _able(village)
    asked = [next((p for p in people if p.id == i), None) for i in _book(village)["who"]] or [None] * 8
    spare = [p for p in people if p not in asked]
    spare.sort(key=lambda p: random.Random(f"barn dance {village.seed} {number} {p.id}").random())
    return [p or (spare.pop(0) if spare else None) for p in asked]


# -- who stands with whom ------------------------------------------------------------------
REST = 3                                    # days before anybody's feet have recovered enough for it to count again
MADE_UP = ["{a} and {b} had to hold hands for the whole of “{dance}”, and you can’t do that and not speak. They walked home together.", "{a} and {b} are speaking again. It was somewhere in the middle of “{dance}”, and neither of them will say who laughed first."]
THAWING = ["{a} and {b} danced the whole thing without a word. But they did it in time.", "{a} trod on {b}, and said sorry. It’s the first thing that they’ve said to each other for a long while.", "{a} and {b} looked at the ceiling, mostly. At the end, one of them nodded."]
FRIENDS = ["{a} and {b} sat out the next one together, and were still there when the chairs were put away. They’re friends now.", "{a} and {b} have found out that they laugh at the same things. That’s how it starts, and it has."]
WARMER = ["{a} and {b} got on better than either of them had expected.", "{a} and {b} had a very nice time, and one of them has said so.", "{a} went wrong, and {b} went wrong as well, to keep them company.", "{a} and {b} talked all the way through, and missed two of the turns."]
ALREADY = ["{a} and {b} are friends, and they danced like it. They had to be asked to stop.", "{a} and {b} have done this before. They hardly looked at their feet."]
SWEET = ["{a} and {b} weren’t listening to you at all.", "{a} and {b} finished a bar behind everybody else, and didn’t notice."]
FAMILY = ["{a} and {b} are family, so they argued about it the whole way round, and had a lovely time."]
BROOM = ["{a} danced with a broom, and says that they’ve had worse."]


def _bond(village, a, b):
    return village.bonds.get("|".join(sorted((a.id, b.id))))


def between(village, a, b):
    """How things are with two people, in a few words."""
    if not a or not b:
        return "One of them is a broom."
    bond = _bond(village, a, b)
    if a.partner == b.id:
        return "They live together."
    if village.related(a, b):
        return "They’re family."
    if bond:
        return {"feud": f"They aren’t speaking, because of {bond.get('cause') or 'something'}.", "friends": "They’re friends.", "courting": "They’re courting.", "engaged": "They’re engaged."}[bond["kind"]]
    warmth = (a.relations.get(b.id, 0) + b.relations.get(a.id, 0)) / 2
    return "They get on well." if warmth > 35 else "They get on." if warmth > 12 else "They’re polite to each other." if warmth > -12 else "They don’t much like each other."


def stand(village, place, who):
    """Put somebody on one of the eight spots. If they're dancing already, then the two of them change over."""
    if type(place) is not int or not 0 <= place < 8 or type(who) is not str or who not in [p.id for p in _able(village)]:
        raise ValueError("they can’t come")
    book = _book(village)
    now = [p.id if p else "" for p in dancers(village, book["at"] or 0)]
    if who in now:
        now[now.index(who)] = now[place]
    now[place] = who
    village.barndance = dict(book, who=now)
    return dict(said="")


def anybody(village):
    village.barndance = dict(_book(village), who=[])
    return dict(said="Whoever turns up will do.")


def _afterwards(village, number, well):
    """What an evening of holding hands has done for the four couples, as [[what happened, their ids]]. If it was called badly, it does half as much good."""
    who, dice, out = dancers(village, number), random.Random(f"after the dance {village.seed} {village.minute // DAY}"), []
    used = []
    for a, b in zip(who[::2], who[1::2]):
        if not a and not b:
            continue
        if not a or not b:
            out.append([dice.choice(BROOM).format(a=(a or b).name), [(a or b).id]])
            continue
        bond, key = _bond(village, a, b), "|".join(sorted((a.id, b.id)))
        feud = bool(bond) and bond["kind"] == "feud"
        for one, two in ((a, b), (b, a)):
            now = one.relations.get(two.id, 0)
            one.relations[two.id] = max(now, min(90, now + (24 if feud else 14) / (1 if well else 2)))
            one.mood += 6 if well else 3
        warmth = (a.relations[b.id] + b.relations[a.id]) / 2
        kin = village.related(a, b)
        if a.partner == b.id or bond and bond["kind"] in ("courting", "engaged"):
            lines = SWEET
        elif feud:
            lines = MADE_UP if warmth > -12 else THAWING
        elif kin:
            lines = FAMILY
        elif bond:
            lines = ALREADY
        else:
            lines = FRIENDS if warmth > 62 else WARMER
        if lines is MADE_UP:
            del village.bonds[key]
        elif lines is FRIENDS:
            village.bonds[key] = dict(kind="friends", since=village.minute, cause="a barn dance")
        line = dice.choice([one for one in lines if one not in used] or lines)              # so that they don't all say the same
        used.append(line)
        text = line.format(a=a.name, b=b.name, dance=DANCES[number][0])
        out.append([text, [a.id, b.id]])
        if lines in (MADE_UP, FRIENDS):
            village.tell(text, "friendship", 5 if lines is MADE_UP else 4, [a, b])
    return out


def _first_page(number):
    spots = HOME
    for figure in () if number == OWN else DANCES[number][1]:
        spots = after(spots, figure)
    return spots


def current(village):
    book = _book(village)
    if book["at"] is None:
        return None
    spots = _first_page(book["at"])
    for figure in book["calls"]:
        spots = after(spots, figure)
    return book["at"], spots


def finished(number, spots):
    return number != OWN and spots == HOME


def choose(village, number):
    if type(number) is not int or not 0 <= number <= OWN:
        raise ValueError("the band doesn’t know that one")
    village.barndance = dict(_book(village), at=number, calls=[])
    return dict(said="")


def call(village, figure):
    game = current(village)
    if not game or type(figure) is not str or figure not in FIGURES:
        raise ValueError("nobody knows how that one goes")
    number, spots = game
    if finished(number, spots):
        raise ValueError("they’ve finished, and they’d like to sit down")
    book = _book(village)
    if len(book["calls"]) >= (LONGEST if number == OWN else MOST_CALLS):
        raise ValueError("that’s as long as a dance can be, before somebody has to go home" if number == OWN else "the band’s run out of tune. You could take some of it back, or start again")
    book = village.barndance = dict(book, calls=book["calls"] + [figure])
    spots = after(spots, figure)
    if number == OWN:
        return dict(done=False, said=_verdict(book["calls"], spots))
    if not finished(number, spots):
        return dict(done=False)
    took, least, before, had_all, day = len(book["calls"]), DANCES[number][2], book["best"].get(str(number)), tally(village)[1], village.minute // DAY
    book["best"] = dict(book["best"], **{str(number): took if before is None else min(took, before)})
    everything, dice = tally(village)[1] and not had_all, random.Random(f"barn dance {village.seed} {number} {day}")
    said = dice.choice(DONE) + (" Nobody could do it in fewer." if took == least else f" It took {took} calls, and it can be done in {least}.")
    if not book["after"] or day - book["after"]["day"] >= REST:
        book["after"] = dict(day=day, dance=number, lines=_afterwards(village, number, took == least))
    if everything:
        said += " That’s all ten dances, and there’s a gold star for it."
    if everything or before is None and day - book["told"] >= 3:
        me = resident.you(village) if village.you else None
        village.tell((ALL if everything else dice.choice(NEWS)).format(me=me.name if me else "A visitor"), "village", 4, [me] if me else [])
        book["told"] = day
    return dict(done=True, said=said)


def _verdict(calls, spots):
    """What they think of one that you've made up, once it brings everybody home."""
    if spots != HOME or len(calls) < 4:
        return ""
    if len(set(calls)) < 3:
        return "They’re all home again. It’s easy to remember, and that’s the best that anybody will say of it."
    return "They’re all home again, and it’s a proper dance. Press “Dance it right through”, and the band will play the whole of it." if len(calls) < LONGEST else "They’re all home again, and that was the longest dance that anybody can remember. Two of them are lying down."


def undo(village):
    book = _book(village)
    if not book["calls"]:
        raise ValueError("nothing’s been called yet")
    village.barndance = dict(book, calls=book["calls"][:-1])
    return dict(said="")


def _name(person):
    return person.first if person else "the broom"


def ask(village):
    """What to call next, and what's good about it."""
    game = current(village)
    if not game or finished(*game) or game[1] == HOME:
        raise ValueError("they’re all where they ought to be")
    number, spots = game
    far, who = how_far(), dancers(village, number)
    figure = min(FIGURES, key=lambda f: (far[after(spots, f)], -sum(a == b for a, b in zip(after(spots, f), HOME)), f))
    then = after(spots, figure)
    left, home = far[then], [i for i in HOME if then[i] == i and spots[i] != i]
    said = f"“{FIGURES[figure][0]}.” "
    if left == 0:
        said += "That’ll put everybody back where they belong."
    elif home:
        said += f"That’ll put {_name(who[home[0]])} {f'and {_name(who[home[1]])} ' if len(home) == 2 else f'and {len(home) - 1} others ' if len(home) > 2 else ''}where they belong."
    else:
        said += "It won’t look any better, but it will be."
    if left:
        said += f" After that, it’s {'one more call' if left == 1 else f'{SMALL[left]} more calls'}."
    return dict(said=said, figure=figure)


def page(village):
    book, game = _book(village), current(village)
    who, day = dancers(village, book["at"] or 0), village.minute // DAY
    feuds = [[village.people[i] for i in key.split("|")] for key, bond in village.bonds.items() if bond["kind"] == "feud"]
    able = _able(village)
    out = dict(pairs=[dict(who=[p.id if p else "" for p in who[n:n + 2]], how=between(village, *who[n:n + 2])) for n in (0, 2, 4, 6)], able=sorted([[p.id, p.name] for p in able], key=lambda p: p[1]), asked=bool(book["who"]),
               feuds=[[a.id, b.id, a.first, b.first] for a, b in feuds if a in able and b in able][:4], after=dict(name=DANCES[book["after"]["dance"]][0], ago=day - book["after"]["day"], rest=max(0, book["after"]["day"] + REST - day), lines=book["after"]["lines"]) if book["after"] else None,
               figures=[dict(key=key, name=name, what=what, to=to) for key, (name, what, to) in FIGURES.items()], star=tally(village)[1], own=OWN,
               dances=[dict(name=name, least=least, best=book["best"].get(str(n))) for n, (name, _, least) in enumerate(DANCES)], game=None)
    if game:
        number, spots = game
        out["game"] = dict(number=number, spots=spots, calls=book["calls"], done=finished(number, spots), who=[dict(id=p.id, name=p.name, first=p.first, age=p.age(village.today()), height=p.height, coat=p.coat, hat=p.hat) if p else None for p in dancers(village, number)],
                           first=list(DANCES[number][1]) if finished(number, spots) else [])
    return out
