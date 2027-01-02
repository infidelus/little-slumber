"""
Reading the tea leaves.

Somebody has finished their tea, and would like to know what's in the cup. You turn it round
until it looks like something, and then you tell them what it means. There are always two
ways of putting it. Then they go home, and by teatime tomorrow it's come true, mostly because
they've made sure of it.

The leaves really are in the shape of something. If you can see what it is, then they'll see
it too, and they'll believe every word. If you can't, then it depends on who they are.
"""
import math
import random

from . import resident

DAY = 1440
STAR = 5
CUPS = 3                                    # how many in a day
HAD = 12
KEPT = 8
DUE = 17 * 60                               # teatime
LEAVES, STRAY = 2.6, 24                      # for every square of the picture, and how many have gone astray
# What they look like, before anybody has turned the cup.
SHAPES = dict(
    boat="""......#......
......##.....
......###....
......####...
......#####..
......######.
......#......
......#......
#############
.###########.
..#########..
...#######...""",
    fish="""..####......#
.######....##
##.#####..###
########.###.
###########..
########.###.
########..###
.######....##
..####......#""",
    bird="""..##.........
.####........
#####........
..####.....##
...#####.####
...#########.
....#######..
.....####....
......##.....
.....#..#....
.....#..#....""",
    heart=""".###.....###.
#####...#####
######.######
#############
#############
.###########.
..#########..
...#######...
....#####....
.....###.....
......#......""",
    key=""".............
.###.........
##.##........
#...#########
#...#########
##.##...#..#.
.###....#..#.
........#..#.""",
    ladder="""..#......#...
..#......#...
..########...
..#......#...
..#......#...
..########...
..#......#...
..#......#...
..########...
..#......#...
..#......#...
..########...
..#......#...""",
    tree="""....#####....
..#########..
.###########.
#############
#############
.###########.
..#########..
.....###.....
.....###.....
.....###.....
.....###.....
....#####....""",
    cat="""##.........##
###.......###
####.....####
#############
###..###..###
###..###..###
#############
######.######
.####...####.
..#########..
...#######...""",
    hat="""...#######...
...#######...
...#######...
...#######...
...#######...
...#######...
...#######...
#############
#############""",
    star="""......#......
......#......
.....###.....
.....###.....
#############
.###########.
..#########..
...#######...
...#######...
..####.####..
..##.....##..
.#.........#.""",
    bell=""".....###.....
...#######...
..#########..
..#########..
..#########..
..#########..
..#########..
.###########.
#############
.............
.............
.....###.....
.....###.....""",
    snake=""".####........
######.......
##..##.......
....##...###.
...##...##.##
..##...##..##
..##..##...##
..##.##....##
...###.....##
..........##.
.........##..
........##...""",
)
# What each of them is called, and the two things that it might mean. Each is what you say, what came of it, and how much better it made them like {b}.
SIGNS = dict(
    boat=("a boat", [("You’re going on a journey.", "{a} got on the number 12, went all the way round, and came home again, and says that it was a journey.", 0), ("Mind the water.", "{a} went the long way round the pond, all day, and trod in a bird bath.", 0)]),
    fish=("a fish", [("There’s a surprise coming, and it’s a wet one.", "{a} went fishing, to get it over with, and caught a boot. It fits.", 0), ("Somebody’s been telling you a tall story.", "{a} asked {b} whether it had really been that big. It hadn’t. They’ve both laughed about it.", 6)]),
    bird=("a bird", [("There’s news on the way.", "{a} stood at the gate and waited for the post. It was a catalogue. {a} has ordered something out of it.", 0), ("Somebody’s watching you.", "{a} kept the curtains shut until dinner time. It was a robin.", 0)]),
    heart=("a heart", [("Somebody thinks more of you than they’ve said.", "{a} decided that it was {b}, and took a cake round. It hadn’t been {b}, but it is now.", 9), ("There’s somebody you ought to say sorry to.", "{a} said sorry to {b}, who hadn’t known that there was anything the matter. There was a good deal the matter. They had it all out, and then some soup.", 10)]),
    key=("a key", [("Something that you’ve lost is going to turn up.", "{a} turned out every drawer in the house, and found eleven pounds, a tooth and the other glove.", 0), ("There’s a door that you ought to have locked.", "{a} got up twice in the night to lock the shed, and the second time was still in it.", 0)]),
    ladder=("a ladder", [("You’re going up in the world.", "{a} got up on the roof to see what it was like, and had to be fetched down by {b}.", 6), ("Don’t walk under anything.", "{a} walked down the middle of the road all day. The milk float was eleven minutes late.", 0)]),
    tree=("a tree", [("Something that you’ve started is going to grow.", "{a} has planted an apple pip by the front door, and put a fence round it.", 0), ("You should see more of your family.", "{a} rang up a cousin, who’s very well, and who talked for two hours.", 0)]),
    cat=("a cat", [("Somebody’s going to want something from you.", "{a} said yes to the first person who asked, and is now the treasurer of something.", 0), ("There’s somebody who isn’t telling you everything.", "{a} asked {b} straight out, and now knows a great deal about {b}’s knees.", 4)]),
    hat=("a hat", [("You’re going to have an important visitor.", "{a} got out the good cups, and waited. {b} came round to borrow some sugar, and was given a scone and called “Your Worship”.", 8), ("People don’t know the real you.", "{a} went about in somebody else’s hat, and heard what people really think of {a}. It was mostly nice.", 0)]),
    star=("a star", [("Tomorrow’s your lucky day.", "{a} bought a raffle ticket, won a tin of peaches, and has told everybody.", 0), ("You’re hoping for too much.", "{a} expected nothing at all, and had a lovely day.", 0)]),
    bell=("a bell", [("There’s going to be a wedding.", "{a} has bought a hat for it. Nobody knows whose it is, and everybody’s been looking at everybody else.", 0), ("It’s going to be loud, and it’s going to be early.", "{a} went to bed in ear plugs, and missed the milk, the post, and {b}, who’d come round with a cake. {b} came back.", 5)]),
    snake=("a snake", [("Somebody isn’t quite what they seem.", "{a} looked very hard at everybody in the shop. {b} turns out to have had a beard since March.", 2), ("Tread carefully.", "{a} trod so carefully that it took until noon to get to the shop, and it was shut for lunch.", 0)]),
)
# These people will believe anything.
TRUSTING = ("chatty", "nosy", "kind", "shy", "dreamy", "daring", "nightowl")
SAME = ["“So it is!” says {a}. “I can see it now.”", "{a} looks in the cup, and then at you, and then in the cup.", "“That’s just what I thought,” says {a}, who hadn’t thought anything."]
NODS = ["{a} can’t see it, but would rather not say so. “If that’s what it is, then that’s what it is.”", "{a} turns the cup right round, and then goes round the other side. “If you say so.”"]
DOUBTS = ["“It looks more like {real} to me,” says {a}.", "“That’s {real},” says {a}. “Anybody can see that that’s {real}.”"]
NOTHING = ["Nothing happened to {a} at all, and {a} has been round to tell you.", "{a} says that it was only tea.", "{a} had forgotten all about it."]


