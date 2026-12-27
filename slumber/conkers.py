"""Conkers.

There is a horse chestnut at the edge of the green, and from late September there are conkers under it. Five of them
every day are worth looking at. The good ones are hard, and you can't see that, but there are ways of guessing, and
there is a bucket. A good one sinks.

Then somebody holds theirs out on its string, and you hit it with yours, and they hit back, until one of them is in
bits. A conker that has beaten one other is a one-er. If it beats a six-er, it gets those six as well. The cracks
don't mend, so the more famous yours is, the less there is holding it together.

The timing of each blow happens in the browser. What comes of it is settled here, with dice that nothing else uses.
"""

import random

from . import resident

DAY = 1440
OPENS = 9 * 60
STARTS, STOPS = (9, 20), (11, 15)
FOUND = 5                      # worth looking at, each day
DIPS = 2                       # goes with the bucket, each day
ROUNDS = 8                     # and then it is tea time
FAMOUS = 10                    # a ten-er gets a star
QUIET = 6                      # days before you are in the news about it again
SHAPES = {"round": "Round", "flat": "Flat on one side", "lumpy": "Lumpy"}
SIZES, SHINES = ["small", "middling", "enormous"], ["dull", "fairly shiny", "so shiny that you can see yourself"]
NUMBERS = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]

# How somebody holds their string, from 0 for a gatepost to 3 for somebody with the giggles.
HOLDS = {
    "grumpy": (0, "Holds it as still as a gatepost, and looks at you."), "tidy": (0, "Has measured the string."), "proud": (1, "Has mentioned last year’s conker."), "honest": (1, "Will tell you if it was a good one."),
    "early": (1, "Has been practising since six."), "kind": (1, "Keeps asking if you are all right."), "nosy": (2, "Is looking at somebody else’s match."), "dreamy": (2, "Has forgotten about the string."),
    "nightowl": (2, "Is not at their best before dark."), "shy": (2, "Shakes a bit, and has gone red."), "chatty": (3, "Can’t hold still and talk, and is talking."), "daring": (3, "Is swinging it about on purpose."),
}
BROKE = ["{theirs} has gone in eleven directions. One of them was a hedge.", "Bits everywhere. {a} is holding a piece of string, and looking at it.", "It went off like a cup. {a} has asked for a minute.",
         "That was the end of that. {a} says that it was a good conker, and it was."]
LOST = ["Yours has gone. There is a bit in your sleeve, and a bit in the pond.", "You are holding a piece of string. {a} was very decent about it, for a while.", "It made a noise like a biscuit. {a} has picked up the biggest piece, and given it to you.",
        "All of it has gone, except the hole."]
TEA = "It’s time for tea, and nobody has won. You have shaken hands. {a} is wiping theirs."
SNIFFED = "{a} sniffed it, and said “vinegar”, quite quietly, and then a good deal louder. It has been taken off you, and put on a high shelf."
SHAMED = "{me} has been caught with a conker that had been in vinegar. {a} smelled it. A meeting has been suggested."
GREAT = "{me} now has {mine}, after {a}’s conker came to pieces on the green. People have been asking to see it, and have been shown it from a distance."
MOURNED = "{me}’s conker, which was {mine}, has been broken by {a} at the edge of the green. It is survived by a piece of string."
FIRST = "The first conker of the year has come down, and it came down on {a}. There are more under the tree."


def in_season(today):
    return STARTS <= (today.month, today.day) <= STOPS


def called(score):
    """What to call one that has beaten so many."""
    return f"{'an' if score in (8, 11, 18) or 80 <= score < 90 else 'a'} {NUMBERS[score] if score < len(NUMBERS) else score}-er"


def _under_the_tree(village, day):
    """The five that are worth looking at. Small, dull and flat is best, and nobody believes it."""
    dice, found = random.Random(f"conkers {village.seed} {day}"), []
    for _ in range(FOUND):
        size, shine, shape, hole = dice.randrange(3), dice.randrange(3), dice.choice(list(SHAPES)), dice.random() < .2
        hard = 3 - (size - 1) * .8 - (shine - 1) * .4 + {"round": -.3, "flat": .7, "lumpy": 0}[shape] - hole * 1.3 + dice.gauss(0, .8)
        found.append(dict(size=size, shine=shine, shape=shape, hole=hole, hard=max(1, min(5, round(hard)))))
    return found


def _looks(one):
    return f"{SHAPES[one['shape']]}, {SIZES[one['size']]}, and {SHINES[one['shine']]}.{' There is a small hole in it, and somebody may be in.' if one['hole'] else ''}"


