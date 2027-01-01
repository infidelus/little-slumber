"""
The tooth fairy.

Somebody of about seven has lost a tooth, and it's under the pillow. Their mum or their dad
always wakes them up, so you've been asked. It's dark, and some of the floorboards creak. You
can't see which, but you can feel it: every board that you stand on gives a bit for each loose
one next to it, corners as well. So you can work it out, and there's never any need to guess,
because every floor in here has been walked across first by something that doesn't.

Where the loose boards are never goes to the browser, unless you've trodden on them.
"""
import random

from . import resident

STAR = 5
WAKES = 3                                  # how many creaks it takes
AGES = (5, 11)
HAD = 6                                    # how many teeth ago somebody can lose another one
# How wide, how long, how many loose boards, and how many toys have been left out. They get harder.
ROOMS = [(5, 6, 8, 2), (6, 7, 13, 3), (6, 8, 16, 3)]
TOYS = ["duck", "bricks", "train", "bear", "ball"]
# What the child has written, on the paper that the tooth is wrapped up in. It depends on what they're like.
NOTES = dict(
    chatty="Dear Tooth Fairy, this is my tooth. It came out in a toffee, and I nearly swallowed it, and then I didn’t, and then there was a bit more but I have run out of paper.", nosy="Dear Tooth Fairy, what do you do with them all? Please answer properly.",
    kind="Dear Tooth Fairy, you can have this one for nothing if you are short.", grumpy="Dear Tooth Fairy, it HURT.", shy="Dear Tooth Fairy, sorry to bother you. It’s only a small one.", proud="Dear Tooth Fairy, I think you will find that this is one of the best you have had.",
    dreamy="Dear Tooth Fairy, I meant to put the tooth in with this. I think I have.", tidy="Dear Tooth Fairy, I have cleaned it. Please wipe your feet.", daring="Dear Tooth Fairy, I did it with a door.", honest="Dear Tooth Fairy, I have to tell you that I didn’t always brush this one.",
    early="Dear Tooth Fairy, there is another one coming out on Thursday. Please make a note of it.", nightowl="Dear Tooth Fairy, I will be awake, so you needn’t creep.",
)
# What they say when the floor creaks for the second time. They're still asleep, but only just.
TALKS = dict(
    chatty="and another thing", nosy="who’s that", kind="you can share my blanket", grumpy="go away", shy="I’m not here", proud="and the winner is", dreamy="the cows are on the roof", tidy="not on the carpet",
    daring="I’m going to jump", honest="it was me", early="is it morning", nightowl="I’m not even tired",
)
# And then they wake up.
WAKE = dict(
    chatty="“You’re not the tooth fairy! Are you the tooth fairy? Where are your wings? I’ve got a wobbly one on the other side as well, look.”", nosy="“What are you doing? Why are you doing it in your socks?”", kind="“Are you lost? You can sleep on the floor, if you like.”",
    grumpy="“MUM!”", shy="{a} has gone right under the blankets, and a hand has come out and turned the light on.", proud="“You may approach,” says {a}. It’s all rather spoilt now.", dreamy="“Oh good, it’s you,” says {a}, who’ll think that it was a dream. But you can’t very well go on.",
    tidy="“You’ve moved my duck,” says {a}.", daring="“Is it burglars?” says {a}, and sounds very hopeful.", honest="“You haven’t got any wings,” says {a}.", early="“Is it morning?” says {a}, and is already putting a sock on.", nightowl="“I told you that I’d be awake,” says {a}.",
)
# What you can leave, and what the child makes of it in the morning.
LEAVES = dict(
    coin=("A shiny coin", ["{a} found a coin under the pillow, and has bitten it, with what’s left.", "{a} found a coin under the pillow, and wants to know what a whole set would fetch.", "{a} found a coin under the pillow, and has gone straight round to the shop with it."]),
    letter=("A very small letter", ["{a} had a letter from the tooth fairy, in writing so small that the whole family has had a go at it.", "{a} had a letter from the tooth fairy, and has written back. It’s four pages.", "{a} had a letter from the tooth fairy, and says that the spelling isn’t up to much."]),
    receipt=("A receipt, for one tooth", ["{a} found a receipt under the pillow, for one tooth, slightly used. It’s been put in a frame.", "{a} found a receipt under the pillow, and has taken it to school, to show that it’s all above board.", "{a} found a receipt under the pillow. “At last,” said {a}, “somebody’s doing it properly.”"]),
)


