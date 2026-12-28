"""
Bowls, on the green in summer, and on a long carpet in the village hall in winter.

There is a small white ball called the jack, and you each have three woods. They are heavier on one
side, and so none of them will go in a straight line: they bend more and more as they slow down. When
all six have gone, whoever has the nearest gets a point for every wood that is nearer than the other
side's best one. After four ends whoever has more points has won, and if it's level there is another.

The browser says which way a wood was pointed, how hard it was sent, and which way round it was held.
Everything after that is worked out here, and so is what the other side does about it.
"""
import math
import random

from . import hapenny, resident

DAY = 1440
WIDE, LONG, WOOD, JACK = 130, 180, 4.2, 2.6       # the green, half a wood, and half a jack
MAT = (WIDE / 2, 8)                               # where you stand
ENDS, WOODS, MOST_ENDS = 4, 3, 8
NEAREST, FURTHEST, HARDEST = 45, 190, 1000        # how far the softest and the hardest go
ACROSS = 400                                      # tenths of a degree, either side of straight ahead
SLOWING, BEND, STEADY = 13.0, 5.5, 5.0            # how quickly they slow down, and how much they curl, which is most at the end
BOUNCE, LIGHT = .55, .22                          # and what a jack weighs, next to a wood
STEP = 1 / 120

BEGIN = ["{who} has polished three woods with a sleeve, and offered to do yours.", "{who} has put a small blue mat down, and says that you’re to keep one foot on it.", "“It’s not about winning,” says {who}, and has brought a tape measure."]
INSIDE = "They’ve unrolled the long carpet in the village hall."
HEAD = ["{who} has rolled the jack down. Off you go.", "The jack has stopped about where it was meant to.", "Somebody’s dog has been asked to leave the jack alone."]
CLOSE = ["Ooh, that’s a good one.", "That’s snuggled right up to it.", "Somebody clapped, and then looked at {who}, and stopped."]
SHORT = ["It’s a bit short, and in the way, which can be useful.", "It ran out of puff.", "Short. “It’s the grass,” says {who}, kindly."]
LONG_ONE = ["It’s gone a bit past.", "Too much. It was enjoying itself.", "Past it, and looking back."]
WIDE_ONE = ["It’s gone round the houses, and stopped there.", "It’s a bit wide.", "It’s nearer to a daisy than to the jack."]
WIDE_IN = ["It’s gone round the houses, and stopped there.", "It’s a bit wide.", "It’s nearer to the piano than to the jack."]
OFF = ["That one’s in the ditch, and it doesn’t count.", "Off the edge. Somebody’s cup of tea has gone over.", "It’s off. {who} says that everybody’s done it."]
KNOCK = ["Clonk. That’s moved things about.", "They’ve met. Nobody’s sure who that helps.", "Clonk. {who} has stood up to have a look."]
MOVED = ["You’ve moved the jack, and it’s a whole different game.", "The jack’s gone for a walk."]
THEIRS = {
    "close": ["{who}’s has stopped right beside it.", "{who} is walking up behind that one, talking to it, and it’s listened."],
    "fair": ["{who}’s isn’t bad.", "{who} shrugs, but it’ll do."],
    "poor": ["{who}’s has gone to have a look at the hedge.", "{who} is looking at the bottom of one shoe."],
    "off": ["{who}’s is in the ditch. Nobody says anything.", "{who}’s has gone off the edge, and so has {who}’s hat."],
    "knock": ["Clonk. {who} meant to do that, apparently.", "Clonk. {who} says sorry, and isn’t."],
    "moved": ["{who} has moved the jack.", "{who}’s has taken the jack along with it."],
}
YOURS = ["That’s {n} to you.", "You get {n}. {who} has measured it twice.", "{n} to you. {who} says well played, quite quietly."]
THEIR_END = ["That’s {n} to {who}.", "{who} gets {n}, and is polishing something.", "{n} to {who}, who had to fetch the tape measure."]
NOBODY = "All six are off the edge, so nobody gets anything. It’s been a windy sort of end."
ALL_THREE = "All three of yours are nearer than any of {who}’s. That hardly ever happens."
WON = ["You’ve won, {a} to {b}. {who} would like to look at your woods.", "You’ve won, {a} to {b}. {who} is putting the mat away without being asked, and slowly."]
LOST = ["{who} has won, {b} to {a}, and says that you’ve got a lovely action.", "{who} has won, {b} to {a}. There’s tea, and it’s being poured for you, which is worse."]
DREW = "It’s {a} each after {n} ends, and the tea’s getting cold, so it’s a draw."
NEWS = ["{you} beat {who} at bowls, {a} to {b}. The tape measure came out twice.", "{who} has lost to {you} at bowls, {b} to {a}, and is having three woods looked at.", "{you} won the bowls against {who}, {a} to {b}, and there was a cake."]
MANY = ["nothing", "one", "two", "three"]


