"""Skittles, in the long shed behind the pub.

Nine pins in a diamond, and three balls in each go, which are called cheeses for no reason that anybody can give. If all
nine are down before you have finished, somebody puts them up again, and you carry on. It is five goes each.

The browser only says where you stood, what you were aiming at, and how hard you threw. The rolling, and the falling
over, are worked out here. The floor isn't level. It leans the same way every time, though, and by the same amount, so
it can be learnt. A slow ball has longer to notice than a fast one, but nobody can throw hard and straight.
"""

import math
import random

from . import dominoes, hapenny

DAY = 1440
WIDE, LONG = 100, 490                # centimetres: across the alley, and as far as the wall at the end
FRONT, ACROSS, BACK = 350, 40, 30    # how far away the front pin is, how far apart they are, and how far behind each other
PINS = [(50 + ACROSS * x / 2, FRONT + BACK * y) for x, y in [(0, 0), (-1, 1), (1, 1), (-2, 2), (0, 2), (2, 2), (-1, 3), (1, 3), (0, 4)]]
BALL, PIN, FALLEN = 5, 3, 4          # half as wide as they are. A pin that is falling over takes up more room
HEAVY = 4                            # pins to a ball, by weight
STANCES = [20, 50, 80]
HARDEST, SLOW, FAST = 1000, 170, 560
BALLS, GOES, STAR = 3, 5, 3

BEGIN = "{a} has put the pins up, and is standing where the light is better. You can go first."
ALONE = "You’ve put the pins up yourself, and nobody is watching. Five goes."
MISSED = ["Straight past. The wall is fine. It has had a lot of practice.", "Nothing. The pins haven’t moved, and one of them looks a bit smug.", "It went round them. It’s the floor.", "It has gone down the side, to see what was there."]
SOME = ["{n} down.", "{n} of them.", "That’s {n}.", "{n}, and one of the others thought about it."]
CLEARED = ["That’s all of them down. Up they go again.", "The whole lot. Somebody is putting them back, and muttering."]
FLOPPER = "All nine, with one ball! The noise went on for some time, and so did you."
THEIRS = ["{a} gets {n}.", "{a} gets {n}, and walks back as if it were nothing.", "{a} gets {n}, and blames the floor for the rest.", "{a} gets {n}, without spilling any."]
WON = ["You have won, {x} to {y}. {a} would like the floor looked at.", "It’s yours, {x} to {y}. {a} has shaken your hand, and then a pin’s.", "{x} to {y}. You have won, and {a} says that you’ve done this before."]
LOST = ["{a} has won, {y} to {x}, and is explaining how.", "It’s {a}’s, {y} to {x}. There is always next time, says {a}, who has a list of them.", "{y} to {x}. {a} has won, and has gone very quiet and polite."]
DRAWN = "{x} each. {a} says that it’s the best sort of result, and doesn’t mean it."
DONE = "That’s five goes, and {x} pins. The shed is very quiet."
NEWS = ["{you} beat {a} at skittles, {x} to {y}, and it could be heard in the churchyard.", "{a} has lost to {you} at skittles, {y} to {x}. The floor has been blamed, and is not commenting."]
MANY = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "all nine"]


def lean(village):
    """How hard the floor pulls to one side. Every village has its own, and it's never level."""
    dice = random.Random(f"skittle alley {village.seed}")
    return round(dice.uniform(15, 24) * dice.choice([-1, 1]), 1)


