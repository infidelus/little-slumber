"""
Pooh sticks, on the bridge.

You each drop a stick on one side, and run across to see whose comes out first on the other. It
looks like luck. It isn't, or not entirely: the river is quicker in some places than others, and
it carries things sideways while nobody can see them. But leaves come down it all day long, and
anybody who watches them go in, and then come out, can work out where to drop a stick.

The river changes its mind after every drop. It uses dice of its own.
"""
import random

from . import flood, words

DAY = 1440
LANES = 6                      # places to drop a stick, from left to right
BEST_OF = 3                    # the first to win this many
HAWKEYED = ("early", "tidy", "honest", "shy")          # the sort of people who look at rivers
WON = ["Yours was first, by {gap}. {who} thinks that it was nudged.", "Yours came out while {who} was still looking for the other one.", "Yours. {who} would like it known that there was a duck in the way.", "It’s yours! {who} has asked to see the stick."]
LOST = ["{who}’s was first, by {gap}.", "{who}’s came out first, and was cheered. Yours is still thinking about it.", "{who}’s. “It’s all in the wrist,” says {who}, who only let go of it.", "{who}’s was out before you had got across the bridge."]
MATCH_WON = ["You have won, by {a} to {b}. {who} is going to find a better stick.", "That’s {a}–{b} to you. {who} shook hands, and got you rather wet."]
MATCH_LOST = ["{who} has won, by {a} to {b}, and has gone to tell somebody.", "That’s {a}–{b} to {who}, who has asked you not to be upset about it."]
NEWS_WON = ["{you} beat {who} at Pooh sticks, {a}–{b}. Neither of them has said how old they are.", "{who} lost to {you} at Pooh sticks, {a}–{b}, and blames the ducks."]
NEWS_LOST = ["{who} beat {you} at Pooh sticks, {a}–{b}, on the bridge, in front of people.", "{you} lost to {who} at Pooh sticks, {a}–{b}. The sticks have been let go."]


def _why_not(village):
    if village.weather["frozen"]:
        return "the river has got a lid on it, and the sticks just lie there"
    if flood.current(village):
        return "the river has come up, and it is taking a good deal more than sticks"
    if village.is_dark():
        return "it’s dark, and nobody would ever know who had won"
    return ""


def is_open(village):
    return not _why_not(village)


def currents(seed, number, turn):
    """How many seconds each place takes to come out of the other side, and which place it comes out at."""
    dice, slow, times = random.Random(f"river {seed} {number} {turn}"), 1.3, []
    for _ in range(LANES):
        times.append(round(slow, 2))
        slow += dice.uniform(.45, .8)
    dice.shuffle(times)
    out = list(range(LANES))
    for _ in range(4):
        n = dice.randrange(LANES - 1)
        out[n], out[n + 1] = out[n + 1], out[n]
    return times, out


def _players(village):
    today = village.today()
    return [p for p in sorted(village.living(), key=lambda p: p.id) if p.age(today) >= 5 and not p.you and not p.guest]


def _fresh(village, book):
    """Somebody is always leaning on the bridge. More often than not it is somebody small."""
    number, folk = book.get("number", -1) + 1, [p for p in _players(village) if p.id != book.get("who")]
    there = [p for p in folk if p.place == "bridge"] or [p for p in folk if p.age(village.today()) < 14] or folk
    who = random.Random(f"bridge {village.seed} {number} {village.minute // DAY}").choice(there)
    return dict(number=number, who=who.id, turn=0, score=[0, 0], done=False, won=book.get("won", 0), lost=book.get("lost", 0), clean=book.get("clean", 0), told=book.get("told", -99))


def _now(village):
    """The match that is on. A look at it changes nothing: it is only written down when somebody drops a stick."""
    book = village.sticks
    if not book:
        return _fresh(village, {})
    who = village.people.get(book["who"])
    return book if who and who.alive else _fresh(village, book)


def _theirs(village, now, person, times, yours):
    """Where the other one drops theirs. Some people have been watching the leaves as well."""
    dice = random.Random(f"wrist {village.seed} {now['number']} {now['turn']}")
    vague = 1.1 if person.hobby in ("fishing", "birdwatching") else 3 if person.age(village.today()) < 9 else 1.6 if set(person.traits) & set(HAWKEYED) else 2.2
    return min((n for n in range(LANES) if n != yours), key=lambda n: times[n] + dice.gauss(0, vague))


def drop(village, number, turn, lane):
    why = _why_not(village)
    if why:
        raise ValueError(why)
    now = _now(village)
    if type(number) is not int or type(turn) is not int or number != now["number"] or turn != now["turn"] or now["done"]:
        raise ValueError("that one has gone under already")
    if type(lane) is not int or not 0 <= lane < LANES:
        raise ValueError("that isn’t the river")
    person, (times, _) = village.people[now["who"]], currents(village.seed, number, turn)
    other = _theirs(village, now, person, times, lane)
    won, gap = times[lane] < times[other], abs(times[lane] - times[other])
    score = [now["score"][0] + won, now["score"][1] + (not won)]
    village.sticks = now = dict(now, turn=turn + 1, score=score)
    dice = random.Random(f"said {village.seed} {number} {turn}")
    said = dice.choice(WON if won else LOST).format(who=person.first, gap="a twig" if gap < .7 else "a yard" if gap < 1.6 else "a very long way")
    if max(score) == BEST_OF:
        said = f"{said} {_finish(village, now, person, won, dice)}"
    return dict(said=said, theirs=other, mine=won, score=score, done=now["done"])


def _finish(village, now, person, won, dice):
    you, a, b, day = village.people.get(village.you["id"]) if village.you else None, max(now["score"]), min(now["score"]), village.minute // DAY
    now["done"] = True
    now["won" if won else "lost"] += 1
    now["clean"] += won and not b
    person.mood += 3 if won else 8
    if day - now["told"] >= 6:
        now["told"] = day
        village.tell(dice.choice(NEWS_WON if won else NEWS_LOST).format(you=you.name if you else "a visitor", who=person.name, a=words.NUMBERS[a], b=words.NUMBERS[b] if b else "nil"), "sport", 3, [person] + ([you] if you else []))
    from . import resident
    resident.noticed(village, person, 7, "{me} played Pooh sticks with " + person.first)
    return dice.choice(MATCH_WON if won else MATCH_LOST).format(who=person.first, a=words.NUMBERS[a], b=words.NUMBERS[b] if b else "nil")


def again(village, number):
    """Another match, once this one is over, with whoever is there by now."""
    now = _now(village)
    if type(number) is not int or number != now["number"] or not now["done"]:
        raise ValueError("this one isn’t finished")
    village.sticks = _fresh(village, now)
    return dict(said="")


def page(village):
    why, book = _why_not(village), village.sticks or {}
    found = dict(why=why, won=book.get("won", 0), lost=book.get("lost", 0), clean=book.get("clean", 0))
    if why:
        return found
    now, today = _now(village), village.today()
    who, (times, out), you = village.people[now["who"]], currents(village.seed, now["number"], now["turn"]), village.people.get(village.you["id"]) if village.you else None
    looks = lambda p: dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today))
    return dict(found, number=now["number"], turn=now["turn"], score=now["score"], done=now["done"], of=BEST_OF, times=times, out=out, who=looks(who), you=looks(you) if you else None, month=today.month)