def _book(village):
    return dict(dict(now=None, number=0, good=0, woken=0, had=[]), **(village.tooth or {}))


def around(wide, high, k):
    """The boards that touch this one, corners and all."""
    x, y = k % wide, k // wide
    return [b * wide + a for b in range(max(0, y - 1), min(high, y + 2)) for a in range(max(0, x - 1), min(wide, x + 2)) if (a, b) != (x, y)]


def gives(floor, k):
    """How much a board gives, which is how many loose ones there are next to it."""
    return sum(n in floor["loose"] for n in around(floor["wide"], floor["high"], k))


def walk(floor, known=()):
    """Get from the door to the bed without ever guessing. It says which boards it trod on, and which it knew to be loose, or nothing if it can't be done."""
    wide, high, blocked = floor["wide"], floor["high"], set(floor["toys"])
    safe, loose = [floor["door"]], set(known)
    while floor["bed"] not in safe:
        rules = []
        for k in safe:
            near = [n for n in around(wide, high, k) if n not in blocked]
            unsure = frozenset(n for n in near if n not in safe and n not in loose)
            if unsure:
                rules.append((unsure, gives(floor, k) - sum(n in loose for n in near)))
        # If everything that one board can feel is felt by another one as well, then whatever is left over belongs to the rest.
        rules += [(big - small, much - little) for big, much in rules for small, little in rules if small < big]
        clear = sorted({n for unsure, much in rules if much == 0 for n in unsure})
        bad = {n for unsure, much in rules if much == len(unsure) for n in unsure}
        if not clear and bad <= loose:
            return None
        safe, loose = safe + clear, loose | bad
    return safe, loose


