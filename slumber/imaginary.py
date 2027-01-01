"""Imaginary friends, and a tea party that they've all come to.

Everybody in the village had one once, and the children have still got theirs. They're no trouble, but you can't see them, and they do
like a chair each. At a tea party there's one chair that's really empty. The child who's giving it will tell you who's next to whom,
and it's all true, and there's only ever one chair that it could be.
"""
import random
from itertools import permutations

from . import resident

DAY = 1440
A_DAY, STAR, GOES, MAX = 3, 5, 2, 400                  # parties in a day, how many straight off for the star, and how many people you can sit on
TABLES = [(6, 2, 3), (8, 3, 4), (8, 2, 5)]           # chairs, who you can see (the child's one of them), and who you can't
NAMES = ["Mr Pockets", "Mrs Biscuit", "Gerald", "Captain Moth", "Big Susan", "the Admiral", "Nobby Underbed", "Lady Custard", "Keith", "Doctor Plum", "Tiny", "Mr Wobble", "Professor Sock", "Auntie Knees", "Colin the Second", "Sir Gravy",
         "Pip", "Old Trevor", "Miss Button", "Mr Nobody", "Brenda", "the Duke of Stairs", "Hoppy", "Uncle Shed", "Ferdinand", "Mrs Wednesday", "Little Norman", "the Conductor", "Agnes", "Mr Teeth", "Flump", "Inspector Jam", "Dolores",
         "the Man from the Airing Cupboard", "Bartholomew", "Spud", "Miss Elbow", "Good Graham", "Bad Graham", "Empress Linda"]
KINDS = {
    "dragon": "a dragon, but only a beginner", "rabbit": "a rabbit, and a good deal taller than you’d think", "ghost": "a ghost in wellingtons", "lion": "a lion who’s given it up", "cloud": "a cloud with a face",
    "knight": "a knight who can’t get the helmet off", "snail": "a snail, and in no hurry", "octopus": "an octopus, so mind the cups", "moon": "the moon, on its day off", "monster": "a monster from under the bed, out for some air",
    "clerk": "just a man, with a briefcase", "penguin": "a penguin who’s on the way to something",
}
HABITS = ["is frightened of spoons", "broke the vase", "doesn’t believe in Tuesdays", "has eaten all the crusts", "once met a bus", "can only be seen from the left", "is two hundred, and a half", "knows what the cat’s thinking",
          "isn’t allowed in the bath any more", "was the one who drew on the wall", "has been to the moon, and says it’s shut", "doesn’t like it when people whistle", "can go through doors, but only if they’re open", "is very good at hiding",
          "has got a job, and won’t say what", "says that it’s always somebody else’s turn", "has never once been wrong about biscuits"]
TOYS = {"bear": "the bear", "saucepan": "the saucepan", "robot": "the robot", "dinosaur": "the dinosaur", "sock": "the sock"}
SAYS = {
    "next": ["{a} is next to {b}.", "{b} is next to {a}.", "{a} wanted to sit by {b}, so {a} is."],
    "apart": ["{a} isn’t next to {b}, because of last time.", "{a} won’t sit next to {b}.", "I didn’t put {a} next to {b}. They giggle."],
    "facing": ["{a} is right across the table from {b}.", "{b} is right across the table from {a}."],
    "gap": ["There’s just one chair between {a} and {b}.", "{a} and {b} have got one chair between them."],
    "room": ["There’s room next to {a}.", "You could sit next to {a}."],
    "full": ["You can’t sit next to {a}. There isn’t any room.", "There’s somebody on both sides of {a}."],
}
RIGHT = ["“That’s yours,” says {h}. “I saved it.”", "“Nobody’s sitting there,” says {h}. “Not even a pretend one.”", "“Do you want real tea or proper tea?” says {h}."]
WRONG = ["“You’re sitting on {f}!” says {h}.", "“That’s {f}’s chair,” says {h}. “Get up!”", "“{F} says ow,” says {h}."]
LOST = ["“I’ll just show you,” says {h}, and does.", "“Grown-ups never look properly,” says {h}."]


