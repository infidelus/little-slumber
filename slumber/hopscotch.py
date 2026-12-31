"""Hopscotch, on the pavement outside the school, or on the floor of the hall if it's wet.

The children have chalked it, and every one of them has made up a rule. You've got to get from the bottom to home without
breaking any. There's always a way, and it's never straight up the middle. When you've got the hang of it, one of them has a rule and
won't tell you what it is, so you have to work it out from the shouting.
"""
import random

from . import resident

DAY = 1440
A_DAY, STAR, SHOUTS, BLURT = 2, 6, 5, 3          # how many a day, how many for the star, when they're called in for tea, and when a secret comes out
WIDE, HIGH = 5, 7
LONGER, LONGEST = 9, 15                          # how many hops the quickest way has to take. Straight up is seven
YOUNGEST, OLDEST = 5, 12
COLOURS = ("pink", "yellow", "blue", "green")
# Each rule: (what they say it is, what they shout when you've broken it). {a} and {b} are whatever the rule's about.
RULES = {
    "colour": ("You can’t land on {a}. {why}", "You’re on {a}!"),
    "number": ("You can’t land on a {a}. {why}", "That’s a {a}!"),
    "parity": ("It’s got to go odd, even, odd, even.", "That’s two {odd} ones running!"),
    "twice": ("You can’t have the same colour twice running.", "That’s {a} and then {a}!"),
    "sideways": ("No going sideways. That’s what crabs do.", "You went sideways!"),
    "diagonal": ("No going cornerways. You’ll fall down the crack.", "You went cornerways!"),
    "edges": ("You can’t go right along the edge, on either side. There are crocodiles.", "Crocodile!"),
    "way": ("You can’t hop the same way twice running.", "That’s the same way as last time!"),
    "near": ("The next number can’t be more than three away.", "That’s too far! Count it!"),
    "ten": ("Two running can’t add up to more than ten. I can’t do more than ten.", "That’s more than ten!"),
    "after": ("If you’re on {a}, you’ve got to go to {b}.", "You’ve got to go to {b} after {a}!"),
    "third": ("Every third hop has got to be on {a}.", "That was a third one, and it’s not {a}!"),
}
# Why not. Nobody's asked.
WHY = {
    "pink": "It’s poorly.", "yellow": "It’s custard, and it’s hot.", "blue": "It’s the sea.", "green": "It’s where the snakes live.",
    1: "It’s only little.", 2: "It’s having a bath.", 3: "It bites.", 4: "It’s asleep.", 5: "It’s got a cold.", 6: "It’s just been painted.", 7: "It ate nine.", 8: "It’s really a snowman.", 9: "It’s not feeling well, because of seven.",
}
HUSHED = ("colour", "number", "edges", "twice", "sideways", "diagonal", "parity")      # those that can be worked out from being shouted at
SECRET = ["I’ve got a rule. I’m not saying what.", "There’s another rule. You’ll find out.", "I’ve got the best rule of all, and it’s a secret."]
NO = ["“You can’t do that!” Why not? “You just can’t.”", "“That’s against my rule!” Which rule? “My one.”", "“Wrong!” {p}’s delighted."]
OUT = "{p} can’t bear it any longer, and tells you."
DONE = ["{p} says that you can come again tomorrow.", "{p} says that you missed a line, but that it doesn’t count.", "{p} wants to see it again, and backwards.", "{p} has thought of another rule already."]
TEA = ["Somebody’s been called in for tea, and it was {p}’s chalk.", "{p}’s laughing too much to go on, and has gone in for a drink of water."]


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0), **(village.hopscotch or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(village.people.get(r["who"]) and village.people[r["who"]].alive and not village.people[r["who"]].left for r in now["rules"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def _breaks(rule, grid, path, to):
    """Whether the next hop's against a rule. A path's a list of squares, numbered along from the top left."""
    kind, a, b = rule["kind"], rule.get("a"), rule.get("b")
    colour, number = grid[to]
    if kind == "colour":
        return colour == a
    if kind == "number":
        return number == a
    if kind == "edges":
        return to % WIDE in (0, WIDE - 1)
    if kind == "third":
        return len(path) % 3 == 2 and colour != a
    if not path:
        return False
    last, across, up = path[-1], to % WIDE - path[-1] % WIDE, to // WIDE - path[-1] // WIDE
    if kind == "parity":
        return (grid[last][1] - number) % 2 == 0
    if kind == "twice":
        return grid[last][0] == colour
    if kind == "sideways":
        return not up
    if kind == "diagonal":
        return bool(up and across)
    if kind == "way":
        return len(path) > 1 and (across, up) == (last % WIDE - path[-2] % WIDE, last // WIDE - path[-2] // WIDE)
    if kind == "near":
        return abs(grid[last][1] - number) > 3
    if kind == "ten":
        return grid[last][1] + number > 10
    return grid[last][0] == a and colour != b


def _next_to(path):
    """Where you could get to in one hop, whether you're allowed to or not."""
    if not path:
        return list(range((HIGH - 1) * WIDE, HIGH * WIDE))
    x, y = path[-1] % WIDE, path[-1] // WIDE
    return [j * WIDE + i for j in range(max(0, y - 1), min(HIGH, y + 2)) for i in range(max(0, x - 1), min(WIDE, x + 2)) if j * WIDE + i not in path]


def _quickest(grid, rules):
    """The shortest way home, or None. What you can do next only depends on the last two squares, and how many hops it's been."""
    seen, paths = set(), [[]]
    while paths:
        further = []
        for path in paths:
            for to in _next_to(path):
                if any(_breaks(rule, grid, path, to) for rule in rules):
                    continue
                key = (to, path[-1] if path else -1, len(path) % 3)
                if key in seen:
                    continue
                seen.add(key)
                if to < WIDE:
                    return [*path, to]
                further.append([*path, to])
        paths = further
    return None


def _make_up(dice, kind):
    if kind in ("colour", "third"):
        return dict(kind=kind, a=dice.choice(COLOURS))
    if kind == "number":
        return dict(kind=kind, a=dice.randint(1, 9))
    if kind == "after":
        return dict(kind=kind, **dict(zip("ab", dice.sample(COLOURS, 2))))
    return dict(kind=kind)


def _chalk(dice, many, secret):
    """Keep rubbing it out and starting again until there's a way home, but not an easy one."""
    while True:
        grid = [[dice.choice(COLOURS), dice.randint(1, 9)] for _ in range(WIDE * HIGH)]
        hushed = dice.choice(HUSHED) if secret else None
        kinds = dice.sample([k for k in RULES if k != hushed], many)
        rules = [_make_up(dice, k) for k in kinds] + ([dict(_make_up(dice, hushed), secret=True)] if secret else [])
        way = _quickest(grid, rules)
        if not way or not LONGER <= len(way) <= LONGEST:
            continue
        # Every rule has to matter: without it, there'd be a quicker way.
        if all(len(_quickest(grid, [r for r in rules if r is not rule])) < len(way) for rule in rules):
            return grid, rules


def _players(village, dice, many):
    """The children, and if there aren't enough of them, somebody who's old enough to know better."""
    able = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.left or p.you or p.guest or p.visiting) and p.age(village.today()) >= YOUNGEST]
    young, old = ([p for p in able if (p.age(village.today()) <= OLDEST) == want] for want in (True, False))
    dice.shuffle(young)
    dice.shuffle(old)
    return (young + old)[:many]


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("you haven’t finished this one")
    if _more(village, book) <= 0:
        raise ValueError("they’ve run out of chalk")
    dice = random.Random(f"hopscotch {village.seed} {book['number']}")
    many, secret = [(2, False), (2, False), (3, False), (2, True)][min(book["good"], 3)] if book["good"] < 5 else (3, True)
    grid, rules = _chalk(dice, many, secret)
    for rule, p in zip(rules, _players(village, dice, len(rules))):
        rule["who"] = p.id
    village.hopscotch = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                             now=dict(day=day, number=book["number"], grid=grid, rules=rules, path=[], shouts=[], out=False, inside=village.sky() in ("rain", "drizzle", "storm", "snow"), over=False, right=False))


def _going(village, number):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("somebody’s rubbed that one out")
    return book, dict(now)


def hop(village, number, to):
    """One hop. A number is a square, and "home" is home."""
    book, now = _going(village, number)
    path = now["path"]
    if to == "home":
        if not path or path[-1] >= WIDE:
            raise ValueError("you can only get home from the top row")
        now.update(over=True, right=True)
        book["good"] += 1
        for who in sorted({r["who"] for r in now["rules"]}):
            resident.noticed(village, village.people[who], 3, "{me} did the hopscotch by the proper rules")
        if book["good"] == STAR:
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'Somebody'} has got home at hopscotch six times, by everybody’s rules. The rules are being looked into.", "village", 3, [me] if me else [])
    else:
        if type(to) is not int or not 0 <= to < WIDE * HIGH:
            raise ValueError("that isn’t a square")
        if to in path:
            raise ValueError("you’ve been on that one. Everybody knows you can’t go on the same one twice")
        if to not in _next_to(path):
            raise ValueError("that’s too far to hop" if path else "you’ve got to start on the bottom row")
        # If you've broken two, you'll hear about the one that you'd been told about.
        broken = next((n for n, rule in enumerate(now["rules"]) if _breaks(rule, now["grid"], path, to)), None)
        if broken is None:
            now["path"] = [*path, to]
        else:
            now["shouts"] = [*now["shouts"], dict(rule=broken, at=path[-1] if path else None, to=to)]
            if now["rules"][broken].get("secret") and sum(s["rule"] == broken for s in now["shouts"]) >= BLURT:
                now["out"] = True
            if len(now["shouts"]) >= SHOUTS:
                now["over"] = True
    book["now"] = now
    village.hopscotch = book


