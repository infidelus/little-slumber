"""Shove ha'penny, on the slate by the window in the pub.

There are seven beds, and five old halfpennies with the king rubbed off. You shove them up the board one
at a time with the flat of your hand. A coin that ends up between two lines, and isn't touching either of
them, is worth a chalk in that bed. Whoever has two chalks in every bed first has won. If you have both of
yours already then the chalk goes to the other side, except that nobody can be given the one that wins.

The browser only says where the coin was and how hard it was hit. Everything after that is worked out here:
the sliding, the knocking into each other, and what it is all worth. It has dice of its own.
"""
import math
import random

from . import dominoes

DAY = 1440
BEDS, NEED, COINS = 7, 2, 5
WIDE, BED, FIRST, ROUND = 300, 38, 100, 12        # millimetres: the board, a bed, how far up the first line is, and half a halfpenny
LAST = FIRST + BEDS * BED
END = LAST + 44                                   # and after that it is on the floor
FURTHEST, HARDEST = 560, 1000                     # how far the hardest shove goes, if there is nothing in the way
SLOWING, BOUNCE = 1100, .82
MOST_GOES = 30

GOOD = ["“Very tidy,” says {a}, and moves the lamp a bit.", "{a} looks along the board with one eye shut. They are all in.", "“You’ve got a slate at home,” says {a}."]
NONE = ["{a} blows some dust off the board, to be helpful.", "Nothing. “It’s the varnish,” says {a}.", "Every one of them is on a line. {a} says that it’s good luck, and it isn’t.", "{a} looks out of the window until you’ve picked them up."]
SHORT = ["That one didn’t get as far as the first line, so you can have it back.", "It has stopped to think. Have it back, and hit it harder.", "Too soft. It doesn’t count, and nobody saw."]
OFF = ["That one is on the floor. The dog has looked at it, and gone back to sleep.", "It went straight off the end, and into somebody’s crisps.", "It’s under the piano, with the others."]
KNOCK = ["They clicked. That may be good news.", "It gave the other one a nudge.", "Two of them have met."]
IN, ON = ["It’s in the {bed} bed.", "That’s in, and it’s the {bed} bed.", "Between the lines. The {bed} bed."], ["It’s on the line.", "It’s touching.", "It’s nearly in, which is the same as out."]
THEIRS = ["{a} gets {n}, without putting down the sandwich.", "{a} gets {n}.", "{a} gets {n}, and hums."]
THEIRS_NONE = ["{a} gets nothing, and looks at the palm of one hand.", "{a} gets nothing at all, and says that somebody has polished it."]
GIFT = "{n} of those went to {who}, whose bed it was."
WON = ["You have won, and {a} says that it was the slope.", "That is the game. {a} is buying, and is taking a long time to stand up.", "You have won. {a} would like to look at those halfpennies."]
LOST = ["{a} has won, and has been very good about it so far.", "{a} has won. It has been in the family for years, that shove.", "That is that. {a} has won, and would like you to know that it’s all in the wrist."]
DRAWN = "It has been {n} goes each, and somebody needs the table for a pie. Nobody has won."
NEWS = ["{you} beat {a} at shove ha’penny, and has a very clean hand to show for it.", "{a} has lost to {you} at shove ha’penny. The board is being checked with a marble.", "{you} beat {a} at shove ha’penny. One of the halfpennies is still under the piano."]
NTH = ["first", "second", "third", "fourth", "fifth", "sixth", "top"]
MANY = ["nothing", "one", "two", "three", "four", "five"]


# -- the board -----------------------------------------------------------------------------------
def bed_of(y):
    """Which bed a coin is properly in, counting from nought, or None."""
    bed = math.floor((y - FIRST) / BED)
    low = FIRST + bed * BED
    return bed if 0 <= bed < BEDS and low + ROUND <= y <= low + BED - ROUND else None