def leaves(seed, number, sign):
    """Where all the leaves have stuck, on a cup that's a thousand across each way from the middle. Each is across, down and which way it's lying."""
    dice = random.Random(f"leaves {seed} {number}")
    rows = SHAPES[sign].split("\n")
    spots = [(x - 6, y - (len(rows) - 1) / 2) for y, row in enumerate(rows) for x, mark in enumerate(row) if mark == "#"]
    # Never the right way up to begin with.
    turn, found = math.radians(30 * dice.randint(2, 10)), []
    for n in range(round(len(spots) * LEAVES)):
        x, y = spots[n % len(spots)]
        x, y = (x + dice.uniform(-.36, .36)) * 92, (y + dice.uniform(-.36, .36)) * 92
        found.append((x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)))
    for _ in range(STRAY):
        far, way = 900 * math.sqrt(dice.random()), dice.uniform(0, 2 * math.pi)
        found.append((far * math.cos(way), far * math.sin(way)))
    dice.shuffle(found)
    return [[round(x), round(y), dice.randrange(180)] for x, y in found]


def _book(village):
    return dict(dict(now=None, number=0, true=0, day=-1, cups=0, had=[], seen=[], waiting=[], past=[]), **(village.tealeaves or {}))


def _drinkers(village, had):
    today = village.today()
    people = sorted((p for p in village.living() if p.age(today) >= 16 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    return [p for p in people if p.id not in had] or people


def _left(village, book):
    return CUPS - (book["cups"] if book["day"] == village.minute // DAY else 0)


def pour(village):
    book = _book(village)
    if book["now"] and not book["now"]["said"]:
        raise ValueError("somebody’s waiting to hear about the last one")
    if _left(village, book) < 1:
        raise ValueError("there’s no more tea in the pot until tomorrow")
    people = _drinkers(village, book["had"])
    if len(people) < 2:
        raise ValueError("nobody has come in for any tea")
    dice = random.Random(f"tea leaves {village.seed} {book['number']}")
    p = dice.choice(people)
    sign = dice.choice([s for s in SIGNS if s not in book["seen"]])
    choices = dice.sample([s for s in SIGNS if s != sign], 4) + [sign]
    dice.shuffle(choices)
    today = village.minute // DAY
    village.tealeaves = dict(book, number=book["number"] + 1, day=today, cups=CUPS - _left(village, book) + 1, had=[*book["had"], p.id][-HAD:], seen=[*book["seen"], sign][-7:],
                             now=dict(number=book["number"], id=p.id, first=p.first, name=p.name, sign=sign, choices=choices, saw=None, way=None, said=""))


def read(village, number, sign, way):
    """Tell them what it is, and which of the two things it means."""
    book = _book(village)
    now = book["now"]
    if not now or type(number) is not int or number != now["number"] or now["said"]:
        raise ValueError("the cup’s been washed up")
    if type(sign) is not str or sign not in now["choices"] or type(way) is not int or way not in (0, 1):
        raise ValueError("it doesn’t look like that from any side")
    p = village.people.get(now["id"])
    dice = random.Random(f"reading {village.seed} {number} {sign} {way}")
    right = sign == now["sign"]
    trusting = sum(t in TRUSTING for t in p.traits) if p else 0
    believes = right or dice.random() < (.15, .5, .85)[trusting]
    said = dice.choice(SAME if right else NODS if believes else DOUBTS).format(a=now["first"], real=SIGNS[now["sign"]][0])
    waiting = dict(id=now["id"], first=now["first"], name=now["name"], sign=sign, way=way, believes=believes, due=(village.minute // DAY + 1) * DAY + DUE)
    if p and p.alive:
        resident.noticed(village, p, 3, "{me} read my tea leaves")
    village.tealeaves = dict(book, now=dict(now, saw=sign, way=way, said=said), waiting=[*book["waiting"], waiting])


def watch(village):
    """Called every ten minutes, to see whether it's come true yet."""
    if not (village.tealeaves or {}).get("waiting"):
        return
    book = _book(village)
    due = [w for w in book["waiting"] if w["due"] <= village.minute]
    if not due:
        return
    past, true = list(book["past"]), book["true"]
    for w in due:
        p = village.people.get(w["id"])
        if not p or not p.alive:
            continue
        dice = random.Random(f"came true {village.seed} {w['id']} {w['due']}")
        if not w["believes"]:
            past.append(dict(id=w["id"], first=w["first"], name=w["name"], sign=w["sign"], way=w["way"], true=False, text=dice.choice(NOTHING).format(a=w["first"]), day=w["due"] // DAY))
            continue
        _, came, much = SIGNS[w["sign"]][1][w["way"]]
        # Somebody that they know, and aren't related to. Best of all is somebody that they could be getting on with better.
        others = sorted((o for o in _drinkers(village, [p.id]) if o is not p and not village.related(p, o)), key=lambda o: (abs(p.relations.get(o.id, 0) - 10), o.id))[:6]
        if not others:
            continue
        b = dice.choice(others)
        text = came.format(a=p.first, b=b.first)
        if much:
            village.adjust(p, b, much)
            village.adjust(b, p, much)
        p.mood = max(0, min(100, p.mood + 6))
        true += 1
        past.append(dict(id=p.id, first=p.first, name=p.name, sign=w["sign"], way=w["way"], true=True, text=text, day=w["due"] // DAY))
        village.tell(text, "village", 1, [p, b] if "{b}" in came else [p])
        if true == STAR:
            village.tell("Five sets of tea leaves have come true. People have begun to leave their cups on your doorstep.", "village", 3, [])
    village.tealeaves = dict(book, waiting=[w for w in book["waiting"] if w not in due], past=past[-KEPT:], true=true)


def tally(village):
    book = _book(village)
    return book["true"], book["true"] >= STAR


def page(village):
    book = _book(village)
    true, star = tally(village)
    now, today = book["now"], village.minute // DAY
    if now:
        shown = {k: now[k] for k in ("number", "id", "first", "name", "choices", "saw", "way", "said")}
        now = dict(shown, leaves=leaves(village.seed, now["number"], now["sign"]), real=now["sign"] if now["said"] else None)
    return dict(now=now, true=true, star=star, need=STAR, left=_left(village, book), signs={k: dict(name=v[0], says=[w[0] for w in v[1]]) for k, v in SIGNS.items()},
                waiting=[dict(id=w["id"], first=w["first"], name=w["name"], sign=w["sign"], says=SIGNS[w["sign"]][1][w["way"]][0], tomorrow=w["due"] // DAY > today) for w in book["waiting"]],
                past=[dict(past, says=SIGNS[past["sign"]][1][past["way"]][0]) for past in reversed(book["past"])])