def back(village, number, far=False):
    """Hop back one, or all the way. Nobody minds that."""
    book, now = _going(village, number)
    if not now["path"]:
        raise ValueError("you haven’t set off")
    now["path"] = [] if far else now["path"][:-1]
    book["now"] = now
    village.hopscotch = book


def tally(village):
    good = _book(village)["good"]
    return good, good >= STAR


def _said(rule, which):
    a = rule.get("a")
    return RULES[rule["kind"]][which].format(a=a, b=rule.get("b"), why=WHY.get(a, ""), odd="{odd}")


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        rules, people, dice = [], village.people, random.Random(f"what they said {village.seed} {now['number']}")
        for rule in now["rules"]:
            p = people[rule["who"]]
            hidden = bool(rule.get("secret")) and not (now["out"] or now["over"])
            rules.append(dict(id=p.id, first=p.first, name=p.name, age=p.age(village.today()), secret=hidden, says=dice.choice(SECRET) if hidden else _said(rule, 0)))
        shouts = []
        for n, shout in enumerate(now["shouts"]):
            rule, (colour, number) = now["rules"][shout["rule"]], now["grid"][shout["to"]]
            first = people[rule["who"]].first
            if rule.get("secret") and sum(s["rule"] == shout["rule"] for s in now["shouts"][:n + 1]) <= BLURT:
                text = NO[(n + now["number"]) % len(NO)].format(p=first)
                if sum(s["rule"] == shout["rule"] for s in now["shouts"][:n + 1]) == BLURT:
                    text += " " + OUT.format(p=first)
            else:
                text = "“" + _said({**rule, "a": colour} if rule["kind"] == "twice" else rule, 1).replace("{odd}", "odd" if number % 2 else "even") + "”"
            shouts.append(dict(at=shout["at"], to=shout["to"], id=rule["who"], first=first, text=text, secret=bool(rule.get("secret"))))
        shown = dict(number=now["number"], grid=now["grid"], rules=rules, path=now["path"], next=[] if now["over"] else _next_to(now["path"]), shouts=shouts, inside=now["inside"], over=now["over"], right=now["right"])
        if now["over"]:
            shown["way"] = _quickest(now["grid"], now["rules"])
            shown["end"] = dice.choice(DONE if now["right"] else TEA).format(p=people[dice.choice(now["rules"])["who"]].first)
    good, star = tally(village)
    return dict(now=shown, more=_more(village, book), good=good, star=star, need=STAR, shouts=SHOUTS, wide=WIDE, high=HIGH, dark=village.is_dark())