def _others(village, day):
    """Three people with something on a string: one easy, one not, and one whom people walk round."""
    dice = random.Random(f"conkers {village.seed} {day} others")
    about = sorted((p for p in village.living() if not (p.you or p.guest) and 5 <= p.age(village.today()) < 90), key=lambda p: p.id)
    young = [p for p in about if p.age(village.today()) < 16]
    dice.shuffle(about)
    dice.shuffle(young)
    who = (young[:2] + [p for p in about if p not in young[:2]])[:3]
    dice.shuffle(who)
    out = []
    for n, p in enumerate(who):
        still, says = HOLDS[sorted(p.traits)[0]]
        out.append(dict(who=p.id, score=[dice.randint(0, 1), dice.randint(2, 4), dice.randint(6, 9)][n], hard=[dice.randint(1, 2), 3, dice.randint(4, 5)][n], good=[.4, .5, .62][n], still=still, says=says))
    return out


# -- the day ----------------------------------------------------------------------------------
def watch(village):
    today, day = village.today(), village.minute // DAY
    book = village.conkers
    if village.minute % DAY < OPENS or book and book["day"] == day:
        return
    if not in_season(today):
        if book and book["day"] is not None:
            book.update(day=None, match=None)
        return
    if not book:
        book = village.conkers = dict(year=0, day=None, mine=None, dipped=[], taken=[], played=[], match=None, best=0, won=0, told=-99)
    if book["year"] != today.year:
        book["year"] = today.year
        if book["mine"]:                                          # a year in a drawer does wonders
            book["mine"].update(hard=min(6, book["mine"]["hard"] + 1), old=True)
        if (today.month, today.day) == STARTS:
            about = sorted((p for p in village.living() if not (p.you or p.guest or p.visiting) and p.age(today) >= 5), key=lambda p: p.id)
            if about:
                a = random.Random(f"conkers {village.seed} {today.year} first").choice(about)
                village.tell(FIRST.format(a=a.name), "nature", 4, [a])
    book.update(day=day, dipped=[], taken=[], played=[], match=None)


def is_open(village):
    return bool(village.conkers) and village.conkers["day"] == village.minute // DAY


def _open(village):
    if not is_open(village):
        raise ValueError("there is nothing under the tree but a bicycle")
    return village.conkers


def _one_of(book, n):
    if type(n) is not int or not 0 <= n < FOUND:
        raise ValueError("that was a chestnut, or possibly a stone")
    if n in book["taken"]:
        raise ValueError("you have had that one")
    return n


def dip(village, n):
    """Put one in the bucket. The good ones sink."""
    book = _open(village)
    n = _one_of(book, n)
    if n in book["dipped"]:
        raise ValueError("that one is still wet")
    if len(book["dipped"]) >= DIPS:
        raise ValueError("a dog has drunk the rest of the bucket. There will be some more tomorrow")
    book["dipped"].append(n)
    return "It went straight to the bottom. That’s a good one." if _under_the_tree(village, book["day"])[n]["hard"] >= 3 else "It’s floating. It has gone round twice, and seems to be enjoying it."


def take(village, n):
    """Make a hole in it, and put it on a string. You can only have one at once."""
    book = _open(village)
    n = _one_of(book, n)
    if book["match"]:
        raise ValueError("you are in the middle of something")
    one = _under_the_tree(village, book["day"])[n]
    book["taken"].append(n)
    book["mine"] = dict(size=one["size"], shine=one["shine"], shape=one["shape"], hard=one["hard"], score=0, whole=100, soaked=False, old=False)
    return "You have made a hole in it with a skewer, and only one in the table. It’s on a string, and is ready for anybody."


def soak(village):
    """It isn't allowed, and it works."""
    book = _open(village)
    if not book["mine"] or book["match"]:
        raise ValueError("you are in the middle of something" if book["match"] else "you haven’t got one")
    if book["mine"]["soaked"]:
        raise ValueError("it has had quite enough")
    book["mine"].update(soaked=True, hard=min(6, book["mine"]["hard"] + 1))
    return "It has had an hour in the vinegar, and is a good deal harder. It also smells of chips. Nobody saw."


def challenge(village, who):
    book = _open(village)
    if not book["mine"]:
        raise ValueError("you will need a conker")
    if book["match"]:
        raise ValueError("one at a time")
    other = next((o for o in _others(village, book["day"]) if o["who"] == who), None)
    if not other or who in book["played"] or not village.people[who].alive:
        raise ValueError("they have gone in")
    a = village.people[who]
    book["played"].append(who)
    if book["mine"]["soaked"] and random.Random(f"conkers {village.seed} {book['day']} {who} nose").random() < .25:
        book["mine"] = None
        me = resident.you(village) if village.you else None
        village.tell(SHAMED.format(me=me.name if me else "A visitor", a=a.name), "resident" if me else "stranger", 4, [me, a] if me else [a])
        return SNIFFED.format(a=a.first)
    book["match"] = dict(other, whole=100, round=0)
    return f"{a.first} is holding it out. You go first."