def slide(coins, x, far):
    """Shove another one up the board: (where everything stops, a film of it, whether any of them touched).

    They all slow down at the same rate, and when two of them meet, whatever was heading towards the other one is handed over.
    Anything that goes off the end is somewhere else, and is None from then on."""
    step, film, touched = 1 / 240, [], False
    at = [list(c) if c else None for c in coins] + [[float(x), -float(ROUND)]]
    going = [[0.0, 0.0] for _ in coins] + [[0.0, math.sqrt(2 * SLOWING * max(0, far + ROUND))]]
    for n in range(240 * 4):
        for i, c in enumerate(at):
            fast = math.hypot(*going[i])
            if c is None or not fast:
                continue
            c[0] += going[i][0] * step
            c[1] += going[i][1] * step
            slower = max(0.0, fast - SLOWING * step) / fast
            going[i] = [going[i][0] * slower, going[i][1] * slower]
            if not ROUND <= c[0] <= WIDE - ROUND:                   # the cheeks of the board
                c[0], going[i][0] = min(WIDE - ROUND, max(ROUND, c[0])), -going[i][0] * .5
            if c[1] > END + ROUND:
                at[i], going[i] = None, [0.0, 0.0]
        for i in range(len(at)):
            for j in range(i):
                a, b = at[i], at[j]
                if a is None or b is None:
                    continue
                dx, dy = b[0] - a[0], b[1] - a[1]
                apart = math.hypot(dx, dy) or .001
                if apart >= 2 * ROUND:
                    continue
                dx, dy, touched = dx / apart, dy / apart, True
                push = (2 * ROUND - apart) / 2
                a[0], a[1], b[0], b[1] = a[0] - dx * push, a[1] - dy * push, b[0] + dx * push, b[1] + dy * push
                closing = (going[i][0] - going[j][0]) * dx + (going[i][1] - going[j][1]) * dy
                if closing > 0:
                    hand = closing * (1 + BOUNCE) / 2
                    going[i] = [going[i][0] - dx * hand, going[i][1] - dy * hand]
                    going[j] = [going[j][0] + dx * hand, going[j][1] + dy * hand]
        still = not any(any(way) for way in going)
        if n % 4 == 0 or still:
            film.append([[round(c[0]), round(c[1])] if c else None for c in at])
        if still:
            break
    return [[round(c[0], 1), round(c[1], 1)] if c else None for c in at], film, touched


def _chalk(chalks, side, coins):
    """Put up what a go was worth: how many were in, and how many of those went to the other side."""
    got = given = 0
    for c in coins:
        bed = bed_of(c[1]) if c else None
        if bed is None:
            continue
        if chalks[side][bed] < NEED:
            chalks[side][bed] += 1
            got += 1
        elif chalks[1 - side][bed] < NEED and sum(chalks[1 - side]) < BEDS * NEED - 1:
            chalks[1 - side][bed] += 1
            given += 1
    return got, given


# -- whoever is on the other side ----------------------------------------------------------------
def _steadiness(village, person):
    evening, traits = village.minute % DAY >= 18 * 60, person.traits
    return max(6, 11 + 3 * ("dreamy" in traits) + 2 * ("early" in traits and evening) + 1.5 * ("daring" in traits) - 1.5 * ("nightowl" in traits and evening) - 2 * ("tidy" in traits) - 1.5 * (person.hobby in ("darts", "cribbage")))


def _their_shove(dice, wide, coins, chalks):
    """Where somebody puts it, and how far they mean it to go."""
    wanted = [bed for bed in range(BEDS) if chalks[1][bed] + sum(1 for c in coins if c and bed_of(c[1]) == bed) < NEED] or list(range(BEDS))
    bed = dice.choice(wanted)
    target = FIRST + (bed + .5) * BED
    # Up a part of the board where there is nothing in the way, if there is one.
    clear = [x for x in range(30, WIDE - 20, 20) if all(c is None or abs(c[0] - x) > 2 * ROUND + 3 for c in coins)] or [WIDE / 2]
    return dice.choice(clear), target + dice.gauss(0, wide)


def _their_go(village, game):
    person = village.people[game["who"]]
    dice, wide = random.Random(f"ha'penny {village.seed} {game['number']} {game['n']}"), _steadiness(village, person)
    coins, shoves = [], []
    while len(coins) < COINS:
        x, far = _their_shove(dice, wide, coins, game["chalks"])
        x, far = round(x), round(max(far, FIRST + ROUND))
        coins, _, _ = slide(coins, x, far)
        shoves.append([x, far])
    game["theirs"], game["their_coins"] = shoves, coins
    got, given = _chalk(game["chalks"], 1, coins)
    said = dice.choice(THEIRS if got or given else THEIRS_NONE).format(a=person.first, n=MANY[got + given])
    return said + (" " + GIFT.format(n=MANY[given].capitalize(), who="you") if given else "")


# -- playing -------------------------------------------------------------------------------------
def current(village):
    """The game that is on, if there is one. It will wait for you."""
    game = (village.hapenny or {}).get("game")
    return game if game and (village.people[game["who"]].alive or game["done"]) else None


def _playing(village):
    game = current(village)
    if not game or game["done"]:
        raise ValueError("there is no game on")
    return game


def start(village, who=None):
    if current(village) and not current(village)["done"]:
        raise ValueError("there is a game on already")
    why, there = dominoes._why_not(village), dominoes.here(village)
    if why:
        raise ValueError(why)
    person = there[0] if who is None else next((p for p in there if p.id == who), None)
    if not person:
        raise ValueError("they have gone home")
    book = village.hapenny or dict(number=0, won=0, lost=0, best=0, told=-99, game=None)
    game = dict(number=book["number"] + 1, who=person.id, chalks=[[0] * BEDS, [0] * BEDS], coins=[], last=[], theirs=[], their_coins=[], n=0, goes=0, hard=0, done=False, won="",
                said=f"{person.first} has wiped the board with a sleeve. You can go first.")
    village.hapenny = dict(book, number=game["number"], game=game)
    return dict(said=game["said"])