# -- how they roll -------------------------------------------------------------------------------
def distance(hard):
    """How far that would send one, if there was nothing in the way."""
    return NEAREST + (FURTHEST - NEAREST) * hard / HARDEST


def roll(woods, jack, aim, far, side, film=True):
    """Send another one up: (where they all stop, where the jack does, a film of it, whether it hit a wood, whether it hit the jack)."""
    at = [list(w) if w else None for w in woods] + [list(MAT), list(jack)]
    fast = math.sqrt(2 * SLOWING * far)
    going = [[0.0, 0.0] for _ in woods] + [[fast * math.sin(aim), fast * math.cos(aim)], [0.0, 0.0]]
    mine, ball, frames, hit, moved, bending = len(at) - 2, len(at) - 1, [], False, False, True
    round_ = [WOOD] * (len(at) - 1) + [JACK]
    for n in range(120 * 12):
        busy = [i for i in range(len(at)) if at[i] and (going[i][0] or going[i][1])]
        if film and (n % 4 == 0 or not busy):
            frames.append([[round(p[0], 1), round(p[1], 1)] if p else None for p in at])
        if not busy:
            break
        for i in busy:
            p, v = at[i], going[i]
            speed = math.hypot(*v)
            slower = max(0.0, speed - SLOWING * STEP) / speed
            turn = side * BEND / (speed + STEADY) * STEP if i == mine and bending else 0
            c, s = math.cos(turn) * slower, math.sin(turn) * slower
            going[i] = v = [v[0] * c + v[1] * s, v[1] * c - v[0] * s]
            p[0] += v[0] * STEP
            p[1] += v[1] * STEP
            if i == ball:                                          # there's a bank, which stops it
                for k, most in ((0, WIDE), (1, LONG)):
                    if not JACK <= p[k] <= most - JACK:
                        p[k], v[k] = min(most - JACK, max(JACK, p[k])), -v[k] * .3
            elif not (0 <= p[0] <= WIDE and 0 <= p[1] <= LONG):
                at[i], going[i] = None, [0.0, 0.0]
        for i in busy:
            for j in range(len(at)):
                if j == i or at[i] is None or at[j] is None:
                    continue
                a, b = at[i], at[j]
                dx, dy, touch = b[0] - a[0], b[1] - a[1], round_[i] + round_[j]
                apart = math.hypot(dx, dy) or .001
                if apart >= touch:
                    continue
                dx, dy, push = dx / apart, dy / apart, (touch - apart) / 2
                at[i], at[j] = [a[0] - dx * push, a[1] - dy * push], [b[0] + dx * push, b[1] + dy * push]
                closing = (going[i][0] - going[j][0]) * dx + (going[i][1] - going[j][1]) * dy
                if closing <= 0:
                    continue
                mi, mj = (LIGHT if k == ball else 1.0 for k in (i, j))
                hand = closing * (1 + BOUNCE) * mi * mj / (mi + mj)
                going[i] = [going[i][0] - dx * hand / mi, going[i][1] - dy * hand / mi]
                going[j] = [going[j][0] + dx * hand / mj, going[j][1] + dy * hand / mj]
                bending = bending and mine not in (i, j)           # it's been knocked over, more or less
                hit, moved = hit or ball not in (i, j), moved or ball in (i, j)
    here = [[round(p[0], 1), round(p[1], 1)] if p else None for p in at]
    return here[:-1], here[-1], frames, hit, moved


def _curl(far, side):
    """Where one that was pointed straight ahead ends up, compared with where it started."""
    x, y, a, v = 0.0, 0.0, 0.0, math.sqrt(2 * SLOWING * far)
    while v > 0:
        a += side * BEND / (v + STEADY) * STEP
        v -= SLOWING * STEP
        x, y = x + max(0.0, v) * math.sin(a) * STEP, y + max(0.0, v) * math.cos(a) * STEP
    return x, y


def way_to(x, y, side):
    """How to point one, and how far to send it, so that it curls round and stops just there."""
    dx, dy = x - MAT[0], y - MAT[1]
    want, low, high = math.hypot(dx, dy), 20.0, 400.0
    for _ in range(18):
        far = (low + high) / 2
        if math.hypot(*_curl(far, side)) < want:
            low = far
        else:
            high = far
    ex, ey = _curl(far, side)
    return math.atan2(dx, dy) - math.atan2(ex, ey), far