def friend(village, p):
    """Who it is, or was. It's the same one for as long as they live."""
    n, dice = int(p.id[1:]), random.Random(f"imaginary {village.seed} {p.id}")
    return dict(of=p.id, name=NAMES[(n * 7 + village.seed) % len(NAMES)], kind=list(KINDS)[(n * 5 + village.seed) % len(KINDS)], shade=dice.randrange(6), hat=dice.randrange(5), habit=dice.choice(HABITS))


def _still(village, p):
    return 2 < p.age(village.today()) < 11


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, first=0, met=[]), **(village.imagined or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(i in village.people for i in now["of"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def fits(clue, at, chairs):
    """Is it true? "at" says which chair everybody's in, and "" is the empty one."""
    kind, a, b = clue
    away = lambda x, y: min((at[x] - at[y]) % chairs, (at[y] - at[x]) % chairs)
    if kind in ("room", "full"):
        return (away(a, "") == 1) == (kind == "room")
    return {"next": away(a, b) == 1, "apart": away(a, b) != 1, "facing": away(a, b) == chairs // 2, "gap": away(a, b) == 2}[kind]


def _ways(seen, unseen, chairs):
    free = [c for c in range(chairs) if c not in seen.values()]
    return [dict(seen, **dict(zip(unseen + [""], way))) for way in permutations(free)]


def _set_out(dice, chairs, seen, unseen):
    """Somebody in every chair but one, and just enough said about it that there's only one chair it could be."""
    while True:
        spots = list(range(1, chairs))
        dice.shuffle(spots)
        shown = dict(zip(seen, [0] + spots))                                   # the child's always at the head of the table
        ways = _ways(shown, unseen, chairs)
        at, everybody = dice.choice(ways), seen + unseen
        pairs = [(a, b) for i, a in enumerate(everybody) for b in everybody[i + 1:] if b in unseen]
        true = [c for c in [(kind, a, b) for a, b in pairs for kind in ("next", "apart", "facing", "gap")] + [(kind, a, "") for a in everybody for kind in ("room", "full")] if fits(c, at, chairs)]
        dice.shuffle(true)
        true.sort(key=lambda c: c[0] in ("room", "full") and c[1] in seen)        # telling you about the chair next to somebody you can see is nearly cheating
        said, left = [], ways
        for c in true:
            fewer = [w for w in left if fits(c, w, chairs)]
            if len(fewer) < len(left):
                said, left = said + [c], fewer
            if len({w[""] for w in left}) == 1:
                break
        for c in list(said):                                                        # and nothing that you could do without
            rest = [d for d in said if d != c]
            if len({w[""] for w in ways if all(fits(d, w, chairs) for d in rest)}) == 1:
                said = rest
        if len({w[""] for w in ways if all(fits(c, w, chairs) for c in said)}) == 1 and 3 <= len(said) <= 7 and all(any(n in c for c in said) for n in unseen[:2]):
            dice.shuffle(said)
            return shown, at, said


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("there’s a party going on already")
    if _more(village, book) <= 0:
        raise ValueError("there isn’t any more pretend cake")
    dice = random.Random(f"tea party {village.seed} {book['number']}")
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.left or p.you or p.guest or p.visiting) and p.age(village.today()) > 2]
    small, big = [p for p in folk if _still(village, p)], [p for p in folk if not _still(village, p)]
    if len(folk) < 6:
        raise ValueError("there aren’t enough people for a party")
    dice.shuffle(small)
    dice.shuffle(big)
    last = book["now"]["host"] if book["now"] else ""
    host = next((p for p in small if p.id != last), (small or big)[0])           # a different child each time, if there is one
    chairs, shown, hidden = TABLES[(book["today"] if book["day"] == day else 0) % len(TABLES)]
    of, used = [], set()
    for p in [host] + sorted([q for q in small + big if q is not host], key=lambda q: q.id in book["met"]):      # the ones you haven't met come first
        f = friend(village, p)
        if not {f["name"], f["kind"]} & used and len(of) < hidden:               # no two alike
            of.append(p.id)
            used |= {f["name"], f["kind"]}
    toys = dice.sample(list(TOYS), shown - 1)
    seen, at, said = _set_out(dice, chairs, ["me", *toys], list(of))
    words = lambda who: "me" if who == "me" else TOYS[who] if who in TOYS else friend(village, village.people[who])["name"]
    lines = []
    for kind, a, b in said:
        ways = SAYS[kind]
        if "me" in (a, b):
            a, b = [x for x in (a, b) if x != "me"][0] if b else "", "me"
            line = {"next": "{a} is next to me.", "apart": "{a} isn’t next to me, and I did ask.", "facing": "{a} is right across the table from me.", "gap": "There’s one chair between me and {a}.", "room": "There’s room next to me.", "full": "There isn’t any room next to me."}[kind]
        else:
            line = dice.choice(ways)
        line = line.format(a=words(a) if a else "", b=words(b) if b else "")
        lines.append(line[0].upper() + line[1:])
    village.imagined = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                            now=dict(day=day, number=book["number"], host=host.id, chairs=chairs, seen=seen, of=of, at={k or "free": c for k, c in at.items()}, lines=lines, sat=[], over=False, won=False))


def sit(village, number, chair):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("the party’s over")
    if type(chair) is not int or not 0 <= chair < now["chairs"] or chair in now["seen"].values() or chair in now["sat"]:
        raise ValueError("there’s somebody in that one")
    now = dict(now)
    if chair == now["at"]["free"]:
        now.update(over=True, won=True)
        book["good"] += 1
        if not now["sat"]:
            book["first"] += 1
            if book["first"] == STAR:
                me = resident.you(village) if village.you else None
                village.tell(f"{me.name if me else 'Somebody'} has been to five tea parties without sitting on anybody. All of them have said how nice it was, as far as anybody can tell.", "village", 3, [me] if me else [])
    else:
        now["sat"] = [*now["sat"], chair]
        now["over"] = len(now["sat"]) >= GOES
    if now["over"]:
        book["met"] = ([i for i in book["met"] if i not in now["of"]] + now["of"])[-MAX:]
    village.imagined = dict(book, now=now)


def tally(village):
    book = _book(village)
    return book["good"], book["first"] >= STAR


def known(village, p):
    """For their own page, but only once you've been introduced."""
    return dict(friend(village, p), still=_still(village, p)) if p.id in _book(village)["met"] else None


def _shown(village, pid, pictures):
    p = village.people[pid]
    f = friend(village, p)
    about = dict(of=p.id, whose=p.name, name=f["name"], still=_still(village, p), here=bool(p.alive and not p.left))
    return dict(about, kind=f["kind"], shade=f["shade"], hat=f["hat"], what=KINDS[f["kind"]], habit=f["habit"]) if pictures else about


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        dice = random.Random(f"sat {village.seed} {now['number']} {len(now['sat'])}")
        host, said = village.people[now["host"]], ""
        sat = next((i for i, c in now["at"].items() if now["sat"] and c == now["sat"][-1]), "")
        name = friend(village, village.people[sat])["name"] if sat else ""
        if now["won"]:
            said = dice.choice(RIGHT).format(h=host.first)
        elif now["sat"]:
            said = dice.choice(WRONG).format(h=host.first, f=name, F=name[:1].upper() + name[1:])
            if now["over"]:
                said += " " + dice.choice(LOST).format(h=host.first)
        here = {str(c): i for i, c in now["at"].items() if i in now["of"] and (now["over"] or c in now["sat"])}
        shown = dict(number=now["number"], chairs=now["chairs"], host=dict(id=host.id, name=host.name, first=host.first), seen=now["seen"], friends=[_shown(village, i, now["over"] or i in here.values()) for i in now["of"]], lines=now["lines"], sat=now["sat"],
                     here=here, over=now["over"], won=now["won"], left=GOES - len(now["sat"]), free=now["at"]["free"] if now["over"] else None, said=said)
    good, star = tally(village)
    met = [_shown(village, i, True) for i in book["met"] if i in village.people][::-1][:60]
    return dict(now=shown, more=_more(village, book), good=good, first=book["first"], star=star, need=STAR, met=met, toys=TOYS)