# -- rolling, and falling over ---------------------------------------------------------------
def roll(standing, stand, aim, hard, lean=0.0, wobble=0.0):
    """One ball: (which are still standing, a film of it). It is aimed at so many centimetres across, level with the front pin.

    Things that hit each other hand over some of what they were doing, by weight. A pin that has been hit is falling over, and
    goes on to hit whatever it can reach. In the film, each thing is where it is, and a pin has how far over it is as well."""
    step, fast = 1 / 240, SLOW + (FAST - SLOW) * hard / HARDEST
    far = math.hypot(aim + wobble - stand, FRONT)
    at, going = [float(stand), 0.0], [fast * (aim + wobble - stand) / far, fast * FRONT / far]
    pins = [dict(at=list(PINS[n]), going=[0.0, 0.0], up=up, over=0.0) if up else None for n, up in enumerate(standing)]
    film, ball_in, quiet = [], True, 0
    for tick in range(240 * 5):
        if ball_in:
            going[0] += lean * step
            at[0], at[1] = at[0] + going[0] * step, at[1] + going[1] * step
            if not BALL <= at[0] <= WIDE - BALL:                       # there are boards down the sides
                at[0], going[0] = min(WIDE - BALL, max(BALL, at[0])), -going[0] * .4
            ball_in = at[1] < LONG and going[1] > 8
        for pin in pins:
            if not pin or pin["up"]:
                continue
            speed = math.hypot(*pin["going"])
            pin["over"] = min(1.0, pin["over"] + step * 3.2)
            if speed:
                slower = max(0.0, speed - 900 * step) / speed
                pin["going"] = [pin["going"][0] * slower, pin["going"][1] * slower]
                pin["at"] = [min(WIDE - 3, max(3, pin["at"][0] + pin["going"][0] * step)), min(LONG + 12, pin["at"][1] + pin["going"][1] * step)]
        things = [(at, going, BALL, HEAVY, None)] if ball_in else []
        things += [(pin["at"], pin["going"], PIN if pin["up"] else PIN + (FALLEN - PIN) * pin["over"], 1, pin) for pin in pins if pin]
        for i, (p, v, r, m, one) in enumerate(things):
            for q, w, s, k, two in things[i + 1:]:
                if one and one["up"] and two["up"]:
                    continue
                dx, dy = q[0] - p[0], q[1] - p[1]
                apart = math.hypot(dx, dy) or .001
                if apart >= r + s:
                    continue
                dx, dy = dx / apart, dy / apart
                closing = (v[0] - w[0]) * dx + (v[1] - w[1]) * dy
                if closing <= 0:
                    continue
                push = 1.1 * closing / (1 / m + 1 / k)
                v[0], v[1], w[0], w[1] = v[0] - dx * push / m, v[1] - dy * push / m, w[0] + dx * push / k, w[1] + dy * push / k
                for pin in (one, two):
                    if pin and pin["up"]:
                        if math.hypot(*pin["going"]) > 14:
                            pin["up"] = False
                        else:
                            pin["going"][:] = [0.0, 0.0]               # it only rocked
        still = not ball_in and not any(pin and not pin["up"] and (pin["over"] < 1 or math.hypot(*pin["going"]) > 1) for pin in pins)
        if tick % 4 == 0 or still:
            film.append([[round(at[0], 1), round(at[1], 1)] if ball_in else None, [[round(pin["at"][0], 1), round(pin["at"][1], 1), round(pin["over"], 2), 1 if pin["going"][0] >= 0 else -1] if pin else None for pin in pins]])
        quiet = quiet + 1 if still else 0
        if quiet:
            break
    return [bool(pin and pin["up"]) for pin in pins], film


def _wobble(dice, hard):
    """Nobody lets go of it in quite the same place twice, and it's worse if you throw it as hard as you can."""
    return dice.gauss(0, .5 + 4.5 * (hard / HARDEST) ** 2)


def drift(lean, stand, aim, hard):
    """How far off to one side the floor takes it, by the time that it gets to the front pin."""
    fast = SLOW + (FAST - SLOW) * hard / HARDEST
    return .5 * lean * (math.hypot(aim - stand, FRONT) / fast) ** 2


# -- whoever is on the other side ----------------------------------------------------------------
def _best_aim(standing, stand, hard, lean):
    """Where somebody who knows the floor would aim: a bit to one side of the front one, or at whatever is left."""
    up = [PINS[n] for n in range(9) if standing[n]]
    if len(up) == 9:
        wanted = 54
    else:
        front = min(up, key=lambda pin: (pin[1], abs(pin[0] - 50)))
        near = [pin for pin in up if abs(pin[0] - front[0]) <= ACROSS]
        wanted = (front[0] * 2 + sum(pin[0] for pin in near) / len(near)) / 3
    return wanted - drift(lean, stand, wanted, hard)


def _their_go(village, game):
    person = village.people[game["who"]]
    dice, wide = random.Random(f"skittles {village.seed} {game['number']} {game['n']}"), hapenny._steadiness(village, person) * .6
    standing, throws, score, slope = [True] * 9, [], 0, lean(village)
    for _ in range(BALLS):
        hard = dice.randint(300, 650)
        throw = [50, round(min(120, max(-20, _best_aim(standing, 50, hard, slope) + dice.gauss(0, wide))), 1), hard, round(_wobble(dice, hard), 2)]
        before = sum(standing)
        standing, _ = roll(standing, throw[0], throw[1], hard, slope, throw[3])
        score += before - sum(standing)
        throws.append(throw)
        if not any(standing):
            standing = [True] * 9
    game["theirs"] = throws
    game["scores"][1].append(score)
    return dice.choice(THEIRS).format(a=person.first, n=score if score > 9 else MANY[score])


# -- playing -------------------------------------------------------------------------------------
def current(village):
    """The game that is on, if there is one. It will wait for you."""
    game = (village.skittles or {}).get("game")
    return game if game and (not game["who"] or village.people[game["who"]].alive or game["done"]) else None


def _playing(village):
    game = current(village)
    if not game or game["done"]:
        raise ValueError("there is no game on")
    return game


def start(village, who=""):
    """Play somebody who is in the pub, or nobody, which can be done at any time."""
    if current(village) and not current(village)["done"]:
        raise ValueError("there is a game on already")
    person = None
    if type(who) is not str:
        raise ValueError("nobody is called that")
    if who:
        why = dominoes._why_not(village)
        if why:
            raise ValueError(why)
        person = next((p for p in dominoes.here(village) if p.id == who), None)
        if not person:
            raise ValueError("they have gone home")
    book = village.skittles or dict(number=0, won=0, lost=0, best=0, most=0, told=-99, game=None)
    game = dict(number=book["number"] + 1, who=who, scores=[[], []], standing=[True] * 9, ball=0, score=0, n=0, theirs=[], last=[], path=[], done=False, won="", said=BEGIN.format(a=person.first) if person else ALONE)
    village.skittles = dict(book, number=game["number"], game=game)
    return dict(said=game["said"])