def worth(woods, whose, jack):
    """(whose end it is, how many it's worth, how far off the nearest was). A wood in the ditch isn't anywhere."""
    off = {side: sorted(math.hypot(w[0] - jack[0], w[1] - jack[1]) for w, s in zip(woods, whose) if w and s == side) for side in (0, 1)}
    if not off[0] and not off[1]:
        return None, 0, None
    side = 0 if not off[1] or (off[0] and off[0][0] < off[1][0]) else 1
    best = off[1 - side][0] if off[1 - side] else math.inf
    return side, sum(d < best for d in off[side]), off[side][0]


# -- the other side ------------------------------------------------------------------------------
def _throw(village, game):
    """What somebody does about it: (the angle, how far, which way round)."""
    person = village.people[game["who"]]
    dice = random.Random(f"bowls {village.seed} {game['number']} {game['n']} theirs")
    wide = hapenny._steadiness(village, person) / 11
    side, (x, y), more = dice.choice((-1, 1)), game["jack"], 0
    holding, _, near = worth(game["woods"], game["whose"], game["jack"])
    if holding == 0 and near < 9 and ("daring" in person.traits or "grumpy" in person.traits or len(game["woods"]) == 2 * WOODS - 1):
        x, y = min((w for w, s in zip(game["woods"], game["whose"]) if w and s == 0), key=lambda w: math.hypot(w[0] - x, w[1] - y))
        more = 35                                                  # there's nothing for it but to give it a clonk
    aim, far = way_to(x, y, side)
    return aim + dice.gauss(0, .032 * wide), max(NEAREST, far + more + dice.gauss(0, 7 * wide)), side


# -- playing -------------------------------------------------------------------------------------
def on_the_green(day):
    return 5 <= day.month <= 9


def current(village):
    game = (village.bowls or {}).get("game")
    return game if game and not game["done"] and village.people[game["who"]].alive else None


def _playing(village, n):
    game = current(village)
    if not game:
        raise ValueError("nobody is playing at the moment")
    if type(n) is not int or n != game["n"]:
        raise ValueError("that one has gone already")
    return game


def _new_end(village, game):
    dice = random.Random(f"bowls {village.seed} {game['number']} {len(game['card'])} jack")
    game.update(woods=[], whose=[], jack=[round(MAT[0] + dice.uniform(-20, 20), 1), round(dice.uniform(105, 158), 1)], measured=False)


def start(village):
    if current(village):
        raise ValueError("you’re in the middle of a game already")
    book = village.bowls or dict(number=0, played=0, won=0, three=0, told=-99, game=None)
    number = book["number"] + 1
    dice = random.Random(f"bowls {village.seed} {number}")
    who = dice.choice([p for p in village.living() if p.age(village.today()) >= 12 and not p.guest and not p.you and not p.visiting])
    game = dict(number=number, who=who.id, inside=not on_the_green(village.today()), n=0, card=[], first=0, last=None, said="", done=False)
    _new_end(village, game)
    game["said"] = (INSIDE + " " if game["inside"] else "") + dice.choice(BEGIN).format(who=who.first)
    village.bowls = dict(book, number=number, game=game)
    return dict(said=game["said"], films=[])


def _about(dice, game, who, mine, hit, moved):
    """What there is to say about one of yours."""
    if mine is None:
        return dice.choice(OFF)
    off = math.hypot(mine[0] - game["jack"][0], mine[1] - game["jack"][1])
    if moved:
        return dice.choice(MOVED)
    if hit:
        return dice.choice(KNOCK)
    if off < 10:
        return dice.choice(CLOSE)
    if abs(mine[0] - game["jack"][0]) > abs(mine[1] - game["jack"][1]):
        return dice.choice(WIDE_IN if game["inside"] else WIDE_ONE)
    return dice.choice(SHORT if mine[1] < game["jack"][1] else LONG_ONE)


def _their_go(village, game):
    person, dice = village.people[game["who"]], random.Random(f"bowls {village.seed} {game['number']} {game['n']} said")
    aim, far, side = _throw(village, game)
    game["woods"], game["jack"], film, hit, moved = roll(game["woods"], game["jack"], aim, far, side)
    game["whose"].append(1)
    game["n"] += 1
    theirs = game["woods"][-1]
    off = math.hypot(theirs[0] - game["jack"][0], theirs[1] - game["jack"][1]) if theirs else None
    how = "off" if theirs is None else "moved" if moved else "knock" if hit else "close" if off < 10 else "fair" if off < 22 else "poor"
    said = dice.choice(THEIRS[how]).format(who=person.first)
    return dict(film=film, whose=1, said=said)


