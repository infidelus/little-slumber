"""Fox and geese.

There's one fox and there are thirteen geese, on a board like a cross. The geese can go forwards, or sideways, and they
want to get the fox where it can't move. The fox can go any way that it likes, and it jumps over geese, and then there
are fewer geese. People were playing it in England before there were potatoes.

You can play it against somebody in the village, or against whoever is sitting next to you. The computer only keeps the
score for that. The two sides aren't at all the same, so if you want to know who is better, you have to swap over.

The thirty-three places are numbered along the rows from the top, where the geese begin. A move is a list of places:
where it was, and then everywhere that it comes down.
"""

import random

from . import morris, resident

DAY = 1440
SPOTS = [(x, y) for y in range(7) for x in range(7) if 2 <= x <= 4 or 2 <= y <= 4]
AT = {spot: n for n, spot in enumerate(SPOTS)}
WAYS = ((1, 0), (-1, 0), (0, 1), (0, -1))
NEXT = [[AT[x + a, y + b] for a, b in WAYS if (x + a, y + b) in AT] for x, y in SPOTS]
ONWARD = [[AT[x + a, y + b] for a, b in WAYS if b >= 0 and (x + a, y + b) in AT] for x, y in SPOTS]
OVER = [[(AT[x + a, y + b], AT[x + 2 * a, y + 2 * b]) for a, b in WAYS if (x + 2 * a, y + 2 * b) in AT] for x, y in SPOTS]
FLOCK, DEN = 13, AT[3, 3]
FEW = 4                              # this many geese can't trap anything, so the fox has won
DITHER = 8                           # turns that the geese can have without any of them going forwards
FRIEND = "friend"                    # whoever is sitting next to you
QUIET = 6
THINKS = {1: (1, 40), 2: (2, 14), 3: (4, 2)}       # how many moves ahead they look, and how much of it they get wrong

TALK = {
    "geese": ["{a} is the fox, and has made a small growling noise.", "“I’ll be the fox,” says {a}, who had already sat down behind it.", "{a} has put the fox in the middle, and is walking it up and down."],
    "fox": ["{a} has set out thirteen geese, all facing the same way.", "“Mine are the geese,” says {a}. “They’ve all got names. Don’t get attached.”", "{a} has the geese, and has told them to stick together."],
    "eaten": ["“Snap,” says {a}, and takes it off the board.", "{a} says sorry to the goose.", "That goose had been looking the other way. {a} hadn’t.", "{a} has jumped over it, and is lining them up along the edge."],
    "bite": ["{a} watches it go, and says that it was a slow one.", "“That was Margaret,” says {a}.", "{a} says that there are plenty more.", "One fewer. {a} has moved the rest of them closer together."],
    "quiet": ["“There,” says {a}.", "{a} moves it, and honks, very quietly.", "{a} looks at you, and then at the board, and then at you.", "{a} has thought about it for as long as it deserved.", "{a} hums something with a fox in it."],
    "lost trapped": ["There’s nowhere for the fox to go. {a} has won, and the geese have all been congratulated."],
    "lost eaten": ["That leaves four, and four geese can’t trap anything. {a} has won, and is licking a paw."],
    "lost away": ["The geese have been going from side to side for so long that the fox has gone home. {a} has won."],
    "lost stuck": ["None of your geese can move, and the fox can. {a} has won."],
    "won trapped": ["{a} has tried every side of the fox, and it can’t move. You’ve won. A goose has bitten it."],
    "won eaten": ["That leaves four, and four geese can’t trap anything. You’ve won, and {a} is asking who’s going to tell the others."],
    "won away": ["The geese have been going from side to side for so long that you’ve gone home. You’ve won, and {a} says that they were just about to do something."],
    "won stuck": ["None of the geese can move, and you can. You’ve won. {a} says that they were very well-behaved, all the same."],
    "back": ["“Go on, then,” says {a}. “But the goose saw you.” You only get one of those."],
}
ENDS = {"trapped": "The fox can’t move. The geese have won.", "eaten": "That leaves four geese, and four can’t trap anything. The fox has won.", "away": "The geese have gone from side to side for so long that the fox has gone home. The fox has won.",
        "stuck": "None of the geese can move, and the fox can. The fox has won."}
NEWS = {"fox": "{me} was the fox, in a game of fox and geese with {a}, and there were hardly any geese left afterwards.", "geese": "{me} and thirteen geese have got the better of {a}, who was the fox."}


# -- the rules ------------------------------------------------------------------
def fox_moves(geese, fox):
    """One step, or else as many jumps as there are. It can stop after any of them."""
    found = [[fox, to] for to in NEXT[fox] if to not in geese]

    def hop(path, left):
        for over, to in OVER[path[-1]]:
            if over in left and to not in left:
                found.append(path + [to])
                hop(path + [to], left - {over})
    hop([fox], geese)
    return found


