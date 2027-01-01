"""Somebody's winking.

Eight of the neighbours sit round a table. One of them's been told, in secret, that they're the one who winks, and anybody who's
winked at has to fall down dead, as well as they can. You've got to catch whoever it is while there's still somebody left.

You can do it by watching very hard, or by working it out. Whoever goes was looking at the one who winked, and everybody can tell
roughly which way that was. By the time that five of them have gone, there's only one person that it could be.
"""
import random

from . import resident

DAY = 1440
A_DAY, STAR, PLAYERS, GOERS, YOUNGEST = 3, 5, 8, 5, 7        # games in a day, how many for the star, how many play, how many can go, and who's old enough
WRONG = 2                                                    # once is an accident
# How each sort of person goes.
GOES = {
    "chatty": "{a} goes, and takes quite a long time to finish saying so.", "nosy": "{a} goes, and keeps one eye open to see what happens next.", "kind": "{a} goes, as quietly as possible, so as not to upset anybody.", "grumpy": "{a} says “Oh, for heaven’s sake,” and goes.",
    "shy": "{a} goes underneath the table, and would have liked to go there sooner.", "proud": "{a} goes three times, in case anybody missed it.", "dreamy": "{a} went a little while ago, and has only just noticed.", "tidy": "{a} moves the cups first, and then goes, with both arms folded.",
    "daring": "{a} goes off the back of the chair, and there’s a crash in the dresser.", "honest": "{a} says “Well, that’s me dead,” and goes.", "early": "{a} goes, and is soon really asleep.", "nightowl": "{a} goes, with a groan that they can hear at the church.",
}
GOT = ["“How did you know?” says {a}, who’s been looking at the ceiling and whistling.", "{a} stands up, and takes a bow.", "{a} says that it wasn’t winking. There was something in one eye, every time.", "Everybody who’s dead sits up, and says that they knew it was {a}."]
MISSED = ["There’s hardly anybody left. It was {a}, who’s very pleased, and is having the last of the cake.", "It was {a}. “You were looking straight at me,” says {a}.", "It was {a}, all along, and the rest of them have to be helped up."]
ACCUSED = ["“Me?” says {a}. “I’ve got hay fever!”", "{a} is very hurt, and has both eyes wide open to prove it.", "“It is not!” says {a}, and it isn’t."]


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, best=None), **(village.winking or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(village.people.get(i) and village.people[i].alive and not village.people[i].left for i in now["folk"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def _deal(dice, folk):
    """Who it is, who goes, and which way they were all looking. It has to narrow down to one of them, but not straight away."""
    while True:
        winker, *others = dice.sample(folk, len(folk))
        gone, saw = others[:GOERS], []
        for n, who in enumerate(gone):
            at = folk.index(who)
            there = [p for p in folk[at + 1:] + folk[:at] if p not in gone[:n]]             # round the table from the next chair, leaving out anybody who's on the floor
            many = min(len(there) - 1, 4 if n < 2 else 3)
            first = dice.randint(max(0, there.index(winker) - many + 1), min(there.index(winker), len(there) - many))
            saw.append(there[first:first + many])
        left = [set(folk) - set(gone[:n + 1]) for n in range(GOERS)]
        for n in range(GOERS):
            for seen in saw[:n + 1]:
                left[n] &= set(seen)
        if len(left[1]) > 1 and left[GOERS - 2] == {winker}:
            return winker, gone, saw


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("everybody’s still sitting down")
    if _more(village, book) <= 0:
        raise ValueError("everybody’s too tired to fall off a chair again")
    dice = random.Random(f"winking {village.seed} {book['number']}")
    able = [p.id for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.left or p.you or p.guest or p.visiting) and p.age(village.today()) >= YOUNGEST]
    if len(able) < PLAYERS:
        raise ValueError("there aren’t enough people to go round the table")
    folk = dice.sample(able, PLAYERS)
    winker, gone, saw = _deal(dice, folk)
    village.winking = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                           now=dict(day=day, number=book["number"], folk=folk, winker=winker, gone=gone, saw=saw, out=0, wrong=[], over=False, right=False))


def _going(village, number):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("they’ve stopped playing")
    return book, dict(now)


def one_goes(village, number, out):
    """Somebody's been winked at. The page says how many had gone before, so that nobody goes twice."""
    book, now = _going(village, number)
    if type(out) is not int or out != now["out"]:
        raise ValueError("they’ve already gone")
    now["out"] += 1
    now["over"] = now["out"] >= GOERS
    village.winking = dict(book, now=now)


def accuse(village, number, who):
    book, now = _going(village, number)
    if type(who) is not str or who not in now["folk"]:
        raise ValueError("they aren’t playing")
    if who in now["gone"][:now["out"]]:
        raise ValueError("they’re dead, so it can’t be them")
    if who in now["wrong"]:
        raise ValueError("you’ve said that already, and they haven’t forgotten")
    if who == now["winker"]:
        now.update(over=True, right=True)
        book["good"] += 1
        book["best"] = min(now["out"], book["best"]) if book["best"] is not None else now["out"]
        resident.noticed(village, village.people[who], 2, "{me} caught me winking")
        if book["good"] == STAR:
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'Somebody'} has caught five people winking. Nobody at the hall dares to get anything in their eye.", "village", 3, [me] if me else [])
    else:
        now["wrong"] = [*now["wrong"], who]
        now["over"] = len(now["wrong"]) >= WRONG
    village.winking = dict(book, now=now)


def tally(village):
    good = _book(village)["good"]
    return good, good >= STAR


def page(village):
    book, shown, people = _book(village), None, village.people
    now = _now(village, book)
    if now:
        dice = random.Random(f"how they went {village.seed} {now['number']}")
        name = lambda i: dict(id=i, first=people[i].first, name=people[i].name)
        gone = [dict(id=i, text=GOES[dice.choice(people[i].traits)].format(a=people[i].first), saw=now["saw"][n]) for n, i in enumerate(now["gone"])]
        no = [dice.choice(ACCUSED).format(a=people[i].first) for i in now["wrong"]]
        shown = dict(number=now["number"], folk=[name(i) for i in now["folk"]], winker=now["winker"], gone=gone, out=now["out"], wrong=[dict(id=i, text=t) for i, t in zip(now["wrong"], no)], over=now["over"], right=now["right"],
                     end=dice.choice(GOT if now["right"] else MISSED).format(a=people[now["winker"]].first) if now["over"] else "")
    good, star = tally(village)
    return dict(now=shown, more=_more(village, book), good=good, star=star, need=STAR, best=book["best"])