def _measure(village, game):
    """All six have gone. See whose end it was."""
    person, dice = village.people[game["who"]], random.Random(f"bowls {village.seed} {game['number']} {game['n']} end")
    side, n, _ = worth(game["woods"], game["whose"], game["jack"])
    game["card"].append([n if side == 0 else 0, n if side == 1 else 0])
    game["measured"] = True
    if side is None:
        said = NOBODY
    else:
        said = dice.choice(YOURS if side == 0 else THEIR_END).format(who=person.first, n=MANY[n])
        said = said[0].upper() + said[1:]
        game["first"] = side
    book = village.bowls
    if side == 0 and n == WOODS:
        book["three"] += 1
        said = ALL_THREE.format(who=person.first)
    a, b = (sum(end[k] for end in game["card"]) for k in (0, 1))
    if len(game["card"]) < ENDS or (a == b and len(game["card"]) < MOST_ENDS):
        return said + (" It’s level, so there’s one more." if len(game["card"]) >= ENDS else "")
    game["done"] = True
    book["played"] += 1
    if a == b:
        return f"{said} {DREW.format(a=a, n=len(game['card']))}"
    book["won"] += a > b
    me = resident.you(village) if village.you else None
    if a > b and village.minute // DAY - book["told"] >= 6:
        book["told"] = village.minute // DAY
        village.tell(dice.choice(NEWS).format(you=me.name if me else "A visitor", who=person.name, a=a, b=b), "sport", 3, [person] + ([me] if me else []))
    if me:
        village.recall(person, me, 5, f"{me.first} played bowls with {person.first}")
    return f"{said} {dice.choice(WON if a > b else LOST).format(who=person.first, a=a, b=b)}"


def bowl(village, n, aim, hard, side):
    """One of yours, and then one of theirs."""
    game = _playing(village, n)
    if game["measured"]:
        raise ValueError("they’ve all gone, and it wants measuring")
    if type(aim) is not int or type(hard) is not int or type(side) is not int or not -ACROSS <= aim <= ACROSS or not 0 <= hard <= HARDEST or side not in (-1, 1):
        raise ValueError("nobody can bowl it like that")
    person, dice = village.people[game["who"]], random.Random(f"bowls {village.seed} {game['number']} {n} yours")
    game["last"] = [aim, hard, side]
    angle, far = math.radians(aim / 10) + dice.gauss(0, .004), distance(hard) + dice.gauss(0, 1)
    game["woods"], game["jack"], film, hit, moved = roll(game["woods"], game["jack"], angle, far, side)
    game["whose"].append(0)
    game["n"] += 1
    films = [dict(film=film, whose=0, said=_about(dice, game, person.first, game["woods"][-1], hit, moved).format(who=person.first))]
    if len(game["woods"]) < 2 * WOODS:
        films.append(_their_go(village, game))
    game["said"] = films[-1]["said"]
    if len(game["woods"]) == 2 * WOODS:
        game["said"] = _measure(village, game)
    return dict(said=game["said"], films=films)


def onwards(village, n):
    """Pick them all up, and go back the other way."""
    game = _playing(village, n)
    if not game["measured"]:
        raise ValueError("this end isn’t finished")
    dice = random.Random(f"bowls {village.seed} {game['number']} {n} head")
    _new_end(village, game)
    game["n"] += 1
    said = dice.choice(HEAD).format(who=village.people[game["who"]].first)
    films = [_their_go(village, game)] if game["first"] == 1 else []
    game["said"] = f"{films[0]['said']} It’s your turn." if films else said
    return dict(said=game["said"], films=films)


def stop(village):
    game = current(village)
    if not game:
        raise ValueError("nobody is playing at the moment")
    village.bowls["game"] = None
    return dict(said=f"{village.people[game['who']].first} says that it was getting chilly anyway.", films=[])


def tally(village):
    """(how many you have won, whether all three have ever counted at once)."""
    book = village.bowls or dict(won=0, three=0)
    return book["won"], bool(book["three"])


def page(village):
    book = village.bowls or dict(played=0, won=0, three=0, game=None)
    game = book["game"]
    if game and not game["done"] and not current(village):
        game = None                                                # they've died, and it wouldn't be right
    found = dict(played=book["played"], won=book["won"], star=bool(book["three"]), inside=not on_the_green(village.today()), game=None,
                 green=dict(wide=WIDE, long=LONG, wood=WOOD, jack=JACK, mat=MAT, ends=ENDS, woods=WOODS, across=ACROSS, hardest=HARDEST, nearest=NEAREST, furthest=FURTHEST))
    if game:
        person = village.people[game["who"]]
        side, n, _ = worth(game["woods"], game["whose"], game["jack"])
        found["game"] = dict({k: game[k] for k in ("number", "inside", "n", "card", "last", "said", "done", "woods", "whose", "jack", "measured", "first")}, who=dict(id=person.id, name=person.name, first=person.first), holding=side, worth=n)
    return found