def goose_moves(geese, fox):
    return [[goose, to] for goose in sorted(geese) for to in ONWARD[goose] if to not in geese and to != fox]


def leap(geese, path):
    """Which geese are left, after the fox has been along here."""
    for was, to in zip(path, path[1:]):
        if to not in NEXT[was]:
            geese = geese - {next(over for over, there in OVER[was] if there == to)}
    return geese


def forwards(path):
    return SPOTS[path[1]][1] > SPOTS[path[0]][1]


# -- how they think ---------------------------------------------------------------
def _worth(geese, fox):
    """How good it looks for the geese: how many there are, how little room the fox has got, and whether it's about to eat one."""
    seen, edge = {fox}, [fox]
    while edge:
        for to in NEXT[edge.pop()]:
            if to not in seen and to not in geese:
                seen.add(to)
                edge.append(to)
    danger = sum(over in geese and to not in geese for over, to in OVER[fox])
    return 30 * len(geese) - 3 * len(seen) - 12 * danger + sum(SPOTS[goose][1] for goose in geese) / 2


def _look(geese, fox, foxs, deep, low, high):
    if len(geese) <= FEW:
        return -9000 - deep
    found = fox_moves(geese, fox) if foxs else goose_moves(geese, fox)
    if not found:
        return 9000 + deep if foxs else -9000 - deep
    if deep <= 0:
        return _worth(geese, fox)
    if foxs:
        for path in sorted(found, key=len, reverse=True):
            high = min(high, _look(leap(geese, path), path[-1], False, deep - 1, low, high))
            if high <= low:
                return high
        return high
    for was, to in found:
        low = max(low, _look(geese - {was} | {to}, fox, True, deep - 1, low, high))
        if low >= high:
            return low
    return low


def choose(geese, fox, foxs, level, dice, idle=0):
    """What somebody as good as this would do."""
    deep, muddle = THINKS[level]
    found = fox_moves(geese, fox) if foxs else goose_moves(geese, fox)
    if not foxs and idle >= DITHER - 1:                                          # one of them has to go forwards now, or that's that
        found = [path for path in found if forwards(path)] or found

    def score(path):
        after = -_look(leap(geese, path), path[-1], False, deep - 1, -99999, 99999) if foxs else _look(geese - {path[0]} | {path[1]}, fox, True, deep - 1, -99999, 99999)
        return after + dice.random() * muddle
    return max(found, key=score)


# -- the game ------------------------------------------------------------------------
def _record(village):
    if not village.foxgeese:
        village.foxgeese = dict(number=0, slate={}, won=dict(fox=0, geese=0), game=None, told=-99)
    return village.foxgeese


def current(village):
    """The game that is on, if there is one. A game with somebody who has died is let alone."""
    game = village.foxgeese["game"] if village.foxgeese else None
    return game if game and (game["who"] == FRIEND or village.people[game["who"]].alive) else None


def tally(village):
    """How often you've won, and whether it's been from both sides of the board."""
    won = village.foxgeese["won"] if village.foxgeese else dict(fox=0, geese=0)
    return won["fox"] + won["geese"], bool(won["fox"] and won["geese"])


def _say(village, game, occasion):
    lines, used = TALK[occasion], game["used"].get(occasion, 0)
    game["used"][occasion] = used + 1
    order = random.Random(f"foxgeese talk {village.seed} {game['number']} {occasion}").sample(lines, len(lines))
    return order[used % len(lines)].format(a=village.people[game["who"]].first)


def start(village, who, side):
    record, game = _record(village), current(village)
    if game and not game["over"]:
        raise ValueError("you are in the middle of a game already")
    if side not in ("fox", "geese"):
        raise ValueError("you can be the fox, or you can be the geese")
    if who != FRIEND and not any(p.id == who for p in morris.here(village)):
        raise ValueError("they have just gone")
    record["number"] += 1
    game = record["game"] = dict(number=record["number"], who=who, side=side, geese=list(range(FLOCK)), fox=DEN, foxs=False, turn=0, idle=0, over="", how="", said="", used={}, before=None, spare=True, level=0 if who == FRIEND else morris.level(village, village.people[who]))
    steps = []
    if who != FRIEND:
        game["said"] = _say(village, game, side)
        if side == "fox":                                                        # the geese go first
            _answer(village, game, steps)
    return dict(steps=steps)


def _playing(village, turn):
    game = current(village)
    if not game or game["over"]:
        raise ValueError("there is no game on")
    if type(turn) is not int or turn != game["turn"]:
        raise ValueError("that has been done already")
    return game