def shove(village, n, x, hard):
    """One coin. After the fifth it is their go."""
    game = _playing(village)
    if type(n) is not int or n != game["n"]:
        raise ValueError("that one has gone already")
    if type(x) is not int or type(hard) is not int or not ROUND <= x <= WIDE - ROUND or not 0 <= hard <= HARDEST:
        raise ValueError("that isn’t on the board")
    person, dice = village.people[game["who"]], random.Random(f"shove {village.seed} {game['number']} {n}")
    before = game["coins"]
    coins, film, touched = slide(before, x, hard * FURTHEST / HARDEST + dice.gauss(0, 1.5))
    game.update(n=n + 1, hard=hard, theirs=[], their_coins=[])
    mine = coins[-1]
    if mine and mine[1] - ROUND < FIRST:
        game.update(coins=coins[:-1], said=dice.choice(SHORT))
        return dict(said=game["said"], film=film, back=True)
    game["coins"] = coins
    bed = bed_of(mine[1]) if mine else None
    said = dice.choice(OFF) if not mine else dice.choice(KNOCK) if touched else dice.choice(ON) if bed is None else dice.choice(IN).format(bed=NTH[bed])
    if mine and bed is None and mine[1] + ROUND > LAST and not touched:
        said = "It’s past the last line, and in the way."
    if len(coins) < COINS:
        game["said"] = said
        return dict(said=said, film=film, back=False)
    game.update(last=coins, coins=[], goes=game["goes"] + 1)
    got, given = _chalk(game["chalks"], 0, coins)
    chalks = [side[:] for side in game["chalks"]]                 # as they were before the other side had a go
    said = f"You get {MANY[got + given]}." if got + given else dice.choice(NONE).format(a=person.first)
    if given:
        said += " " + GIFT.format(n=MANY[given].capitalize(), who=person.first)
    elif got >= 3:
        said += " " + dice.choice(GOOD).format(a=person.first)
    if sum(game["chalks"][0]) == BEDS * NEED:
        _finish(village, game, "you", dice, said)
        return dict(said=game["said"], yours=said, chalks=chalks, film=film, back=False)
    yours, said = said, f"{said} {_their_go(village, game)}"
    if sum(game["chalks"][1]) == BEDS * NEED:
        _finish(village, game, "them", dice, said)
    elif game["goes"] >= MOST_GOES:
        game.update(done=True, said=DRAWN.format(n=MOST_GOES))
    else:
        game["said"] = said
    return dict(said=game["said"], yours=yours, chalks=chalks, film=film, back=False)


def _finish(village, game, who, dice, said):
    book, person, you = village.hapenny, village.people[game["who"]], village.people.get(village.you["id"]) if village.you else None
    game.update(done=True, won=who, said=f"{said} {dice.choice(WON if who == 'you' else LOST).format(a=person.first)}")
    book["won" if who == "you" else "lost"] += 1
    if who == "you":
        book["best"] = min(book["best"] or game["goes"], game["goes"])
        day = village.minute // DAY
        if day - book["told"] >= 6:
            book["told"] = day
            village.tell(dice.choice(NEWS).format(you=you.name if you else "A visitor", a=person.name), "sport", 3, [person] + ([you] if you else []))
    if you:
        village.recall(person, you, 5, f"{you.first} played shove ha’penny with {person.first}")


def stop(village):
    """Put the halfpennies back in the jar."""
    person = village.people[_playing(village)["who"]]
    village.hapenny["game"] = None
    return dict(said=f"{person.first} says that it was getting late anyway, and puts the halfpennies back in the jar.")


def _films(shoves):
    """What the other side's go looked like, which is not worth writing down when it can be done again."""
    coins, films = [], []
    for x, far in shoves:
        coins, film, _ = slide(coins, x, far)
        films.append(film)
    return films


def page(village):
    book, game = village.hapenny or dict(won=0, lost=0, best=0), current(village)
    found = dict(won=book["won"], lost=book["lost"], best=book["best"], game=None, why="", there=[], board=dict(wide=WIDE, bed=BED, first=FIRST, beds=BEDS, round=ROUND, end=END, need=NEED, coins=COINS, hardest=HARDEST))
    if game:
        person = village.people[game["who"]]
        found["game"] = dict({k: game[k] for k in ("number", "chalks", "coins", "last", "n", "hard", "done", "won", "said")}, theirs=_films(game["theirs"]), their_coins=game["their_coins"], who=dict(id=person.id, name=person.name, first=person.first))
    if not game or game["done"]:
        found["why"] = dominoes._why_not(village)
        found["there"] = [dict(id=p.id, name=p.name, how="has very smooth hands" if _steadiness(village, p) < 10 else "has played this before") for p in dominoes.here(village)] if not found["why"] else []
    return found
