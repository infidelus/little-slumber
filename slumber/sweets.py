"""Penny sweets.

It's pocket money day, and the children have come into the shop one at a time. There are half a dozen jars on the counter. Whatever
they've got, they want to spend all of it, down to the last penny, and each of them has one or two rules about it. What the rules are
comes from what they're like. If they say that they're sharing with somebody, then that's somebody that they really would share with.

Every one of them can be done, because somebody has already filled a bag.
"""
import random

from . import resident

DAY = 1440
A_DAY, STAR, HAD = 3, 8, 6
YOUNGEST, OLDEST, MOST = 5, 15, 12           # how old they are, and how many sweets there's room for in a bag

# What they're called, one of them, how many pence, and what's true about them.
SWEETS = {
    "aniseed": ("Aniseed balls", "an aniseed ball", 2, ("hard",)),
    "pear": ("Pear drops", "a pear drop", 3, ("hard",)),
    "baby": ("Jelly babies", "a jelly baby", 4, ("chewy",)),
    "humbug": ("Humbugs", "a humbug", 4, ("hard",)),
    "cola": ("Fizzy cola bottles", "a fizzy cola bottle", 5, ("chewy", "fizzy")),
    "lemon": ("Sherbet lemons", "a sherbet lemon", 5, ("hard", "fizzy")),
    "egg": ("Fried eggs", "a fried egg", 6, ("chewy",)),
    "lace": ("Liquorice laces", "a liquorice lace", 7, ("chewy",)),
    "saucer": ("Flying saucers", "a flying saucer", 8, ("fizzy",)),
    "toffee": ("Treacle toffees", "a treacle toffee", 9, ("chewy",)),
    "mouse": ("Chocolate mice", "a chocolate mouse", 10, ()),
    "stick": ("Sticks of rock", "a stick of rock", 12, ("hard",)),
}
# What each sort of child minds about.
RULES = dict(kind="even", tidy="same", nosy="sorts", daring="fizzy", shy="quiet", chatty="nochew", dreamy="more", proud="dear", early="total", nightowl="twice", grumpy="without", honest="total")
SAYS = {
    "even": "I’m sharing with {other}, so there’s got to be an even number of everything.", "same": "I want the same number of each sort that I have, and not all one sort.", "sorts": "I want to try {n} different sorts.",
    "fizzy": "At least {n} of them have got to be fizzy.", "quiet": "No hard ones, please. Everybody looks round when you crunch.", "nochew": "No chewy ones. I can’t talk.",
    "more": "I’d like some {a}, and some {b}, but more {a} than {b}.", "dear": "At least two {a}, because they’re the dearest.", "twice": "Twice as many {a} as {b}, and some of both.",
    "without": "I don’t like {a}. I don’t like {b}, either.", "total": "I want {n}, exactly.",
}
WHY = {"early": "I want {n}, exactly. It’s one for every morning{rest}.", "honest": "I’m allowed {n}, exactly. They’ll count them at home."}
PLEASED = ["{a} looks into the bag for a long time, and then goes out without opening the door properly.", "“That’s all of it,” says {a}, and turns both pockets inside out to show you.", "{a} says thank you very quietly, and runs.", "{a} has eaten one already. You’re both going to say that you didn’t see."]
SHARED = "{a} and {b} are sitting on the wall outside, going “one for you, and one for me”."
STARRED = "Eight children have been into the shop, and every one of them went home with exactly what they wanted, and no money at all."


def _book(village):
    return {**dict(number=0, day=-1, served=0, now=None, had=[], good=0), **(village.sweets or {})}


def _children(village):
    today = village.today()
    return [p for p in sorted(village.living(), key=lambda p: p.id) if not (p.you or p.guest or p.visiting) and p.home != "pub" and YOUNGEST <= p.age(today) <= OLDEST]