def _moves(game):
    geese = frozenset(game["geese"])
    return fox_moves(geese, game["fox"]) if game["foxs"] else goose_moves(geese, game["fox"])


def _put(game, path, steps):
    """Somebody moves. Gives how it ended, if that was the end."""
    geese = frozenset(game["geese"])
    if game["foxs"]:
        left = leap(geese, path)
        game["fox"] = path[-1]
    else:
        left = geese - {path[0]} | {path[1]}
        game["idle"] = 0 if forwards(path) else game["idle"] + 1
    steps.append(dict(fox=game["foxs"], path=list(path), geese=sorted(left), at=game["fox"]))
    game["geese"], game["foxs"] = sorted(left), not game["foxs"]
    game["turn"] += 1
    if len(left) <= FEW:
        return "eaten"
    if game["idle"] >= DITHER:
        return "away"
    return "" if _moves(game) else "trapped" if game["foxs"] else "stuck"


def _finish(village, game, how):
    record, winner = village.foxgeese, "geese" if how == "trapped" else "fox"
    game["how"], game["before"] = how, None
    if game["who"] == FRIEND:
        game["over"], game["said"] = winner, ENDS[how]
        return
    won, person = winner == game["side"], village.people[game["who"]]
    game["over"], game["said"] = winner, _say(village, game, f"{'won' if won else 'lost'} {how}")
    record["slate"].setdefault(game["who"], [0, 0])[not won] += 1
    resident.noticed(village, person, 3, "{me} played fox and geese with them")
    if won:
        record["won"][winner] += 1
        today, me = village.minute // DAY, resident.you(village) if village.you else None
        if record["won"][winner] == 1 or today - record["told"] >= QUIET:
            record["told"] = today
            village.tell(NEWS[winner].format(me=me.name if me else "A visitor", a=person.first), "village", 4, [p for p in (me, person) if p])


def _answer(village, game, steps):
    dice = random.Random(f"foxgeese move {village.seed} {game['number']} {game['turn']} {game['spare']}")
    foxs, had = game["foxs"], len(game["geese"])
    how = _put(game, choose(frozenset(game["geese"]), game["fox"], foxs, game["level"], dice, game["idle"]), steps)
    if how:
        _finish(village, game, how)
    elif foxs and len(game["geese"]) < had:
        game["said"] = _say(village, game, "eaten")
    elif not game["said"]:
        game["said"] = _say(village, game, "quiet")


KEPT = ("geese", "fox", "foxs", "idle")


def play(village, turn, path):
    """Your turn, and then theirs, if there's somebody in the village on the other side."""
    game = _playing(village, turn)
    if type(path) is not list or not all(type(n) is int for n in path) or path not in _moves(game):
        raise ValueError("it can’t go there")
    friend = game["who"] == FRIEND
    game["before"] = {key: game[key] for key in KEPT} if game["spare"] or friend else None
    had, steps = len(game["geese"]), []
    game["said"] = ""
    how = _put(game, path, steps)
    if how:
        _finish(village, game, how)
    elif not friend:
        if len(game["geese"]) < had:
            game["said"] = _say(village, game, "bite")
        _answer(village, game, steps)
    return dict(steps=steps)


def take_back(village, turn):
    """Once in each game, against somebody in the village. Two people at one table can settle it between themselves."""
    game = _playing(village, turn)
    if game["who"] != FRIEND and not game["spare"]:
        raise ValueError("you have had one back already")
    if not game["before"]:
        raise ValueError("there is nothing to take back yet")
    game.update(game["before"])
    game["before"], game["spare"], game["turn"] = None, False, game["turn"] + 1
    game["said"] = "" if game["who"] == FRIEND else _say(village, game, "back")
    return dict(steps=[])


def stop(village):
    """Put it back in the box. It only counts if it was finished."""
    if not current(village):
        raise ValueError("there is no game on")
    village.foxgeese["game"] = None
    return dict(steps=[])


def page(village):
    game, record = current(village), village.foxgeese or {}

    def about(who):
        person = village.people[who]
        how = morris.level(village, person)
        return dict(id=who, name=person.name, first=person.first, coat=person.coat, hat=person.hat, height=person.height, age=person.age(village.today()), good=morris.LEVELS[how], slate=record.get("slate", {}).get(who))
    seen = None
    if game:
        seen = {key: game[key] for key in ("number", "side", "geese", "fox", "foxs", "turn", "over", "how", "said")}
        seen.update(friend=game["who"] == FRIEND, who=None if game["who"] == FRIEND else about(game["who"]), moves=[] if game["over"] else _moves(game), back=bool(game["before"]), patience=DITHER - game["idle"])
    return dict(here=[about(p.id) for p in morris.here(village)], game=seen, won=record.get("won", dict(fox=0, geese=0)), few=FEW, dither=DITHER)
