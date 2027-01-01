"""
Musical chairs, at somebody's birthday party. You're in charge of the gramophone.

They all go round, and you lift the needle. Everybody makes for a chair, and whoever hasn't got
one is out. How quickly they notice, and how quickly they move, depends on who they are. The
person whose birthday it is ought to win, and nobody's going to help with that apart from you.

Where everybody is at any moment is a sum, and the browser does the same sum to draw them. All
that it sends back is how long the record had been playing, and who's out is worked out here.
"""
import math
import random
from datetime import date

from . import resident, words

STAR = 5
SOONEST, LATEST = 2500, 20000               # thousandths of a second. Then the record comes to an end by itself
BACKWARDS = 1.6                             # how much further it feels if the chair is behind you
AROUND = 2 * math.pi
EXCITED = .35                               # how much later somebody notices on their own birthday
HAD = 12                                    # how many parties ago somebody can have another one
# What they're like at it: how much later they notice (in seconds), how much faster they move, and what you'd say about it.
WAYS = dict(
    chatty=(.28, 1, "is talking, and doesn’t hear it stop"), nosy=(-.15, 1, "is watching your hand"), kind=(.05, 1, "would give up a chair for {b}"), grumpy=(0, 1.12, "uses both elbows"),
    shy=(.1, .95, "doesn’t like to push"), proud=(0, .78, "won’t run, and won’t be told"), dreamy=(.5, 1, "is listening to the tune"), tidy=(.3, 1, "straightens the chair first"),
    daring=(0, 1.3, "dives"), honest=(.18, 1, "waits until it’s really stopped"), early=(-.05, .95, "has practised"), nightowl=(.08, 1.05, "has only just woken up"),
)
OUT = dict(
    chatty="{a} is out, and was in the middle of a sentence.", nosy="{a} is out, and says that your hand moved, and then didn’t.", kind="{a} is out, and has clapped everybody else.", grumpy="{a} is out, and says that it’s a game for children.",
    shy="{a} is out, and looks relieved.", proud="{a} is out, and has always preferred to stand.", dreamy="{a} is out, and hasn’t noticed.", tidy="{a} is out, and is stacking the spare chair.",
    daring="{a} is out, and so is the chair. One of its legs was never very good.", honest="{a} is out, and says that it was perfectly fair.", early="{a} is out, and would like to go home now.", nightowl="{a} is out, and has sat down in the coats.",
)
ARGUES = ["{a} hasn’t got a chair, but says that it doesn’t count, because nobody was ready. It’s easier to do it again.", "{a} hasn’t got a chair, and says that there’s a rule about it. There isn’t, but you’ll have to do it again."]
GIVES = ["{b} hadn’t got a chair. {a} got up, and said that it was very uncomfortable anyway.", "{b} was left standing, until {a} remembered something that needed doing in the kitchen."]
WON = ["{b} has won! There’s a prize. It’s the same tin of biscuits as last year, and it’s still got the ribbon on.", "{b} has won, and has gone round again on purpose, with both arms in the air.", "{b} has won. Everybody sings, in several keys."]
LOST = ["{b} is out. “It doesn’t matter,” says {b}, in the voice that means it does.", "{b} is out, on their own birthday, and has gone to stand by the cake.", "{b} is out. It’s all gone very quiet, and it’s you that they’re looking at."]


def _book(village):
    return dict(dict(now=None, number=0, good=0, played=0, had=[]), **(village.chairs or {}))