def _blunder(floor, dice):
    """Somebody who goes straight for the bed, and doesn't think about it. Do they get there?"""
    wide, high, bed = floor["wide"], floor["high"], floor["bed"]
    trod, creaked = [floor["door"]], set()
    while bed not in trod and len(creaked) < WAKES:
        could = sorted({n for k in trod for n in around(wide, high, k)} - set(trod) - creaked - set(floor["toys"]))
        k = min(could, key=lambda n: (max(abs(n % wide - bed % wide), n // wide), dice.random()))
        if k in floor["loose"]:
            creaked.add(k)
        else:
            trod.append(k)
    return bed in trod


def _floor(dice, size):
    """A floor that somebody careful can always get across, and that somebody careless can't."""
    wide, high, many, toys = size
    for go in range(3000):
        door, bed = wide * (high - 1) + dice.randrange(wide), dice.randrange(1, wide - 1)
        spare = [k for k in range(wide * high) if k not in (door, bed) and k not in around(wide, high, door)]
        picked = dice.sample(spare, many + toys)
        floor = dict(wide=wide, high=high, door=door, bed=bed, loose=sorted(picked[:many]), toys=sorted(picked[many:]), things=dice.sample(TOYS, toys))
        done = walk(floor)
        if done and (go > 2000 or len(done[1]) >= many // 2 and sum(_blunder(floor, dice) for _ in range(8)) <= 1):
            return floor
    return dict(floor, loose=[])                                               # it has never come to this


def _children(village):
    today = village.today()
    return sorted((p for p in village.living() if AGES[0] <= p.age(today) <= AGES[1] and p.home.startswith("home") and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)


def start(village):
    book, today = _book(village), village.today()
    children = _children(village)
    if not children:
        raise ValueError("everybody in the village has got all the teeth that they’re going to have")
    dice = random.Random(f"tooth {village.seed} {book['number']}")
    recent = book["had"][-min(HAD, len(children) - 1):] if len(children) > 1 else []
    p = dice.choice([c for c in children if c.id not in recent] or children)
    grown = [village.people[i] for i in p.parents if i in village.people and village.people[i].alive and village.people[i].home == p.home]
    asks = dice.choice(grown) if grown else None
    size = ROOMS[min(len(ROOMS) - 1, book["good"] // 2)]
    village.tooth = dict(book, number=book["number"] + 1, had=[*book["had"], p.id][-HAD:],
                         now=dict(_floor(dice, size), number=book["number"], id=p.id, first=p.first, name=p.name, age=p.age(today), trait=dice.choice(p.traits), asks=asks.id if asks else None, by=asks.first if asks else "",
                                  trod=[], creaked=[], noise=0, state="in", said="", left=None))
    village.tooth["now"]["trod"] = [village.tooth["now"]["door"]]


def _now(village, number, *states):
    book = _book(village)
    now = book["now"]
    if not now or type(number) is not int or number != now["number"] or now["state"] not in states:
        raise ValueError("there’s nobody in there now")
    return book, dict(now)


def tread(village, number, board):
    """Put a foot on a board. It has to be next to one that you've stood on already."""
    book, now = _now(village, number, "in")
    if type(board) is not int or not 0 <= board < now["wide"] * now["high"] or board in now["toys"]:
        raise ValueError("there isn’t room for your foot there")
    if board in now["trod"]:
        raise ValueError("you’ve been on that one. It’s quite safe")
    if board in now["creaked"]:
        raise ValueError("you know about that one")
    if not any(k in now["trod"] for k in around(now["wide"], now["high"], board)):
        raise ValueError("your legs aren’t long enough")
    if board in now["loose"]:
        now.update(creaked=[*now["creaked"], board], noise=now["noise"] + 1)
        now["said"] = f"It creaks. {now['first']} turns over, and goes back to sleep." if now["noise"] == 1 else f"It creaks. “{TALKS[now['trait']][0].upper() + TALKS[now['trait']][1:]},” says {now['first']}, who’s still asleep. Nearly." if now["noise"] < WAKES else WAKE[now["trait"]].format(a=now["first"])
        if now["noise"] >= WAKES:
            now["state"] = "awake"
            book["woken"] += 1
    else:
        now.update(trod=[*now["trod"], board], said="")
        if board == now["bed"]:
            now.update(state="tooth", said="You’ve got it. It’s wrapped up in a piece of paper, with some writing on.")
    village.tooth = dict(book, now=now)


def leave(village, number, what):
    """You've got the tooth. This is what you've left under the pillow for it. You know the way back."""
    book, now = _now(village, number, "tooth")
    if type(what) is not str or what not in LEAVES:
        raise ValueError("you’d better leave something")
    said = random.Random(f"in the morning {village.seed} {number}").choice(LEAVES[what][1]).format(a=now["first"])
    now.update(state="done", left=what, said=said)
    book["good"] += 1
    child, asks = village.people.get(now["id"]), village.people.get(now["asks"])
    if child and child.alive:
        village.tell(said, "village", 2, [child])
    if book["good"] == STAR:
        village.tell("Five teeth have gone from under five pillows, and nobody has heard a thing. It’s generally agreed that the tooth fairy has got better at it.", "village", 3, [])
    if asks and asks.alive:
        resident.noticed(village, asks, 6, f"{{me}} went in for {now['first']}’s tooth, and didn’t wake anybody up")
    village.tooth = dict(book, now=now)


def again(village, number):
    """The next night. It's the same floor, and you know where some of it creaks."""
    book, now = _now(village, number, "awake")
    now.update(trod=[now["door"]], noise=0, state="in", said="")
    village.tooth = dict(book, now=now)


def tally(village):
    book = _book(village)
    return book["good"], book["good"] >= STAR


def page(village):
    book, shown = _book(village), None
    now = book["now"]
    if now:
        shown = {k: now[k] for k in ("number", "id", "first", "name", "age", "asks", "by", "wide", "high", "door", "bed", "toys", "things", "creaked", "noise", "state", "said", "left")}
        shown.update(feels=[[k, gives(now, k)] for k in now["trod"]], many=len(now["loose"]), note=NOTES[now["trait"]] if now["state"] in ("tooth", "done") else "")
        if now["state"] == "done":
            shown["loose"] = now["loose"]
    good, star = tally(village)
    return dict(now=shown, good=good, star=star, need=STAR, woken=book["woken"], wakes=WAKES, leaves=[[k, v[0]] for k, v in LEAVES.items()], any=bool(_children(village)))
