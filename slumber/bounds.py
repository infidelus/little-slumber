"""
Beating the bounds, on the morning of Ascension Day.

Once a year everybody walks round the edge of the parish and hits it with sticks, so
that nobody forgets where it is. The map of it was lent to somebody. What is left is
what each field remembers, which is how many of its sides were hit the last time. That
is enough to work out where the edge goes, and there is only ever one answer.

The parish is all in one piece, and there is nobody else's field in the middle of it.
Then there is the ditch, which the next village says is theirs.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import missed, words

DAY = 1440
WIDE, TALL, KNOWN = 6, 6, 21            # the fields, and about how many of them remember anything
HELP = 4                               # how many times somebody old will answer the same sort of question
BUMPED = ["“That one’s {ours}. They held me upside down and bumped me on the stone there, in {year}, so that I’d remember. I do.”", "“{Ours}. I was thrown in the nettles at the corner of it in {year}, for the good of the parish.”",
          "“That’s {ours}, and always has been. I was given a bun there in {year}. It was the only good part.”", "“{Ours},” they said, without looking. “I have been hit with a stick in every field round here, and I know which ones it was official in.”"]
DITCH = {"keep": ["{home} has kept its eleven feet of ditch. It has been pointed out that somebody will now have to clear it out.", "{home} has kept its eleven feet of ditch, after an argument that lasted longer than the walk. There was a boot in it. The boot is ours as well."],
         "give": ["The eleven feet of ditch have been given to {rival}, who were so surprised that they have asked for it in writing.", "{rival} have been given their eleven feet of ditch. They have put a very small flag in it, and it has sunk."],
         "share": ["The eleven feet of ditch are to be shared. {home} has the left bank, {rival} has the right bank, and nobody will admit to the water.", "The ditch is to be {home}’s on weekdays and {rival}’s at weekends. The frogs have not been told."]}


def _beside(i):
    """The fields on the four sides of this one, or None where the map stops."""
    x, y = i % WIDE, i // WIDE
    return [b * WIDE + a if 0 <= a < WIDE and 0 <= b < TALL else None for a, b in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y))]


def sides(ours, i):
    """How many sides of a field have the edge of the parish running along them."""
    return sum((i in ours) != (j in ours) for j in _beside(i))


def _joined(part, start, near):
    todo, seen = [start], {start}
    while todo:
        for j in near(todo.pop()):
            if j in part and j not in seen:
                seen.add(j)
                todo.append(j)
    return len(seen) == len(part)


def whole(ours):
    """All in one piece, and nothing of anybody else's in the middle."""
    if not ours:
        return False
    theirs = {i for i in range(WIDE * TALL) if i not in ours} | {None}         # None is everywhere else

    def outside(i):
        return _beside(i) if i is not None else [j for j in range(WIDE * TALL) if None in _beside(j)]
    return _joined(ours, min(ours), _beside) and _joined(theirs, None, outside)


def answers(known, sure, most=2):
    """Every parish that agrees with what the fields remember, but stops looking after a couple."""
    size, grid, found = WIDE * TALL, [0] * (WIDE * TALL), []

    def wrong(i):
        return known[i] is not None and sum(grid[i] != (0 if j is None else grid[j]) for j in _beside(i)) != known[i]

    def field(i):
        if i == size:
            ours = {k for k in range(size) if grid[k]}
            if whole(ours):
                found.append(ours)
            return
        x, y = i % WIDE, i // WIDE
        for value in (0, 1):
            if sure.get(i, value) != value:
                continue
            grid[i] = value
            if x and y and grid[i - WIDE - 1] == value and grid[i - WIDE] == grid[i - 1] != value:
                continue                # two fields that only meet at a corner
            if (y and wrong(i - WIDE)) or (y == TALL - 1 and x and wrong(i - 1)) or (i == size - 1 and wrong(i)):
                continue
            field(i + 1)
            if len(found) >= most:
                return
        grid[i] = 0
    field(0)
    return found