def _blow(dice, how, hard, their_hard):
    """What one blow does to the conker that was hit, and to the one that did it."""
    force = (12 + 34 * how) * dice.uniform(.5, 1.5)
    return round(force * (1.3 - .13 * their_hard)), round(force * .16 * (1.3 - .13 * hard))


def hit(village, how):
    """One blow each. How good yours was is from 0 to 100, and less than 12 is a miss."""
    book = _open(village)
    match, mine = book["match"], book["mine"]
    if not match:
        raise ValueError("nobody is holding one out")
    if type(how) is not int or not 0 <= how <= 100:
        raise ValueError("that isn’t how you do it")
    a = village.people[match["who"]]
    dice = random.Random(f"conkers {village.seed} {book['day']} {match['who']} {match['round']}")
    match["round"] += 1
    blows, turns = [], ["you", "them"]
    if how < 12 and dice.random() < .5:
        turns = ["you", "strings", "them", "them"]
    for turn in turns:
        if turn == "strings":
            blows.append(dict(by="strings"))
            continue
        good = how / 100 if turn == "you" else max(0, min(1, dice.gauss(match["good"], .25)))
        hitter, struck = (mine, match) if turn == "you" else (match, mine)
        if good >= .12:
            hurt, own = _blow(dice, good, hitter["hard"], struck["hard"])
            struck["whole"] = max(0, struck["whole"] - hurt)
            if struck["whole"]:                                   # the winner's never goes on the same blow
                hitter["whole"] = max(1, hitter["whole"] - own)
        blows.append(dict(by=turn, good=round(good * 100), missed=good < .12, mine=mine["whole"], theirs=match["whole"]))
        if not struck["whole"]:
            break
    return dict(blows=blows, **_ending(village, book, match, mine, a, dice))


def _ending(village, book, match, mine, a, dice):
    me = resident.you(village) if village.you else None
    name = me.name if me else "A visitor"
    people, today = ([me, a] if me else [a]), village.minute // DAY
    if not match["whole"]:
        mine["score"] += 1 + match["score"]
        book["best"], book["won"], book["match"] = max(book["best"], mine["score"]), book["won"] + 1, None
        if mine["score"] >= 6 and today - book["told"] >= QUIET:
            book["told"] = today
            village.tell(GREAT.format(me=name, mine=called(mine["score"]), a=a.name), "sport", 4, people)
        return dict(over="won", said=f"{dice.choice(BROKE).format(a=a.first, theirs=f'{a.first}’s')} Yours is now {called(mine['score'])}.")
    if not mine["whole"]:
        book["mine"] = book["match"] = None
        if mine["score"] >= 5:
            village.tell(MOURNED.format(me=name, mine=called(mine["score"]), a=a.name), "sport", 4, people)
        return dict(over="lost", said=dice.choice(LOST).format(a=a.first))
    if match["round"] >= ROUNDS:
        book["match"] = None
        return dict(over="tea", said=TEA.format(a=a.first))
    return dict(over="", said="")


def tally(village):
    """The most famous that you have ever had, and whether that is famous enough for a star."""
    best = village.conkers["best"] if village.conkers else 0
    return best, best >= FAMOUS


def _state(whole):
    return "Not a mark on it." if whole >= 90 else "One or two small lines, which add character." if whole >= 65 else "Cracked, but game." if whole >= 35 else "Mostly held together by the string."


def _mine(one):
    return dict({key: one[key] for key in ("size", "shine", "shape", "score", "whole", "soaked", "old")}, called=called(one["score"]), looks=_looks(dict(one, hole=False)), state=_state(one["whole"]))


def page(village):
    book = village.conkers
    out = dict(up=is_open(village), season=in_season(village.today()), best=tally(village)[0], bestcalled=called(tally(village)[0]), won=book["won"] if book else 0, need=FAMOUS, needcalled=called(FAMOUS),
               mine=_mine(book["mine"]) if book and book["mine"] else None)
    if not out["up"]:
        return out
    found = [dict({key: one[key] for key in ("size", "shine", "shape", "hole")}, n=n, looks=_looks(one), sinks=one["hard"] >= 3 if n in book["dipped"] else None) for n, one in enumerate(_under_the_tree(village, book["day"])) if n not in book["taken"]]
    others = []
    for one in _others(village, book["day"]):
        p = village.people[one["who"]]
        others.append(dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()), score=one["score"], called=called(one["score"]), says=one["says"], still=one["still"], played=p.id in book["played"], look=int(p.id[1:]) % 3))
    match = book["match"]
    return dict(out, found=found, dips=DIPS - len(book["dipped"]), others=others, match=dict(who=match["who"], whole=match["whole"], round=match["round"]) if match else None, rounds=ROUNDS)