def _left(village, book):
    return A_DAY - (book["served"] if book["day"] == village.minute // DAY else 0)


def _dear(jars):
    return max(jars, key=lambda k: SWEETS[k][2])


def kept(rule, bag, jars):
    """Whether what's in the bag would do, as far as this one thing goes. The bag says how many there are out of each jar."""
    sort, a, b, n = rule
    some = {k: many for k, many in bag.items() if many}
    about = lambda what: sum(many for k, many in some.items() if what in SWEETS[k][3])
    return bool({
        "even": lambda: some and all(many % 2 == 0 for many in some.values()), "same": lambda: len(some) > 1 and len(set(some.values())) == 1, "sorts": lambda: len(some) == n, "fizzy": lambda: about("fizzy") >= n,
        "quiet": lambda: some and not about("hard"), "nochew": lambda: some and not about("chewy"), "more": lambda: some.get(a, 0) > some.get(b, 0) > 0, "dear": lambda: some.get(a, 0) >= 2,
        "twice": lambda: some.get(b, 0) and some.get(a, 0) == 2 * some[b], "without": lambda: some and a not in some and b not in some, "total": lambda: sum(some.values()) == n,
    }[sort]())


def bags(jars, money):
    """Every bag that comes to exactly that much."""
    found, order = [], sorted(jars, key=lambda k: -SWEETS[k][2])

    def fill(n, left, room, bag):
        price = SWEETS[order[n]][2]
        if n == len(order) - 1:
            if left % price == 0 and left // price <= room:
                found.append({**bag, order[n]: left // price})
            return
        for many in range(min(left // price, room) + 1):
            fill(n + 1, left - many * price, room - many, {**bag, order[n]: many})
    fill(0, money, MOST, {})
    return found


def _rule(sort, bag, jars, dice):
    """One that's true of this bag already, or None."""
    some = [k for k in jars if bag[k]]
    a = b = ""
    n = 0
    if sort == "more" or sort == "twice":
        pairs = [(x, y) for x in some for y in some if (bag[x] > bag[y] if sort == "more" else bag[x] == 2 * bag[y])]
        if not pairs:
            return None
        a, b = dice.choice(pairs)
    elif sort == "without":
        none = [k for k in jars if not bag[k]]
        if len(none) < 2:
            return None
        a, b = dice.sample(none, 2)
    elif sort == "dear":
        a = _dear(jars)
    elif sort == "sorts":
        n = len(some)
    elif sort == "total":
        n = sum(bag.values())
    elif sort == "fizzy":
        n = sum(bag[k] for k in some if "fizzy" in SWEETS[k][3])
    if (sort == "fizzy" and n < 2) or (sort == "sorts" and n < 3):
        return None
    rule = [sort, a, b, n]
    return rule if kept(rule, bag, jars) else None


def make(seed, number, child, step):
    """The jars, the money and the rules, for one child. "step" is how many have been in already today, and it gets harder."""
    dice = random.Random(f"sweets {seed} {number}")
    own = list(dict.fromkeys(RULES[t] for t in child))
    best = None
    for go in range(400):
        jars = sorted(dice.sample(sorted(SWEETS), 6), key=lambda k: (SWEETS[k][2], k))
        bag = dict.fromkeys(jars, 0)
        for k in dice.sample(jars, dice.choice((2, 3, 3, 4))):
            bag[k] = dice.choice((1, 2, 2, 3, 4)) if "even" not in own else dice.choice((2, 2, 4))
        if "same" in own:                                   # or it would hardly ever happen
            bag = {k: max(bag.values()) if many else 0 for k, many in bag.items()}
        money = sum(SWEETS[k][2] * many for k, many in bag.items())
        if not (15, 20, 26)[step] <= money <= (34, 44, 60)[step] or sum(bag.values()) > MOST:
            continue
        rules = [r for r in (_rule(sort, bag, jars, dice) for sort in own) if r]
        if len(rules) < len(own) and go < 300:
            continue
        others = [s for s in ("total", "sorts", "more", "without", "fizzy", "twice") if s not in own and not ("even" in own and s == "twice")]
        dice.shuffle(others)
        whole = bags(jars, money)
        ways = [one for one in whole if all(kept(r, one, jars) for r in rules)]
        for sort in others:
            if len(rules) >= 2 + (step > 0) or (len(rules) > 1 and len(ways) <= (8, 5, 3)[step]):
                break
            r = _rule(sort, bag, jars, dice)
            fewer = [one for one in ways if r and kept(r, one, jars)]
            if r and len(fewer) < len(ways):
                rules, ways = [*rules, r], fewer
        # Not too easy, and not the only way in the world.
        odd = abs(len(ways) - (6, 4, 2)[step]) + 20 * (len(rules) < 2) + 50 * (rules[:1] == [] or rules[0][0] not in own)
        if best is None or odd < best[0]:
            best = (odd, jars, money, rules, bag, len(ways))
        if best[0] <= 1:
            break
    _, jars, money, rules, bag, ways = best
    return dict(jars=jars, money=money, rules=rules, fits=bag, ways=ways)


def invite(village):
    """Next, please."""
    book = _book(village)
    if book["now"] and not book["now"]["said"]:
        raise ValueError("there’s somebody at the counter already")
    if _left(village, book) < 1:
        raise ValueError("that’s everybody’s pocket money gone. There’ll be some more tomorrow")
    children = _children(village)
    if not children:
        raise ValueError("there aren’t any children in the village at the moment")
    able = [p for p in children if p.id not in book["had"][-min(HAD, len(children) - 1):]] if len(children) > 1 else children
    p = random.Random(f"pocket money {village.seed} {book['number']}").choice(able)
    step = A_DAY - _left(village, book)
    friends = sorted((q for q in children if q is not p), key=lambda q: (not (q.home == p.home), -p.relations.get(q.id, 0), q.id))
    made = make(village.seed, book["number"], p.traits, step)
    village.sweets = dict(book, number=book["number"] + 1, day=village.minute // DAY, served=step + 1, had=[*book["had"], p.id][-HAD:],
                          now=dict(made, number=book["number"], id=p.id, first=p.first, name=p.name, traits=list(p.traits), other=friends[0].id if friends else "", others=friends[0].first if friends else "a friend", said="", helped=0, bag={}))


def _bag(now, bag):
    if type(bag) is not dict or any(k not in now["jars"] or type(many) is not int or not 0 <= many <= MOST for k, many in bag.items()) or sum(bag.values()) > MOST:
        raise ValueError("that won’t go in the bag")
    return {k: bag.get(k, 0) for k in now["jars"]}


def _spent(bag):
    return sum(SWEETS[k][2] * many for k, many in bag.items())


def look(village, number, bag):
    """How it's going, which changes nothing."""
    now = _book(village)["now"]
    if not now or type(number) is not int or number != now["number"] or now["said"]:
        raise ValueError("they’ve gone home")
    bag = _bag(now, bag)
    return dict(spent=_spent(bag), kept=[kept(r, bag, now["jars"]) for r in now["rules"]])


def give(village, number, bag):
    found = look(village, number, bag)
    book = _book(village)
    now, bag = book["now"], _bag(book["now"], bag)
    if found["spent"] != now["money"]:
        raise ValueError("there’s still some money left, and it’s burning a hole" if found["spent"] < now["money"] else "they haven’t got that much")
    if not all(found["kept"]):
        raise ValueError(f"{now['first']} looks at the bag, and then at you, and doesn’t take it")
    p, other = village.people.get(now["id"]), village.people.get(now["other"])
    said = random.Random(f"thank you {village.seed} {number}").choice(PLEASED).format(a=now["first"])
    if p and p.alive:
        p.mood = min(100, p.mood + 6)
        resident.noticed(village, p, 3, "{me} let me choose my sweets properly")
        if other and other.alive and any(r[0] == "even" for r in now["rules"]):
            said = SHARED.format(a=p.first, b=other.first)
            village.adjust(other, p, 3)
            village.adjust(p, other, 1)
    good = book["good"] + (not now["helped"])
    if good == STAR and not now["helped"]:
        village.tell(STARRED, "village", 3, [p] if p else [])
    village.sweets = dict(book, now=dict(now, said=said, bag=bag), good=good)


def ask(village, number):
    """Whoever keeps the shop leans over, and says how many there ought to be out of one of the jars. There may be other ways of doing it."""
    look(village, number, {})
    book = _book(village)
    now = book["now"]
    if now["helped"] >= len(now["jars"]) - 1:
        raise ValueError("you’ve been told nearly all of it")
    village.sweets = dict(book, now=dict(now, helped=now["helped"] + 1))


def tally(village):
    good = _book(village)["good"]
    return good, good >= STAR


def _sentence(now, rule):
    sort, a, b, n = rule
    jar = lambda k: SWEETS[k][0][0].lower() + SWEETS[k][0][1:] if k else ""
    words = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}
    why = next((WHY[t] for t in now["traits"] if t in WHY), SAYS["total"]) if sort == "total" else SAYS[sort]
    return why.format(other=now["others"], a=jar(a), b=jar(b), n=words.get(n, "one"), rest="" if n == 7 else ", until I run out" if n < 7 else ", and then some over")


def page(village):
    book = _book(village)
    now, left = book["now"], _left(village, book)
    good, star = tally(village)
    if now:
        # The ones that you're told about are the ones that aren't empty, to begin with.
        order = sorted(now["jars"], key=lambda k: (-now["fits"][k] * SWEETS[k][2], k))
        now = dict(number=now["number"], id=now["id"], first=now["first"], name=now["name"], money=now["money"], bag=now["bag"], said=now["said"], helped=now["helped"], told=[[k, now["fits"][k]] for k in order[:now["helped"]]],
                   rules=[_sentence(now, r) for r in now["rules"]], jars=[dict(key=k, name=SWEETS[k][0], one=SWEETS[k][1], price=SWEETS[k][2], about=list(SWEETS[k][3])) for k in now["jars"]])
    return dict(now=now, left=left, good=good, star=star, need=STAR, most=MOST, any=bool(_children(village)))