def throw(village, n, stance, aim, hard):
    """One ball. After the third it's their go."""
    game = _playing(village)
    if type(n) is not int or n != game["n"]:
        raise ValueError("that one has gone already")
    if type(stance) is not int or type(aim) is not int or type(hard) is not int or not 0 <= stance < len(STANCES) or not 0 <= aim <= WIDE or not 0 <= hard <= HARDEST:
        raise ValueError("that isn’t in the shed")
    dice = random.Random(f"cheese {village.seed} {game['number']} {n}")
    before = sum(game["standing"])
    standing, film = roll(game["standing"], STANCES[stance], aim, hard, lean(village), _wobble(dice, hard))
    down = before - sum(standing)
    said = dice.choice(MISSED) if not down else FLOPPER if down == 9 else dice.choice(CLEARED) if down == before else dice.choice(SOME).format(n=MANY[down].capitalize())
    cleared = not any(standing)
    path = [frame[0] for frame in film if frame[0]][::6]
    game.update(n=n + 1, path=path, standing=[True] * 9 if cleared else standing, ball=game["ball"] + 1, score=game["score"] + down, theirs=[], last=[stance, aim, hard])
    got = dict(said=said, film=film, down=down, cleared=cleared, over=False)
    if game["ball"] < BALLS:
        game["said"] = said
        return got
    game["scores"][0].append(game["score"])
    village.skittles["best"] = max(village.skittles["best"], game["score"])
    yours = f"{said} That makes {game['score'] if game['score'] > 9 else MANY[game['score']]} for the go."
    game.update(standing=[True] * 9, ball=0, score=0, said=yours)
    if game["who"]:
        game["said"] = _their_go(village, game)
    if len(game["scores"][0]) == GOES:
        _finish(village, game, dice)
    return dict(got, said=yours, over=True)


def _finish(village, game, dice):
    book, you = village.skittles, village.people.get(village.you["id"]) if village.you else None
    x, y = sum(game["scores"][0]), sum(game["scores"][1])
    book["most"] = max(book["most"], x)
    if not game["who"]:
        game.update(done=True, said=DONE.format(x=x))
        return
    person = village.people[game["who"]]
    won = "you" if x > y else "them" if y > x else "nobody"
    lines = WON if won == "you" else LOST if won == "them" else [DRAWN]
    game.update(done=True, won=won, said=f"{game['said']} {dice.choice(lines).format(a=person.first, x=x, y=y)}")
    if won != "nobody":
        book["won" if won == "you" else "lost"] += 1
    day = village.minute // DAY
    if won == "you" and day - book["told"] >= 6:
        book["told"] = day
        village.tell(dice.choice(NEWS).format(you=you.name if you else "A visitor", a=person.name, x=x, y=y), "sport", 3, [person] + ([you] if you else []))
    if you:
        village.recall(person, you, 5, f"{you.first} played skittles with {person.first}")


def stop(village):
    game = _playing(village)
    village.skittles["game"] = None
    return dict(said=f"{village.people[game['who']].first} says that it was getting late anyway, and turns the light off." if game["who"] else "You put the pins back in the corner, and turn the light off.")


def tally(village):
    won = village.skittles["won"] if village.skittles else 0
    return won, won >= STAR


def _films(village, game):
    """What the other side's go looked like. It isn't worth writing down when it can be done again."""
    standing, films = [True] * 9, []
    for stand, aim, hard, wobble in game["theirs"]:
        after, film = roll(standing, stand, aim, hard, lean(village), wobble)
        films.append(dict(film=film, down=sum(standing) - sum(after)))
        standing = after if any(after) else [True] * 9
    return films


def page(village):
    book, game = village.skittles or dict(won=0, lost=0, best=0, most=0), current(village)
    found = dict(won=book["won"], lost=book["lost"], best=book["best"], most=book["most"], star=tally(village)[1], game=None, why="", there=[], alley=dict(wide=WIDE, long=LONG, front=FRONT, pins=[list(pin) for pin in PINS], ball=BALL, pin=PIN, stances=STANCES, hardest=HARDEST, balls=BALLS, goes=GOES))
    if game:
        person = village.people[game["who"]] if game["who"] else None
        found["game"] = dict({key: game[key] for key in ("number", "scores", "standing", "ball", "score", "n", "last", "path", "done", "won", "said")}, theirs=_films(village, game), who=dict(id=person.id, name=person.name, first=person.first) if person else None)
    if not game or game["done"]:
        found["why"] = dominoes._why_not(village)
        found["there"] = [dict(id=p.id, name=p.name, first=p.first, how="has an arm like a gate" if hapenny._steadiness(village, p) < 10 else "says that it’s only a bit of fun") for p in dominoes.here(village)] if not found["why"] else []
    return found