def make(dice):
    """A parish, what its fields remember, and one field on each side of the argument to begin with."""
    size = WIDE * TALL
    while True:
        ours, want = {dice.randrange(size)}, dice.randint(size * 45 // 100, size * 60 // 100)
        for _ in range(500):
            if len(ours) >= want:
                break
            i = dice.randrange(size)
            touching = sum(j in ours for j in _beside(i))
            if i not in ours and touching and (touching == 1 or dice.random() < 0.35) and whole(ours | {i}):
                ours.add(i)
        known = [sides(ours, i) for i in range(size)]
        church, cow = dice.choice(sorted(ours)), dice.choice([i for i in range(size) if i not in ours])
        sure = {church: 1, cow: 0}
        if len(answers(known, sure)) != 1:
            continue
        order = list(range(size))
        dice.shuffle(order)
        for i in order:
            if size - known.count(None) <= KNOWN:
                break
            kept, known[i] = known[i], None
            if len(answers(known, sure)) != 1:
                known[i] = kept
        return dict(ours=sorted(ours), known=known, church=church, cow=cow)


def _event(village):
    return next((e for e in village.events if e["key"] == "bounds"), None)


def current(village):
    now = village.edge["now"] if village.edge else None
    return now if now and now["day"] == village.minute // DAY else None


def is_open(village):
    event = _event(village)
    return bool(event and current(village)) and event["start"] <= village.minute % DAY < event["end"]


def begin(village):
    """Finds the sticks, and returns whoever has to carry them."""
    today = village.today()
    dice = random.Random(f"bounds {village.seed} {today.isoformat()}")
    here = [p for p in village.living() if p.age(today) >= 5 and not (p.guest or p.visiting or p.you)]
    old = sorted((p for p in here if p.age(today) >= 18), key=lambda p: (p.born, p.id))[:3]
    young = [p for p in here if p.age(today) < 13]
    rest = [p for p in here if p not in old and p not in young]
    if len(old) < 3 or len(rest) < 4:
        return []
    walkers = [old[0]] + dice.sample(young, min(3, len(young)))
    walkers += dice.sample(rest, 7 - len(walkers))
    past = village.edge["past"] if village.edge else []
    village.edge = dict(past=past, now=dict(make(dice), day=village.minute // DAY, old=[p.id for p in old], walkers=[p.id for p in walkers], told=[], done=False, ditch="", rival=dice.choice(words.RIVALS), text=""))
    return list(dict.fromkeys([p.id for p in walkers + old]))


def _open(village):
    if not is_open(village):
        raise ValueError("the sticks have been put away")
    return current(village)


def _fields(ours):
    if type(ours) is not list or any(type(i) is not int or not 0 <= i < WIDE * TALL for i in ours) or len(set(ours)) != len(ours):
        raise ValueError("that field isn’t on the map")
    return set(ours)


def ask(village, ours):
    """Somebody old puts you right about one field, and tells you why they are so sure."""
    now, mine = _open(village), _fields(ours)
    if now["done"]:
        raise ValueError("everybody knows where it is now")
    if len(now["told"]) >= HELP:
        raise ValueError("they have told you four times, and they are having a sit down")
    wrong = [i for i in range(WIDE * TALL) if (i in mine) != (i in now["ours"])]
    if not wrong:
        raise ValueError("“You don’t need me. Start walking, before it rains”")
    turn = len(now["told"])
    dice = random.Random(f"bumped {village.seed} {now['day']} {turn}")
    field, person = dice.choice(wrong), village.people[now["old"][turn % len(now["old"])]]
    whose = "ours" if field in now["ours"] else "theirs"
    year = min(int(person.born[:4]) + dice.randint(6, 11), village.today().year - 1)
    said = BUMPED[turn % len(BUMPED)].format(ours=whose, Ours=whose.capitalize(), year=year)
    now["told"].append(dict(field=field, ours=field in now["ours"], who=person.id, text=said))


def walk(village, ours):
    """Sets off along the edge that you have drawn. Says what is wrong with it, or nothing if it is right."""
    now, mine = _open(village), _fields(ours)
    if now["done"]:
        raise ValueError("you have been round once, and that is enough for a year")
    if not mine:
        raise ValueError("there has to be some parish to walk round")
    wrong = sum(k is not None and sides(mine, i) != k for i, k in enumerate(now["known"]))
    if now["church"] not in mine:
        raise ValueError("the vicar would like the church to be in the parish")
    if now["cow"] in mine:
        raise ValueError("that is not our cow")
    if wrong:
        raise ValueError(f"you had not gone far when somebody stopped. {'One field remembers' if wrong == 1 else words.NUMBERS[wrong].capitalize() + ' fields remember' if wrong < len(words.NUMBERS) else 'Most of the fields remember'} it differently")
    if not whole(mine):
        raise ValueError("the numbers are all right, but the parish has to be in one piece, with nobody else in the middle of it")
    now["done"] = True
    for i in now["walkers"]:
        village.people[i].mood += 5


def ditch(village, answer):
    now = _open(village)
    if not now["done"]:
        raise ValueError("nobody has got as far as the ditch")
    if now["ditch"]:
        raise ValueError("that has been settled, and people have shaken hands")
    if type(answer) is not str or answer not in DITCH:
        raise ValueError("that isn’t one of the things you can do with a ditch")
    now["ditch"] = answer
    now["text"] = random.Random(f"ditch {village.seed} {now['day']}").choice(DITCH[answer]).format(home=village.names["village"], rival=now["rival"])


VAGUELY = "The bounds of the parish were beaten, as far as anybody could remember them."


def result(village):
    """Dinner time: whether the parish is all still there."""
    now = current(village)
    if not now:
        return None
    if now["done"]:
        said = "The bounds of the parish have been beaten, all the way round, and it is all still there. " + (now["text"] or f"Nobody would say whose the ditch is, and {now['rival']} have gone home to look for a piece of paper.")
    else:
        said = f"{VAGUELY} {missed.line(village, 'bounds', village.today().year)}"
    village.edge["past"] = (village.edge["past"] + [dict(year=village.today().year, ours=now["ours"], done=now["done"], told=len(now["told"]), text=said)])[-12:]
    village.edge["now"] = None
    return said, [village.people[now["walkers"][0]]]


def page(village):
    now, past = current(village), [p if p["done"] else dict(p, text=f"{VAGUELY} {missed.line(village, 'bounds', p['year'])}") for p in reversed(village.edge["past"])] if village.edge else []
    about = dict(on=bool(now), past=past, wide=WIDE, tall=TALL)
    if not now:
        return about
    people = village.people
    return dict(about, open=is_open(village), day=now["day"], known=now["known"], church=now["church"], cow=now["cow"], done=now["done"], ditch=now["ditch"], text=now["text"], rival=now["rival"], help=HELP,
                ours=now["ours"] if now["done"] else None, walkers=now["walkers"], ask=people[now["old"][len(now["told"]) % len(now["old"])]].first,
                told=[dict(t, name=people[t["who"]].name, id=t["who"]) for t in now["told"]])