def _able(village):
    today = village.today()
    return sorted((p for p in village.living() if p.age(today) >= 5 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)


def how_far(born, today):
    """How many days it is to the nearest birthday. It's less than nothing if they've just had it."""
    day = date.fromisoformat(born)
    found = []
    for year in (today.year - 1, today.year, today.year + 1):
        try:
            found.append((day.replace(year=year) - today).days)
        except ValueError:                                                     # the 29th of February
            found.append((date(year, 2, 28) - today).days)
    return min(found, key=abs)


def _like(p, today):
    """How late they notice, in seconds, and how fast they go, in radians a second, and what there is to say about it."""
    age = p.age(today)
    late, fast = .25, 3.2 if age < 13 else 2.8 if age < 40 else 2.3 if age < 60 else 1.8 if age < 75 else 1.45
    ways = [WAYS[t] for t in p.traits]
    for wait, speed, _ in ways:
        late, fast = late + wait, fast * speed
    # Kind and proud people change the game, so that's what has to be said about them. Otherwise it's whatever makes the most difference.
    main = next((WAYS[t] for t in ("kind", "proud") if t in p.traits), None) or max(ways, key=lambda w: abs(w[0]) + abs(w[1] - 1))
    return round(max(late, .05), 3), round(fast, 3), main[2]


def start(village):
    book, today = _book(village), village.today()
    dice = random.Random(f"musical chairs {village.seed} {book['number']}")
    people = _able(village)
    size = 5 if book["good"] < 2 else 6 if book["good"] < 4 else 7
    if len(people) < size:
        raise ValueError("there aren’t enough people for a party")
    whose = min((p for p in people if p.id not in book["had"]), key=lambda p: (abs(how_far(p.born, today)), p.id), default=people[0])
    others = dice.sample([p for p in people if p is not whose], size - 1)
    who = []
    for p in [whose] + others:
        late, fast, why = _like(p, today)
        if p is whose:
            late = round(late + EXCITED, 3)
        who.append(dict(id=p.id, first=p.first, name=p.name, age=p.age(today), late=late, fast=fast, why=why.format(b=whose.first) if p is not whose else "is too excited to listen", traits=list(p.traits)))
    days = how_far(whose.born, today)
    village.chairs = dict(book, number=book["number"] + 1, had=[*book["had"], whose.id][-HAD:],
                          now=dict(number=book["number"], who=who, days=days, left=list(range(size)), tries=0, turn=0, gave=[], argued=[], said="", over=False, won=False))


def _now(village, book):
    now = book["now"]
    return now if now and (now["over"] or village.people.get(now["who"][0]["id"]) and village.people[now["who"][0]["id"]].alive) else None


def _spin(village, now, go):
    """How they'll all go round this time. Each of them drifts to and fro a bit, and nobody gets past anybody else."""
    dice = random.Random(f"round and round {village.seed} {now['number']} {now['tries']} {now['turn']} {go}")
    left, begin, order = now["left"], dice.uniform(0, AROUND), list(now["left"])
    dice.shuffle(order)
    gap = AROUND / len(left)
    return dict(speed=round(.75 + .07 * (len(now["who"]) - len(left)), 3), chairs=[round(AROUND * k / (len(left) - 1) + .3, 4) for k in range(len(left) - 1)],
                folk=[[i, round(begin + gap * n, 4), round(dice.uniform(.1, .3), 4), round(dice.uniform(.5, 1.3), 4), round(dice.uniform(0, AROUND), 4)] for n, i in enumerate(order)])


def where(spin, one, seconds):
    _, begin, much, often, when = one
    return begin + spin["speed"] * seconds + much * math.sin(often * seconds + when)


def dash(now, spin, seconds):
    """The music's stopped. Who gets to which chair, and when, and who hasn't got one."""
    tries = []
    for one in spin["folk"]:
        p, at = now["who"][one[0]], where(spin, one, seconds)
        for k, chair in enumerate(spin["chairs"]):
            on = (chair - at) % AROUND
            back = on - AROUND
            way = on if on <= -back * BACKWARDS else back
            tries.append((round(p["late"] + (way if way > 0 else -way * BACKWARDS) / p["fast"], 4), one[0], k, round(way, 4)))
    seats, taken = {}, set()
    for when, i, k, way in sorted(tries):
        if i not in seats and k not in taken:
            seats[i] = [i, k, when, way]
            taken.add(k)
    return list(seats.values()), next(i for i in now["left"] if i not in seats)


def _turn(village, now):
    """This turn. Of a good many ways of going round, it's the one where you have about an even chance, and time to see it coming."""
    best, found = 9, None
    for go in range(24):
        spin = _spin(village, now, go)
        good = "".join("y" if dash(now, spin, t / 1000)[1] else " " for t in range(SOONEST, LATEST, 250))
        longest = max(len(run) for run in good.split(" "))                     # the best moment ought to last for a second or so
        score = abs(good.count("y") / len(good) - .45) + (longest < 4)
        if score < best:
            best, found = score, spin
        if best < .06:
            break
    return found


def stop(village, number, turn, played):
    """You've lifted the needle, after this many thousandths of a second."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"] or type(turn) is not int or turn != now["turn"]:
        raise ValueError("the record isn’t on")
    if type(played) is not int or not SOONEST <= played <= LATEST:
        raise ValueError("they’ve only just started. Let them go round a bit")
    now = dict(now)
    who, whose = now["who"], now["who"][0]
    dice = random.Random(f"the needle {village.seed} {number} {now['tries']} {turn}")
    seats, out = dash(now, _turn(village, now), played / 1000)
    gives = None
    if out == 0:
        gives = next((i for i in now["left"] if i and "kind" in who[i]["traits"] and i not in now["gave"]), None)
    argues = gives is None and "proud" in who[out]["traits"] and out not in now["argued"]
    if argues:
        now["argued"] = [*now["argued"], out]
        said = dice.choice(ARGUES).format(a=who[out]["first"])
    else:
        if gives is not None:
            now["gave"], out = [*now["gave"], gives], gives
            said = dice.choice(GIVES).format(a=who[gives]["first"], b=whose["first"])
        else:
            said = OUT[dice.choice(who[out]["traits"])].format(a=who[out]["first"])
        now["left"] = [i for i in now["left"] if i != out]
        if out == 0:
            now.update(over=True)
            said = dice.choice(LOST).format(b=whose["first"])
        elif len(now["left"]) == 1:
            now.update(over=True, won=True)
            said += " " + dice.choice(WON).format(b=whose["first"])
    now.update(turn=turn + 1, said=said)
    if now["over"]:
        book["played"] += 1
    if now["won"]:
        book["good"] += 1
        if book["good"] == STAR:
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'Somebody'} has worked the gramophone at five parties, and at every one of them the right person won. Nobody can prove anything.", "village", 3, [me] if me else [])
        p = village.people.get(whose["id"])
        if p:
            resident.noticed(village, p, 5, f"{{me}} played the records at {p.first}’s party, and {p.first} won at musical chairs")
    village.chairs = dict(book, now=now)
    return dict(seats=seats, out=None if argues else out, standing=None if argues else 0 if gives is not None else out, gives=gives, said=said, over=now["over"], won=now["won"])


def again(village, number):
    """The same party, from the beginning."""
    book = _book(village)
    now = _now(village, book)
    if not now or type(number) is not int or number != now["number"] or now["won"]:
        raise ValueError("everybody has gone in for the cake")
    village.chairs = dict(book, now=dict(now, tries=now["tries"] + 1, turn=0, left=list(range(len(now["who"]))), gave=[], argued=[], said="", over=False))


def leave(village):
    village.chairs = dict(_book(village), now=None)


def tally(village):
    book = _book(village)
    return book["good"], book["good"] >= STAR


def _birthday(p, days):
    age = p["age"] + (days > 0)
    count = f"{words.NUMBERS[abs(days)] if abs(days) < len(words.NUMBERS) else abs(days)} day{'s' if abs(days) != 1 else ''}"
    return f"{p['first']} is {age} today." if not days else f"{p['first']} will be {age} in {count}, and couldn’t wait." if days > 0 else f"{p['first']} was {age} {count} ago, but the hall was being used."


def page(village):
    book = _book(village)
    now, shown = _now(village, book), None
    if now:
        shown = dict({k: now[k] for k in ("number", "turn", "left", "said", "over", "won", "gave", "argued")}, who=[dict(id=p["id"], first=p["first"], name=p["name"], age=p["age"], why=p["why"]) for p in now["who"]],
                     about=_birthday(now["who"][0], now["days"]), spin=None if now["over"] else _turn(village, now))
    good, star = tally(village)
    return dict(now=shown, good=good, played=book["played"], star=star, need=STAR, soonest=SOONEST, latest=LATEST)
